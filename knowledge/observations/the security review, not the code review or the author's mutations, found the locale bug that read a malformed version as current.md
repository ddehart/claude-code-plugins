---
genitor: "[[observations]]"
tags: [review, security-review, guards]
date: 2026-12-20
supports: ["[[break the self-review chain with a different agent]]", "[[execution against real data catches what authoring and review miss]]"]
---
`/code-review` reported no findings above nit level, and the author's two mutation tests covered only
failures it had thought of. `/security-review` found no vulnerability but noticed that in a UTF-8 locale
`[0-9]` matched non-ASCII digits: such a published version passed validation, failed in bash arithmetic,
and fell through to "current", "the exact failure this script exists to prevent." The session wrote the
test first; it failed under `en_US.UTF-8` ("wanted exit 2, got 0") and passed under `C.UTF-8`. `LC_ALL=C`
fixed it. A guard against reading a bad input as a pass had a path that did exactly that, and the reviewer
labeled for a neighboring category found it.
