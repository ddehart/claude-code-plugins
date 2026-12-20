# knowledge-commons

A generator for per-project knowledge graphs with cross-domain promotion.

Personal knowledge systems die the same way: automated **capture** with no **refinement**
stage. Notes accumulate, nothing gets connected, and the vault quietly becomes a graveyard.
This plugin generalizes a working alternative — a living graph where an LLM is the primary
writer following prose conventions, a human approves every plan, and there is *no* validator,
lifecycle machinery, or enforcement layer in the write path. Graph health rests on two things:
good conventions and human-in-the-loop approval.

The plugin does two jobs:

1. **Stand up a graph in any project** — `graph-init` interviews you, writes a `.commons.yml`
   config, scaffolds the graph skeleton, and generates two *project-owned* skills (`/process`
   and `/knowledge-graph`) tuned to that domain.
2. **Move portable claims across domains** — `promote` derives a domain-independent claim out
   of the graph that produced it and into a personal **commons**, and from the commons into the
   instruction tier (`~/.claude/rules/`).

> The plugin never contains knowledge. It ships templates and conventions; the graphs, configs,
> and notes it generates live in your own project repos. Every example in this plugin is
> fresh-authored (an orchard, a small shop called "shopcraft") and references nothing private.

📊 **[Visual overview →](https://claude.ai/code/artifact/e84a13d9-2bed-40c1-aee9-706ccfd4e49d)** —
an at-a-glance tour of the generator, one run of `/process`, the promotion topology
(project graphs → commons → rules), the anatomy of a promoted claim, and what the design
deliberately omits.

## Installation

```bash
# Add the marketplace (once per machine)
/plugin marketplace add ddehart/claude-code-plugins

# Install the plugin
/plugin install knowledge-commons@ddehart-plugins
```

## Skills

| Skill | Invoke | What it does |
|-------|--------|--------------|
| `graph-init` | `/graph-init` | Scaffold a new graph in the current project, or wire an existing hand-built graph into promotion (`--config-only`). Interviews, writes `.commons.yml`, scaffolds the atlas/maps/type directories, and generates the project-owned `process` and `knowledge-graph` skills. |
| `promote` | `/promote` | Derive a portable claim from a source graph into a target graph or the instruction tier, with association and human approval. |
| `graduate` | `/graduate` | Walk a receiving graph's eligible open questions (evidence from two or more domains), one at a time. Each review tests whether the claims share one mechanism and one remedy, then proposes moves: graduate to a principle, split off new questions, move claims to an existing note, retitle, or hold. |
| `graph-patch` | `/graph-patch` | Propagate template fixes into a project's already-generated, hand-sharpened skills — without regenerating them. Reads the delta log, applies each pending semantic change by judgment, verifies it landed, records what was applied. Says so when the installed plugin, and so its log, is behind the published version or couldn't be checked. |

All four auto-trigger from natural phrasing too — "set up a knowledge graph", "does this
generalize?", "promote this to the commons", "what's ready to graduate?", "what template fixes am I
missing?" — not just the slash commands.

Three helper skills aren't slash commands. Generated skills invoke them by name, which is how a skill
living in a project reaches the plugin's files without a path into the plugin's install.

| Skill | What it does |
|-------|--------------|
| `conventions` | Loads the full `references/graph-conventions.md` from the installed plugin version. |
| `scan-secrets` | Runs `scripts/scan-secrets.sh` over rendered material for a redaction gate and reports the exit code verbatim; any non-zero exit means don't archive. |
| `check-wikilinks` | Runs `scripts/check-wikilinks.sh` over a graph root and reports the exit code verbatim: non-zero when a `[[wikilink]]` is split across a line break, which hard-wrapped prose does silently to long titles. Read-only. Raw archives (each tier's `archive:` directory) are not read. Generated skills run it before they report. |

## How it works

### The graph

Every graph shares one shape (the full contract is in
[`references/graph-conventions.md`](references/graph-conventions.md)):

- **One navigation root** — an `atlas`. The atlas links to **maps**; maps link to **notes**;
  notes link laterally to each other. A note's place in the navigation tree is always through
  the single map that owns it (its `genitor:`).
- **Maps are category headings over bullet-line entries.** Reading straight down an attractor
  map reads the distilled corpus, because each entry carries a one-clause "so what."
- **The one structural rule:** evidence must support at least one attractor, recorded in both
  places — the evidence note's `supports:` frontmatter *and* the attractor's `## evidence`
  section. This bidirectional edge is what keeps a graph from decaying into a flat taxonomy.

### Note types

A graph declares which type roles it needs during the interview. The vocabulary:

| Role | What it is |
|------|-----------|
| **source** | Raw, preserved input (a chronicle entry, a call, a thread). The one type that keeps its source's own words. Carries the `processed` ledger stamp so re-runs accumulate history. |
| **evidence** | One atomic, provenanced observation or claim — and a `supports:` link. |
| **attractor** | Accumulates evidence and states the payoff up front. *Open* attractors (patterns, questions) gather evidence with no verdict; *settled* ones (decisions) carry reasoning. |
| **entity** *(optional)* | The nouns a graph keeps returning to. Retrieved by lookup, never by association; never promoted. |
| **synthesis** *(optional)* | A note distilling a rich bounded source (a meeting, a call, a session) for a human reader. A *sibling* of the atomic evidence, not an intermediate the evidence passes through — both come from the raw material, and evidence is extracted from the raw. May be an existing project artifact adopted at the path it already occupies. |
| **reference** *(optional)* | Lookup-only, unbounded facts that are never an association surface. |

### The commons and promotion

The **commons** is a personal cross-domain graph — the tier where a pattern seen in one domain
can meet the same pattern from another. `promote` is the single uniform mechanism that feeds it:

- The test that defines the operation: **would this claim stay true and useful if its source
  domain vanished?** Strip everything specific to the source's entities, people, tools, and
  events; if a claim survives, it promotes.
- A promoted note is *derived*, never moved — the source note is untouched. It's re-dated by its
  promotion, and all its wikilinks must resolve inside the target graph.
- Promotion **associates**: the claim supports an existing principle, attaches to an open
  question, or (default for a first-of-its-kind claim) opens a new question. Attractors earn
  their names from accumulated evidence.
- **Questions graduate once a second domain backs them**, and two domains is a prompt to check the
  question's coherence, not a signal to graduate. A review asks whether the claims share one mechanism
  and one remedy. Usually they don't yet: the question splits, or some claims move to a note that
  already says what they say. When they do, a new principle is written and the question is kept as its
  record. `promote` offers that review the moment a promotion makes a question eligible, and `graduate`
  walks the backlog. Each reviewed question is stamped, so it comes back only when new evidence lands.
- The commons graduates its own held principles one tier further — into `~/.claude/rules/`, as
  behavioral rules — via the same flow.
- Every promotion is **human-approved**: the skill proposes the full derived note and its map
  updates, and waits. "Skip," "edit," and "not yet" are all valid answers.

Knowledge accrues as a byproduct of work: one plan approval per `/process` run, no manual
authorship, and every graph with a `promotes-to:` asks "does any of this generalize?" as part
of the run.

## What `graph-init` generates

Run in the target project (not this plugin repo), `graph-init` writes real, project-owned files:

```
<project>/
  .commons.yml                        # config: graph, types, sources, sinks, promotes-to
  <graph.root>/
    <atlas>.md                        # the single navigation root
    maps/                             # one seeded map per type that holds notes
    <type dirs>/                      # evidence, attractors, entities, reference, sources…
    sources/raw/                      # committed archive of raw material too large to inline
    changelog.md
  .claude/skills/
    process/SKILL.md                  # the domain's /process orchestrator
    knowledge-graph/SKILL.md          # the domain's conventions + extraction workflow
```

The generated skills are yours to sharpen from real runs — nothing generated is a stub or a
wrapper around this plugin's skills. Only the *templates* in
[`references/templates/`](references/templates/) get instantiated.

**Two modes:**

- **Full** (`/graph-init`) — set up a graph from scratch via the six-block interview.
- **Config-only** (`/graph-init --config-only`) — write just `.commons.yml` for a graph that
  already has working hand-written skills, so `/promote` has something to read.

**The commons itself** is a fixed preset (no sources, no sinks — everything arrives by
promotion), scaffolded the first time a domain graph names a commons that doesn't exist yet.

## Keeping generated skills current

Because generated skills are project-owned and get sharpened by hand, a template fix in this
plugin reaches nothing that was already generated. Across three live graphs, section headings
survive generation byte-identical while bodies diverge by up to 78% — so `graph-patch` anchors on
exact heading text and applies **semantic instructions by judgment**, never a textual diff and
never a regeneration. Live graphs number `process` stages differently (0.6.0 renumbered fresh graphs;
patched ones kept their numbers), so for that file the match ignores the stage number and compares the
title exactly.

Each patchable change is recorded as a **delta** in
[`references/deltas.md`](references/deltas.md), carrying an `anchor`, an `instruction`, a
`rationale`, and a `satisfied-test`. Running `/graph-patch` inside a project applies every delta
that project hasn't seen, one at a time, showing the concrete diff against that project's own
prose and waiting for approval on each. Applied ids are recorded in the `generated:` block of the
project's `.commons.yml`.

The log a run reads is the installed plugin's, so `/graph-patch` first compares the installed version
with the published one (`scripts/check-version.sh`, one HTTPS request to GitHub, no account needed). If
the install is behind, or the check can't run, the report says so beside its result. It never updates the
plugin. To update, run both of these from the project, then restart Claude Code; without the first, the
second can call an old version the latest. Or turn on auto-update for the marketplace, in the Marketplaces
tab of `/plugin`.

```bash
claude plugin marketplace update ddehart-plugins
claude plugin update knowledge-commons@ddehart-plugins
```

> **Maintainer rules — both non-optional.** Editing any plugin component requires bumping the
> version in `.claude-plugin/plugin.json` *and* the matching marketplace entry. Editing any file
> under `references/templates/` additionally requires writing its delta entry in
> `references/deltas.md`, in the same commit. A forgotten delta leaves the plugin looking correct
> while every downstream graph stays silently broken — the exact failure `graph-patch` exists to
> prevent. See [`.claude/rules/plugin-updates.md`](../../.claude/rules/plugin-updates.md) and
> [`.claude/rules/template-deltas.md`](../../.claude/rules/template-deltas.md).

## Layout

```
plugins/knowledge-commons/
  .claude-plugin/plugin.json
  skills/
    graph-init/SKILL.md               # the generator
    promote/SKILL.md                  # the cross-domain derivation mechanism
    graduate/SKILL.md                 # the backlog walk — reviews eligible questions
    graph-patch/SKILL.md              # the maintainer — propagates template fixes
    conventions/SKILL.md              # helper: loads the full conventions for generated skills
    scan-secrets/SKILL.md             # helper: runs the floor scan for generated skills
    check-wikilinks/SKILL.md          # helper: runs the wrapped-link check for generated skills
  scripts/
    scan-secrets.sh                   # the redaction gate's deterministic floor
    test-scan-secrets.sh              # its planted-secret test
    check-wikilinks.sh                # fails on a [[wikilink]] split across a line break
    test-check-wikilinks.sh           # its fixture test
    check-version.sh                  # installed version against the published one, for graph-patch
    test-check-version.sh             # its test (fake curl, no network)
  references/
    graph-conventions.md              # the shared note/map/frontmatter contract
    graduation.md                     # the review procedure graduate and promote share
    deltas.md                         # the append-only delta log /graph-patch reads
    templates/
      process.md                      # → generated <project>/.claude/skills/process
      knowledge-graph.md              # → generated <project>/.claude/skills/knowledge-graph
```

## Design philosophy

- **No verification machinery.** No validator, no write-time gates, no transactions, no
  lifecycle enforcement. Graph health is prose conventions plus plan approval. If real use ever
  produces real structural drift, a check earns its way in that day — evidence first. One has:
  `check-wikilinks` (0.10.0), after hard wrapping split links in five graphs and a hand repair
  did not stay repaired. It runs after the writes and before the report, and it only reads: it is
  not a gate on a write and it never makes one.
- **Pull, not push.** No ambient injection. Consultation is "what do we know about X?" → read
  the maps, follow the links.
- **No retrieval infrastructure.** No MCP server, embeddings, or vector search. The association
  surface is small and read directly.
- **Weight matches the reference.** The living reference graph runs on ~1,150 lines of prose.
  Earlier iterations of this plugin accumulated an executable validator, write transactions, and
  a federation registry that solved problems a human-in-the-loop workflow demonstrably doesn't
  have. All of it was reverted; this plugin carries forward only what survived — the generator
  model, the config/procedure split, the note conventions, and promotion-as-derivation.

See [`docs/specs/knowledge-commons.md`](../../docs/specs/knowledge-commons.md) for the full
specification and design history.
