---
genitor: "[[entities]]"
tags: [entity, script, meta-claude]
---

# deep-review-status script

`plugins/meta-claude/skills/session-chronicle/scripts/deep-review-status.py [chronicle-dir]`. Counts daily
chronicle files dated after the last recorded deep review and prints JSON (`last_deep_review`, `count`,
`due`, `entries`). A review is due at 10. Exits 2 if the chronicle directory doesn't exist. Tests:
`test_deep_review_status.py`.

Called by [[session-chronicle skill]] Step 6. Why it is code and not prose:
[[session-chronicle counts entries since the newest deep review, in tested code]].

- 2026-11-06 — added with the counter fix (meta-claude 1.9.0).
