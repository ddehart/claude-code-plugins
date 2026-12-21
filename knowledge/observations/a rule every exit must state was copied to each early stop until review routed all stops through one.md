---
genitor: "[[observations]]"
tags: [skill-structure, review, prose-as-instructions]
date: 2026-12-20
supports: ["[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]]"]
---
The requirement that every `/graph-patch` report say whether its log is current was first written into
each of step 3's early stops and into the report step separately. `/code-review` found a stop (no delta log
present) that ran before the version check, so it ended without the status; the `/simplify` reviewer found
the rule "stated too many times". The fix was structural: every stop now goes to the report step, which
states the rule once, and the check runs before the log is read. Spec D25 records it as "One exit". Flagged
as a candidate pattern (a rule every path must satisfy belongs at one exit every path passes) if it recurs.
