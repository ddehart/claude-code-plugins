---
genitor: "[[observations]]"
tags: [graph-patch, staleness, silent-failure]
date: 2026-12-20
supports: ["[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]]", "[[an index omission silently disables the check that reads it]]"]
---
A `/graph-patch` run in devbox on installed knowledge-commons 0.9.1 found all 16 deltas in its log applied
and reported nothing pending, while the published 0.10.2 carried two more. A manual comparison with GitHub
caught it; nothing in the skill would have. The skill read the log beside it as the complete list of
fixes, so an old install produced the same clean report as a current one. This is the failure the patch
mechanism exists to end, a template fix that never arrives, with a confirmed clean bill of health on top,
and it started the session that shipped 0.11.0's version check.
