---
genitor: "[[entities]]"
tags: [entity, script, knowledge-commons]
---

# check-version script

`plugins/knowledge-commons/scripts/check-version.sh`. Compares the `plugin.json` beside it (the copy the session loaded) with the
published one, fetched over HTTPS from the public repository. Takes no arguments and updates nothing.

Exit 0 current or newer, 1 behind, 2 couldn't check, which is not a pass. GitHub caches the published file
for about five minutes, so a very recent release can be missed. Tests: `test-check-version.sh`.

Called by [[graph-patch skill]] before it reads its delta log. Why it compares versions:
[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]].

- 2026-12-20 — added in 0.11.0 (PR #88).
