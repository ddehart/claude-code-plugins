---
genitor: "[[entities]]"
tags: [entity, script, knowledge-commons]
---

# scan-secrets script

`plugins/knowledge-commons/scripts/scan-secrets.sh <file>...`. A fixed scan for credential shapes, run on rendered raw material before it
is archived somewhere public or shared. Patterns only; the agent read-through beside it covers names, personal
details and plans.

Exit 0 clean, 1 hits, 2 couldn't scan. The caller treats 1 and 2 the same: don't archive. Tests:
`test-scan-secrets.sh`; after a change, `fuzz-scan-secrets.py` compares the old and new versions. Other projects
reach it through the `knowledge-commons:scan-secrets` skill; this repo's [[the generated process skill]] runs
the working copy directly.

- 2026-08-01 — added with the preserve stage (PR #71).
- 2026-11-26 — 0.10.1 and 0.10.2 closed three ways it could report clean without scanning, and five detection
  gaps (PRs #85, #86).
