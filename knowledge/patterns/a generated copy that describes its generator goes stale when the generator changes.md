---
genitor: "[[patterns]]"
tags: [generated-skills, generator, drift]
---

# a generated copy that describes its generator goes stale when the generator changes

A generator that writes facts about itself into what it generates (how one of its skills works, which
route it supports, where its files live) leaves those facts in copies it no longer controls. The copies
are owned and edited downstream, so the generator's next change makes them false with no error anywhere,
and a fix reaches each copy only by a patch someone has to approve. A copy that names the generator's
skill and lets it answer has nothing to go stale.

The tell is in the fix: correcting the description renews the exposure. The durable fix removes it, or
moves the fact to where the generator can still change it (resolve a path at use time through a skill,
not at generation time).

*Two witnesses (2026-11-08, 2026-12-20). Open.*

## evidence
- [[the wrong route lived in a template, a delta, eleven skills, graph-init and a config comment]]
- [[every fleet drafter independently reported stale version-pinned plugin paths]]
- [[the first fix corrected the template's claim about graph-patch and the cleanup review removed it]]

## related
- [[a generator reproduces its template's flaws]]
- [[justifying prose drifts from the thing it justifies]]
- [[a claim restated into several artifacts starts reading as corroborated]]
- [[a generated skill names the plugin skill to run and says nothing about how it works]]
