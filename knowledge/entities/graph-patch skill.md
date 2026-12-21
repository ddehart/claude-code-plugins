---
genitor: "[[entities]]"
tags: [entity, skill, knowledge-commons]
---

# graph-patch skill

`knowledge-commons:graph-patch`. Propagates template fixes into a project's already-generated,
hand-sharpened `process` and `knowledge-graph` skills without regenerating them.

Reads the plugin's delta log, applies each pending semantic change by judgment against the project's own
prose, verifies it landed by re-running the delta's `satisfied-test`, and records applied ids in a
`generated:` block in `.commons.yml`. Runs from inside the target project, with per-delta approval showing
a concrete diff.

Added in v0.3.0. `Write` is deliberately absent from its allowed-tools — every write is a surgical `Edit`,
and whole-file replacement is its first prohibition.

- **2026-07-22** — first real run, against this graph. Bootstrapped at 0.1.8, six deltas applied and
  verified, stamped to 0.5.0.
- 2026-11-08 — 0.8.0: `process` anchors match on title, ignoring the stage number, and a delta may name an earlier one it `supersedes`; first two fleet runs across 13 graphs, see [[a fleet patch run drafts every graph before applying any, under one batched approval]].
- 2026-12-20 — 0.11.0: runs `scripts/check-version.sh` before reading its log and reports whether that log is current beside every result; every early stop routes through the report step. See [[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]].
