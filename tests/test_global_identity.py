"""Increment 33: executable design cases only. No live reader or store writes."""

import unittest
from dataclasses import dataclass, replace
from datetime import date


@dataclass(frozen=True)
class Observation:
    source: str
    domicile: str
    parent: str | None
    fund: str
    class_id: str | None
    name: str
    vehicle: str
    evidence: str
    observed: date
    approval: date | None = None
    isin: str | None = None
    venue: str | None = None
    currency: str | None = None
    marketing_country: str | None = None
    provider: tuple[str, str] | None = None

    @property
    def fund_key(self):
        if not self.fund.strip():
            raise ValueError("Unresolved fund")
        return self.source, self.domicile, self.parent, self.fund

    @property
    def class_key(self):
        if self.class_id:
            return self.fund_key, "native", self.class_id
        if self.isin:
            return self.fund_key, "verified ISIN", self.isin
        raise ValueError("Unresolved class")


def snapshot(history, *, partial=False):
    """Replay comparable complete observations. Absence is not withdrawal."""
    if partial:
        raise ValueError("Incomplete observation")
    records = []
    aliases = {}
    for item in sorted(history, key=lambda record: record.observed):
        if not item.evidence:
            raise ValueError("Missing evidence")
        if item.marketing_country and item.marketing_country != item.domicile:
            continue
        records.append(item)
        if item.isin and item.class_id:
            key = item.fund_key, "verified ISIN", item.isin
            if aliases.setdefault(key, item.class_key) != item.class_key:
                raise ValueError("Ambiguous class")
    rows = {}
    for item in records:
        key = item.class_key
        rows[aliases.get(key, key)] = item
    return rows


def additions(previous, current):
    if previous is None:
        return set(), set()
    old_funds = {item.fund_key for item in previous.values()}
    old_isins = {(r.fund_key, r.isin) for r in previous.values() if r.isin}
    new_funds, new_classes = set(), set()
    for key, item in current.items():
        if item.vehicle != "ETF":
            continue
        if item.fund_key not in old_funds:
            new_funds.add(item.fund_key)
        elif key not in previous and (item.fund_key, item.isin) not in old_isins:
            new_classes.add(key)
    return new_funds, new_classes


class GlobalIdentityTests(unittest.TestCase):
    def setUp(self):
        self.ie = Observation(
            "CBI", "IE", "U001", "0007", "01", "Example Fund", "ETF",
            "synthetic:approval", date(2026, 5, 31), approval=date(2026, 5, 1),
        )
        self.lu = replace(self.ie, source="CSSF", domicile="LU")

    def test_native_ids_are_scoped_and_not_numeric_or_name_keys(self):
        rows = snapshot([
            self.ie, self.lu, replace(self.lu, parent="U002"),
            replace(self.ie, fund="7"), replace(self.ie, parent=None),
        ])
        self.assertEqual(len({r.fund_key for r in rows.values()}), 5)
        with self.assertRaisesRegex(ValueError, "Unresolved fund"):
            snapshot([replace(self.ie, fund="")])

    def test_cross_listing_and_currency_do_not_define_an_etf(self):
        lines = [
            replace(self.ie, class_id=None, isin="synthetic-A", venue=v, currency=c)
            for v, c in [("X1", "EUR"), ("X2", "GBP"), ("X2", "USD"), ("X3", "EUR")]
        ]
        self.assertEqual(len({(r.class_key, r.venue, r.currency) for r in lines}), 4)
        self.assertEqual(len(snapshot(lines)), 1)
        with self.assertRaisesRegex(ValueError, "Unresolved class"):
            snapshot([replace(self.ie, class_id=None)])

    def test_mixed_series_adds_class_not_fund(self):
        traditional = replace(self.lu, vehicle="traditional")
        sibling = replace(self.lu, class_id="02")
        other = replace(self.lu, class_id="03", vehicle="unknown")
        current = snapshot([traditional, sibling, other])
        self.assertEqual(len(current), 3)
        self.assertEqual(additions(snapshot([traditional]), current),
                         (set(), {sibling.class_key}))

    def test_new_fund_with_two_classes_counts_once_and_marketing_is_not_creation(self):
        inbound = replace(self.lu, marketing_country="IE")
        current = snapshot([self.ie, replace(self.ie, class_id="02"), inbound])
        self.assertEqual(additions({}, current), ({self.ie.fund_key}, set()))
        self.assertEqual(additions(snapshot([self.lu]), snapshot([self.lu, inbound])),
                         (set(), set()))

    def test_baseline_repeat_and_absence_do_not_create_signals(self):
        original = snapshot([self.ie])
        self.assertEqual(additions(None, original), (set(), set()))
        self.assertEqual(snapshot([self.ie, self.ie]), original)
        self.assertEqual(additions(original, snapshot([self.ie])), (set(), set()))
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            snapshot([], partial=True)

    def test_verified_isin_bridge_does_not_alert_on_late_native_id(self):
        early = replace(self.ie, class_id=None, isin="synthetic-A")
        later = replace(early, class_id="01", observed=date(2026, 6, 1))
        current = snapshot([early, later])
        self.assertEqual(current, {later.class_key: later})
        self.assertEqual(additions(snapshot([early]), current), (set(), set()))
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            snapshot([early, later, replace(later, class_id="02")])

    def test_rename_and_provider_change_retain_history_without_new_launch(self):
        first = replace(self.ie, provider=("depositary", "Provider A"))
        later = replace(first, observed=date(2026, 6, 1), name="New name",
                        evidence="synthetic:change", provider=("depositary", "Provider B"))
        history = [later, first]
        current = snapshot(history)
        self.assertEqual(current[first.class_key], later)
        self.assertEqual(additions(snapshot([first]), current), (set(), set()))
        self.assertEqual({r.provider for r in history},
                         {("depositary", "Provider A"), ("depositary", "Provider B")})

    def test_approval_is_not_observation_or_listing(self):
        listing = date(2026, 5, 22)
        self.assertEqual((listing - self.ie.approval).days, 21)
        self.assertEqual((listing - self.ie.observed).days, -9)
        with self.assertRaisesRegex(ValueError, "Missing evidence"):
            snapshot([replace(self.ie, evidence="")])
