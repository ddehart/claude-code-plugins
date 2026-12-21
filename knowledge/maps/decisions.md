---
genitor: "[[principium]]"
tags: [map]
---

# Decisions

Settled attractors — design choices made for this project's plugins with the reasoning attached. Each
entry is annotated with the decision's upshot: `- [[title]] — what was chosen and why, in one clause`.

- [[a fleet patch run drafts every graph before applying any, under one batched approval]] — read-only drafters stop at the approval point in every graph, one review file gates them all, and nothing stamps until every graph has been drafted.
- [[a generated skill names the plugin skill to run and says nothing about how it works]] — a project-owned copy that describes a plugin skill goes stale when the skill changes, so the template line was removed rather than corrected.
- [[a superseding delta states the full end state and the superseded one is never applied]] — `supersedes:` replaces a stamped delta without asking the patcher to merge two instructions or derive its own test.
- [[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]] — an old install's log reports "nothing pending" from a partial list; versions catch releases that only reword a delta, at the cost of a warning with nothing missing.
- [[knowledge-commons ships at the weight of the system it generalizes]] — no validator/transactions/lifecycle; scope filtered by "has the reference needed this in a year of real use?"
- [[processing is local to each domain and the commons is receive-only via promotion]] — domains process at home; `/promote` is the commons's only inlet, uniform and `domain:`-stamped.
- [[promotion is scheduled into the process pipeline, never left to memory]] — the process template asks "does this generalize?" so promotion never depends on remembering.
- [[question graduation is triggered where evidence lands, from the plugin, not from the receiving graph]] — a trigger inside the receiving graph's own skill never fires, because promoting sessions don't load it; the check runs at promote's end.
- [[session-chronicle counts entries since the newest deep review, in tested code]] — the count anchored on any dated note, so the review never fired; the anchor is now a review, and the rule is code a test can hold.
- [[the commons is the evidence tier beneath behavioral rules]] — consulted on demand, never ambiently injected; principles graduate to rules with approval and cross-domain evidence.
- [[the knowledge-commons plugin generates project-owned prose, not a runtime engine]] — config drives shapes, interview fills procedures; generated skills are target-owned and expected to drift.
- [[patches are semantic instructions anchored on headings, never diffs]] — headings survive generation byte-identical while bodies diverge; that asymmetry is the whole design.
- [[session transcripts are primary and the chronicle is the lossy fallback]] — **superseded 2026-07-28**; kept as design history. Treated the chronicle as a competing source tier, which is the arrangement the correction removes.
- [[entity recommendation belongs at the type layer, not the instance layer]] — the ask was schema, not notes; five reviews couldn't see it because none checked intent against request.
- [[in-place rewrite of a shipped delta requires that nothing has stamped it]] — the append-only rule protects recorded state; where none exists there is nothing to protect.
- [[processing a live session is not delegable to a subagent]] — the approval gate and the first-person reflection both require having been present.
- [[processing preserves the raw and synthesizes for a human, and extracts from the raw]] — four stages, not two; the synthesis is a sibling output of the raw, never the thing evidence is extracted through.
- [[raw that cannot be published needs a home the spec does not give it]] — D2 says raw commits in-repo and D7's withhold branch says it isn't archived at all; neither covers raw that must be kept and cannot be published.
