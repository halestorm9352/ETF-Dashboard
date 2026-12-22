# ETF Dash session guide

Start every session by reading [the handoff](HANDOFF.md) and the
[global roadmap](docs/global/README.md). Check the latest user request,
`git status -sb` and recent commits before acting. The roadmap records intent.
Its dates do not authorize implementation, publication or outreach.

- [README](README.md) describes the product. [PROJECT_CONTEXT](PROJECT_CONTEXT.md)
  explains the US implementation. Verify current behavior against code and tests.
- [Source map](docs/global/source-map.md) defines the proposed international
  evidence and identity rules. [Delivery guide](docs/global/delivery.md)
  separates review, build, approval and release.
- Justin owns product choices and authorizes pushes. Codex owns technical
  review, implementation and approval in separate passes. Older references
  to a second review tool describe the historical workflow.
- Preserve source history and derive one latest, amendment-aware snapshot
  per fund identity. Keep legal entities primary, the search simple and the
  workbook usable. Retain the public US Data & Downloads panel.
- This repository is public. Do not put restricted source data, access
  agreements, credentials or private correspondence in Git or public exports.
- Work on `sync-main`, one focused commit per increment. Account for scheduled
  data commits. Do not overwrite a newer store. Run the full test suite and
  review the diff. Stop before pushing unless Justin authorized the release.

At a pause or milestone, record the evidence, unresolved issues and next
action using the delivery guide. Update an existing status instead of
creating another competing plan. Preserve unrelated local edits.
