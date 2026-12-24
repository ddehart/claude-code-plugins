---
genitor: "[[principium]]"
tags: [map]
---

# Entities

Lookup notes for the named nouns of this domain — individual **plugins** (dev-workflow, meta-claude,
pm-workflow, knowledge-commons), **skills**, and the **scripts** the plugins ship. Retrieved by name, never by
association; each may accumulate curated context and a dated interaction log.

## Plugins

- [[knowledge-commons plugin]] — generator plugin that scaffolds project-owned graph tooling; ships no verification machinery.
- [[meta-claude plugin]] — session-chronicle, session-export, self-documentation.

## Skills

- [[dev-workflow spec-writing skill]] — interview-driven spec skill; ran in main context to converge the knowledge-commons spec.
- [[graduate skill]] — reviews a receiving graph's eligible questions one at a time: graduate, split, move, retitle, or hold.
- [[graph-init skill]] — scaffolds the graph and generates the project's process + knowledge-graph skills; has a `--config-only` wiring mode.
- [[promote skill]] — uniform cross-graph promotion; `domain:`-stamps derived claims and commits-and-pushes them.
- [[session-chronicle skill]] — writes the chronicle and evolves the reflective practice; its deep-review count is a tested script since 1.9.0.
- [[the generated knowledge-graph skill]] — project-owned; defines note shapes, conventions, and the one structural rule (evidence supports an attractor).
- [[the generated process skill]] — project-owned orchestrator: resolve → ledger → inspect → plan → run → stamp → report, with an optional promotion tail.

## Scripts

- [[check-version script]] — is this knowledge-commons install the published one? Run by `/graph-patch` before it reads its log.
- [[check-wikilinks script]] — finds wikilinks split across a line break; read-only.
- [[deep-review-status script]] — counts chronicle entries since the newest deep review, for session-chronicle's Step 6.
- [[export-session script]] — renders a session JSONL as redacted, readable text.
- [[scan-secrets script]] — the credential scan in the preserve stage's redaction gate; any non-zero exit means don't archive.

## Concepts

- [[the commons]] — the single cross-domain graph at `~/Developer/commons`; receive-only via `/promote`, the evidence tier beneath the rules.
- [[graph-patch skill]] — propagates template fixes into diverged project-owned skills without regenerating them.
- [[session-export skill]] — renders a session transcript to readable text; resolver for the session source tier.
