---
genitor: "[[patterns]]"
tags: [review, delegation, agents, blind-spots]
---

# a check inherits the frame of whoever briefed it

Independence of the *reader* does not buy independence of the *frame*. When the author writes the
reviewer's brief, the review can verify the implementation against the stated intent — and can never ask
whether the stated intent matches what was actually requested.

Two inheritances, both observed:

- **Intent.** Five independent reviews each found real blockers, and none could see that a feature had been
  built one abstraction layer below the request. Every brief encoded the author's own reading of what the
  feature was for. One sentence from the requester caught it.
- **Scope.** Every implementing brief was scoped to one directory, so the repo-level documentation went
  stale for three releases — and the reviews, scoped identically, were blind to it by construction.

This **qualifies** [[break the self-review chain with a different agent]] rather than restating it: a
different agent is necessary and not sufficient. A restatement of a request is itself an unverified
artifact, and no amount of downstream review checks it, because every downstream check is derived from the
restatement.

The practical consequence is that intent needs its own verification, and it cannot come from the same
chain — only from the requester, or from grounding the restatement against the artifact's own vocabulary
before designing against it.

*Four witnesses (2026-07-22, 2026-11-06, 2026-11-08, 2026-12-20). Open.*

## evidence
- [[four independent reviews could not see a layer error because the author wrote every brief]]
- [[the root README went stale because every brief was scoped below it]]
- [[five checker changes after seeing results flipped four verdicts]]
- [[the altitude reviewer's top finding was the author's own suggestion from its brief]]
- [[the root README's update steps missed the catalog refresh that the skill, plugin README and PR carried]]

## related
- [[break the self-review chain with a different agent]]
- [[a plausible story arrests the investigation before the mechanism is found]]
- [[a delegated judgment step ran on tallies until a question forced the read]]
- [[an approval gate written for an operator stalls when nobody is at the prompt]]
