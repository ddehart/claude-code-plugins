---
genitor: "[[observations]]"
tags: [rationale, review, spec]
date: 2026-12-20
supports: ["[[justifying prose drifts from the thing it justifies]]", "[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]]"]
---
Spec D25 first justified comparing plugin versions rather than delta ids with a convenience argument:
"Comparing ids would mean reading a downloaded log into the session, for a warning whose remedy is the same
update." When a `/simplify` reviewer proposed comparing ids, the session kept versions but said "I will
correct the reason the spec gives for that choice." It checked old manifests with `git show` and wrote the
reason that actually decides it: ids would call an install current when a release only reworded a delta or
changed the skill, as 0.8.1 and 0.9.1 did. The decision was right from the start; the recorded reason was
the one reached for, and only a challenge to the decision brought out the real one.
