---
genitor: "[[decisions]]"
tags: [knowledge-commons, generated-skills, graph-patch]
---

# a generated skill names the plugin skill to run and says nothing about how it works

The process template's report step told every generated skill that `/graph-patch` "always reads the
current log". It reads the installed plugin's log, which is not always current, and that line is what a
reader has in mind when the answer comes back: told the log is always current, they read "nothing
pending" as final.

The line was **removed, not corrected**. The template now says to suggest `/graph-patch` and let it
answer, with no statement about which log it reads, how current that log is, or how authoritative its
answer is. A project-owned file that describes how a plugin skill works goes stale when the skill
changes, and the project, not the plugin, holds it: each correction reaches a graph only through a delta,
and costs every graph another approval. A file that only names the skill has nothing to go stale.

The first fix did correct it, replacing the claim with an accurate description of the new version
check. The `/simplify` review removed that too, since it had the same exposure; see
[[the first fix corrected the template's claim about graph-patch and the cleanup review removed it]].

The change ships as delta `report-patch-check-no-log-claim`, which supersedes `step10-pending-patches`
and restates its other points so it is complete on its own (see
[[a superseding delta states the full end state and the superseded one is never applied]]). Its
instruction says not to replace the old claim with a description of how `/graph-patch` checks itself.

*Decided 2026-12-20 (spec D25, "The template"). Shipped in knowledge-commons v0.11.0 (PR #88).*

## evidence
- [[the first fix corrected the template's claim about graph-patch and the cleanup review removed it]]

## related
- [[a generated copy that describes its generator goes stale when the generator changes]]
- [[the knowledge-commons plugin generates project-owned prose, not a runtime engine]]
- [[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]]
- [[the generated process skill]]
