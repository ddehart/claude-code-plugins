---
genitor: "[[entities]]"
tags: [entity, script, meta-claude]
---

# export-session script

`plugins/meta-claude/skills/session-export/scripts/export-session.py <session.jsonl> <output.txt>`. Renders a
session transcript in the style of `/export`, replacing credentials with `[REDACTED]` as it writes.

The redaction is pattern matching and its known gaps fail open; the skill's documentation lists them. That is
why [[scan-secrets script]] and a read-through still run on the result. It also shortens long tool output, so
an export is not a complete record of what a tool returned. Tests: `test_export_session.py`.

Called by [[session-export skill]].

- 2026-10-11 — redaction extended to private key blocks, URL passwords and query-string tokens.
