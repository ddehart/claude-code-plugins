---
genitor: "[[observations]]"
tags: [generated-skills, templates, review]
date: 2026-12-20
supports: ["[[a generated skill names the plugin skill to run and says nothing about how it works]]", "[[a generated copy that describes its generator goes stale when the generator changes]]", "[[justifying prose drifts from the thing it justifies]]"]
---
The process template told generated skills that `/graph-patch` "always reads the current log". The first
commit corrected it to "`/graph-patch` reads the log of the installed plugin and checks whether that
install is the published version; let it answer", an accurate description of the new check, carried by a
delta named `report-patch-check-log-status`. In the `/simplify` round that was dropped for no claim at all,
because the corrected line would go stale at the skill's next change just as the original had. The
unreleased delta was rewritten and renamed `report-patch-check-no-log-claim`, and its instruction now
forbids replacing the old claim with a description of how `/graph-patch` checks itself. The post-merge end
to end run noticed that the scratch project's copy of the template still had the older wording.
