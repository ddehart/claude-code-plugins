# Changelog

## 2026-07

### 2026-07-28 — pipeline correction: preserve and synthesize (knowledge-commons 0.6.0)

Not a `/process` run. A structural correction to the pipeline itself, implemented from
`docs/specs/knowledge-commons-process-pipeline.md`, plus the graph notes recording it.

**Changed**
- Decisions (1 new, 1 superseded): `processing preserves the raw and synthesizes for a human, and
  extracts from the raw` records the four-stage model. `session transcripts are primary and the
  chronicle is the lossy fallback` is marked superseded with a pointer; its content is unedited.
- Source (1): **no change, and that is a correction.** This entry originally recorded the founding source
  note gaining `raw: unavailable`, on a check that globbed `*claude-code-plugins*` and found nothing. The
  glob was the wrong instrument — the session ran in a `commons-scaffold` worktree, so its transcript sat
  under a different slug and that pattern could never have matched it. The transcript is intact (2.8 MB,
  1,311 lines). The marker has been removed and spec v1.3 reverses the instruction to add it.
- `maps/decisions.md`: entry for the new decision, supersession marker on the old one.
- `.commons.yml`: the chronicle moves from `sources:` to `types.synthesis` (adopted at
  `docs/chronicle/`, outside the graph root); the session tier gains a committed
  `archive: knowledge/sources/raw/` and `gate: public`.
- Both generated skills patched through six template deltas.

**Decided**
- The chronicle is this pipeline's output, not a second input tier. Everything the old arrangement
  needed — a primary/fallback ordering, an overlapping-tier guard, a transcript-survival check — was
  machinery containing that one inversion, and all of it is gone.
- Raw material is archived in-repo and committed. The gitignored-scratch predecessor is what let the
  founding transcript vanish with nothing announcing the loss.

**Learned**
- Verifying a claim is not the same as verifying it against a query that could disprove it. The check
  that "confirmed" the founding transcript was gone was scoped to the one path it could not be in, and it
  was run precisely *because* the note's claim shouldn't be taken on trust. See
  [[a search scoped to one path returned nothing and was reported as absence]].
- The redaction floor's first run reported three findings and silently missed a planted private key:
  a pattern starting with `-` was eaten as grep options, grep exited 2, and stderr was discarded, so
  the miss was shaped exactly like a clean pass. The plant-a-failure test is the only reason it
  surfaced; an exit-code-only assertion stayed green throughout. The test now ships as
  `test-scan-secrets.sh` rather than having been performed once.
- Run against a real session export, the gate returned three hits and all three were false positives —
  prose describing that same test fixture. Concrete evidence for per-hit resolution over a blanket
  policy: withholding would have discarded a 100 KB transcript over three lines of documentation.

**Open**
- The nine existing chronicle entries stop being queued as sources. Those whose transcripts survive are
  reachable by processing the transcript, which will find and link the entry as its synthesis; those
  whose transcripts are gone are reachable through the orphaned path. Neither was done here.


### 2026-07-15 — founding pass: commons-scaffold session `284b79f5`

First `/process` run against the graph (previously an empty scaffold). Source was the raw session
transcript of the knowledge-commons design work, processed at Derek's direction (chosen over the curated
`2026-07-15` chronicle, which remains queued as a future augment).

**Created**
- Source (1): the commons-scaffold session note, keyed off-tier on `session:284b79f5…`.
- Decisions (5): reference-weight shipping, generator-of-project-owned-prose, local-processing/receive-only-commons, promotion-scheduled-not-remembered, commons-as-evidence-tier-beneath-rules.
- Patterns (8): prose+approval-replaces-validator, build-against-demonstrated-need, complexity-generates-its-own-defects, execution-catches-what-review-misses, break-the-self-review-chain, generator-reproduces-template-flaws, ambiguous-prose-is-a-correctness-bug, scaffolder-owns-its-blast-radius.
- Observations (15): evidence for the above, all from this single session.
- Entities (7): knowledge-commons plugin; graph-init, promote, generated process, generated knowledge-graph, dev-workflow spec-writing skills; the commons (concept).
- Reference (1): the `.commons.yml` config schema.
- Map entries added across all six maps.

**Decided (by Derek, via plan approval)**
- Process the raw transcript rather than the chronicle write-up of the same arc.
- Ship all 8 patterns despite one-witness status (each distinct and portable); marked open, no verdicts.

**Learned**
- The founding session is unusually dense: one design session seeded ~13 attractors. Guarded against
  over-proliferation by folding near-duplicate facets (silent/compounding/frequent criterion, planted-failure
  guard-testing, delegate-then-verify) into evidence rather than minting separate attractors.
- Several of the session's lessons were already promoted into the commons during the work itself, and
  several already steer as global rules — so the promotion tail proposes only the genuinely-new claims.

**Open questions**
- The queued `docs/chronicle/2026-07-15.md` covers the same arc; a later chronicle run should augment these
  notes (cross-linked from the source) rather than duplicate them.
- Patterns are one-witness — do future sessions corroborate build-against-demonstrated-need and
  execution-catches-what-review-misses, or are they artifacts of this one build?

### 2026-07-22 — first transcript-tier /process run (session:5912a7cc)

Processed the two-day knowledge-commons session directly from its transcript — the first run under the new
`session` source tier, which is now primary with the chronicle demoted to lossy fallback. Exported via
`meta-claude:session-export` (534 KB / 76k words), inspected by four subagent readers, one per signal class.

Added a third attractor type, `question`, with its directory and map. This graph was the only one of four
without somewhere to hold an unresolved matter — osu and the commons declare `question`, wellstead declares
`hypothesis` and `constraint`. Surfaced because a finding from this very run had no home.

Written: 4 patterns, 2 questions, 5 decisions, 7 observations, 2 entities. Updated
`break the self-review chain with a different agent` with two evidence entries and a qualifier — a
different agent buys independence from execution, never from the author's intent or scope.

72 findings returned; 23 notes written. ~50 were instances of shapes already represented. Two proposed
evidence links to existing patterns were dropped rather than forced: manufacturing corroboration is the
failure the promote screen exists to prevent, and it applies inside a graph as much as across graphs.

All four readers completed their reads and reported nothing until chased. The cause was a briefing error —
they were told to reply in a channel that could not reach the orchestrator — not the fanout property the
pipeline's own delta asserts. That discrepancy is now an open question and a task.

Coverage is partial by construction: the session was still live when processed, so the export ends
mid-conversation. Recorded in the source note's stamp rather than implied away.

[patch-check-suggested] — `/graph-patch` ran today; all six deltas applied and stamped at 0.5.0.

## 2026-07-28 — session f64160a1: the pipeline correction, specced not built

Processed the three-day session that diagnosed why this graph's `/process` pipeline was inverted. Exported
via `meta-claude:session-export` (98 KB / 13,964 words), inspected by four subagent readers, one per signal
class.

**All four reported explicitly and unprompted — the first fanout in this graph to do so.** The difference
was the spawn shape: they were created without `name:`, so their final message is the return value. Earlier
in the same session a *named* cold-read agent went idle four times, ignored two follow-ups and a stand-down,
and was invisible to `TaskList` while `TaskStop` resolved it by name at once. That answers the open question
`does a shared brief explain the original fanout symptom`: yes, but the mechanism is narrower than "a shared
brief" — the brief was wrong only for one spawn shape. The question is marked ready to graduate, and the
correction needs a superseding delta rather than an in-place rewrite, since `step4-explicit-negative` is
stamped here and pending in two other graphs. Task filed.

Written: 1 decision, 1 supersession, 1 pattern, 8 observations. Evidence added to five existing patterns and
one open question. The superseded decision — `session transcripts are primary and the chronicle is the lossy
fallback` — is kept unedited under a banner; it is the clearest instance this graph has of the new pattern
`a workaround written up as a decision stops reading as a workaround`.

Witness counts on all five updated patterns went from one to **two**, not more. Every new instance came from
this single session, and instances within one session are correlated evidence, not independent witnesses.
`a plausible story arrests the investigation` contributed three instances from this one session and is
annotated to say so.

Three of the eight observations record failures in the session's own output, found by the readers and
verified against the repo before recording: a spec revision log left out of order by a scripted
string-insert (fixed in this run); a scoped `find` whose empty result was reported to the user as "no
transcript exists" when the file sat one directory up; and the reference model the whole spec corrects
toward, never opened despite being on disk throughout. That last one is a task, not just a note — the
spec's central premise depends on it.

`maps/sources.md` was missing the previous run's source note as well as this one; both backfilled.

This run used the **pre-fix pipeline** on the session that diagnosed it — no preservation stage, export to
the gitignored directory the spec retires. The source note carries `pre-fix-pipeline: true` so a later
reader does not mistake it for a post-fix artifact. The spec's §6 step 6 calls for a second `/process` run
over this same session once the fix lands; that run, not this one, is the first exercise of all four stages.

[entity-type-gap: template deltas]

**Correction, same day.** The entry above recorded `does a shared brief explain the original fanout symptom`
as answered and ready to graduate, on a spawn-shape mechanism. Retracted while promoting: a claim reaching
the commons from osu-builders-studio the same day reports 43 of 44 delegated workers silent across four
briefs and two task shapes, which that mechanism cannot explain unless all of them were named teammates. The
question is open again with two competing mechanisms and a stated discriminator. The evidence here was n=1
named against n=5 unnamed inside one session, written up as settled — the same shape as three of the
observations this very run recorded. Caught only because `/promote` re-fetches the target before writing.

## 2026-08-01 — /process over session 4475b018: all four stages, for the first time

The first `/process` run to exercise take-in, preserve, synthesize and extract in one pass. Source was
this project's own implementing session — 4.4 MB of JSONL, 430 KB rendered.

**Created**
- Patterns (2): `a stopping rule tuned on one artifact kind measures the wrong thing on another`,
  `each fix round manufactures the next round's defects`.
- Question (1): `can raw material be committed in-repo when sessions span domains` — two settled
  principles here are jointly unsatisfiable over the material actually processed.
- Observations (9), attached across four attractors.
- Synthesis: `docs/chronicle/2026-08-01.md`, written by `meta-claude:session-chronicle` during the run as
  a sibling of extraction. No entry existed; the producer was invoked, not reimplemented.
- Source note with `archive:`, `synthesis:` and the gate record.

**Gate** — 131 findings, all accepted as false positives. A record, and a property of the subject rather
than the risk: the session built a secret scanner, so its transcript is dense with planted fixtures and
scanner output. All 131 were examined; 98 matched fixture strings the session itself coined. The
read-through found no credentials and no personal data — three apparent hits on an address and two emails
were the session's own grep *patterns* from an earlier read-through.

**Learned**
- Passing `name:` to the Agent tool yields an in-process teammate whose output goes to a mailbox; omitting
  it yields a subagent whose final message is the return value. Four named readers went silent and ignored
  follow-ups; four unnamed re-spawns with byte-identical briefs all reported. That is the discriminator
  `does a shared brief explain the original fanout symptom` asked for, since the brief was held constant.
- The mechanism was already recorded in this graph. Its note was read only after the third reader went
  silent, and only because the failure was familiar — a fragile trigger for a load-bearing fact.
- A rule on the path of the work fires reliably and can still prescribe the wrong remedy. *Chase silence*
  fired three times and bought nothing, because chasing a mailbox cannot work.

**Open**
- The archive now holds 850 KB across three transcripts. Per-hit resolution at 131 findings is not what
  D7 imagined; the open question records the collision it sits inside.

[patch-check-suggested] — not a suggestion this run: `/graph-patch` was invoked directly today against
the installed 0.6.0 log and reported no pending deltas, all 12 applied and stamped. Marker recorded so the
monthly cadence suppresses correctly; the prior one is four days old.

## 2026-08-01 — the archive's first real use

Not a `/process` run. PR #71 merged (knowledge-commons 0.6.0), and the two session exports left in the
retired `.claude/session-exports/` were passed through the new preserve stage's redaction gate and moved
into `knowledge/sources/raw/`. That directory is now gone; the archive holds its first material.

**Gate result — 4 findings, all accepted as false positives.** Three were prose in the transcripts
*describing* the gate's own planted-secret fixture; one was a Python `key=` keyword argument. The
read-through found no credentials and no personal data. The other-domain names it did surface (Aiwyn,
osu-builders-studio, wellstead) are already present elsewhere in this public repo, and no employer content
is quoted — only a four-stage shape the merged spec already describes. Nothing redacted, nothing withheld.

**Learned, and it cost a round-trip:** the first read of that gate output was driven by grep counts and a
keyword match against the Never Capture rule, and it recommended withholding. Reading what the references
actually *said* reversed it — no quoted content, names already public, a shape already in the spec. A
count is not a finding. The read-through half of this gate is judgment by design, and judgment exercised
on a tally rather than on the text produces confident answers about the tally.

**Also:** both exports of one session are kept rather than only the fuller one. The 07-28 export (1,295
lines) is what the first processing pass actually read; the 08-01 export (4,078 lines) is the same session
after it grew, identical for its first 1,290 lines. Keeping both makes that note's partial-coverage claim
checkable instead of merely stated.

## 2026-08-01 — session f64160a1, augment pass

Second pass over the same source. The 2026-07-28 run read an export cut at 13:02 while the session kept
going; the transcript had since roughly doubled, and everything after that cut was unprocessed while the
stamp read as complete. That is now its own open question — a date says when a read happened, not how far it
reached, and a run over a live session is inside its own material and necessarily stops short of itself.

Written: 3 patterns, 11 observations, 1 question. Evidence and witness bumps to three existing patterns.

The three new patterns are all failures the graph could not see about itself. **A claim restated into
several artifacts starts reading as corroborated** — "the founding transcript is gone" went from one scoped
search into skill prose, a decision note, a spec's closing argument, and finally a spec *instruction* handed
to another session; during the original diagnosis the skill's own restatement was cited as evidence for the
claim. **Concurrent writers are invisible until write time** — the commons moved between the redundancy
screen and the write with both fetches reporting "already up to date," and two sessions independently wrote
the same decision note. **An index omission silently disables the check that reads it** — the commons claims
map listed 78 of 81, and one of the three missing was the claim closest to a candidate being promoted.

Three observations indict this run rather than its subject. The scoped-search error fired a **third** time
after two instances had been written into the graph the same day, under a pattern named for exactly it —
within-session immunization is not what the graph provides. The previous run's effort-ratio critique never
reached `knowledge/` at all, verified by grep: findings that name a fixable artifact convert into notes and
findings that indict the method producing them do not, and the omission leaves no trace, which is why it is
recorded now. And the augment read a transcript containing the prior run's reader reports verbatim,
including inference explicitly tagged as inference — tags that do not survive re-ingestion.

The chronicle for this session still does not exist. It was offered four times and deferred four times, each
with a locally good reason. The session arguing that a synthesize-for-a-human stage is a required part of
the pipeline is the session that never produced its own.

Todoist tasks were proposed and declined at plan review; no sink ran.

[entity-type-gap: template deltas]

## 2026-11-08 — /process over session 9d4bafbd: the deep-review counter fix

First pass over `session:9d4bafbd`, the session that shipped meta-claude 1.9.0. Approved by Derek at plan
review. The redaction gate's four hits were resolved by him: a host name, five private project names, a
guard hook's name, and a usage figure were redacted, and an agy model label was accepted.

Created: [[session-chronicle counts entries since the newest deep review, in tested code]];
[[a list of negating phrasings cannot be complete, so allow what may follow]];
[[a fail-safe argument holds only if a miss happens once]];
[[a checker changed after seeing results needs each change stated with its reason]];
[[how should a peer-briefed session record where its instructions came from]]; 12 observations; entity
notes for [[meta-claude plugin]] and [[session-chronicle skill]].

Updated: evidence on ten existing patterns. [[prose conventions plus human approval can replace a validator]]
got a boundary case rather than a second witness: a skill that writes with no human approving has no gate
for prose to stand in for. One deviation from the plan: the observation about an ignored permission
allowlist was planned as unattached, and it went under [[execution against real data catches what authoring and review miss]],
since it was found only by running.

Learned: most of the session's lessons were already in the graph. The new ones are about recognition and
failure direction, and about checkers revised after their verdicts.

Synthesis: `docs/chronicle/2026-11-08.md`, the canary for the fixed counter. Its deep review was this
repo's first. It merged four seed questions into one, retired the texture question into a new Established
Context section, and added prompts on reasons written before their analysis and on usable output.

Sinks: two Todoist tasks in `claude code marketplace`: run the script tests in CI, and fix this graph's
Mac-only paths (`-Users-derek-personal-…` in the process skill, `~/Developer/commons` in `.commons.yml`).

Promotions: candidate 4 was skipped as already in the commons, as a claim that a check repaired after seeing
the number it missed agrees by construction. Derek approved the other three, and they landed in the
commons as `bec4085`:
- "a rule an llm executes from prose cannot be tested until it is code"
- "a list of the ways to deny a phrase accepts every denial it does not list"
- "a fail-safe direction is safe only if the miss it accepts does not recur", which is the first evidence
  from a second domain under its question

[patch-check-suggested] — the last `/graph-patch` suggestion was 2026-08-01, so this run raises it. Run
`/graph-patch` to see whether template fixes are pending.

## 2026-11-08 — /process augment over session 9d4bafbd: the evening

A second pass over `session:9d4bafbd`, covering everything after the first pass's 08:01 cut. Approved by
Derek at plan review, with his redaction calls on four new hits.

Created: [[question graduation is triggered where evidence lands, from the plugin, not from the receiving graph]];
[[each stage of a staged pipeline needs its own trigger, and closing one gap exposes the next]]; 5
observations; an entity note for [[graduate skill]].

Updated: evidence on [[build enforcement against demonstrated need, not anticipated failure]] (its deferral
condition met), [[a scaffolder owns its environmental blast radius]],
[[execution against real data catches what authoring and review miss]],
[[break the self-review chain with a different agent]], the decision
[[promotion is scheduled into the process pipeline, never left to memory]], and the question
[[what should a processed stamp record when the source is still open]]. Log lines on the promote and
knowledge-commons entities.

Correction: a draft of this run counted session 9d4bafbd as two pattern witnesses, once per date it spans.
It is counted once. One session is one witness.

Synthesis: a 20:53 entry appended to `docs/chronicle/2026-11-08.md`, with prior content verified
byte-identical. Its lightweight check ran an agy cross-pass and held three single-instance findings as
watch items.

Sinks: none new.

Promotions: Derek approved both, and they landed in the commons as `2ea6080`. Each gave its question a
second domain, so promote's graduation check reviewed both, and Derek approved graduating them (`706d9c4`):
- "settle first the choice the others must adapt to"
- "prior work is found by where the record sits, so put the look where the next work starts"

Both are not yet steering. The trigger lesson was not proposed, because the commons already holds it.

## 2026-11-11 — /process over session df62349c: the entity-type route, anchors and supersession, and two fleet patch runs

Processed live, through the start of this run. All four signal classes reported, by a reader each; the
plan was approved by Derek in one pass.

Gate: the credential scan was clean. Derek ruled on the read-through's hits: redact the trimmed PR draft's
per-graph patch list, one private graph's entity type names and the dates per-graph types were added, and a
private repository's commit subjects, coverage figures, CI run URLs, provider and env var names, and two
branch names. He also asked for the per-graph details removed from the plugin, where this session's own delta
rationale had put them on public main: PR #83, knowledge-commons 0.9.1. Nothing was withheld.

Created: decisions [[a superseding delta states the full end state and the superseded one is never applied]]
and [[a fleet patch run drafts every graph before applying any, under one batched approval]]; pattern
[[a check keyed to the template's literal surface fails copies that diverged on purpose]]; question
[[should graph-patch carry a multi-graph proposal-only mode]]; 10 observations.

Updated: [[patches are semantic instructions anchored on headings, never diffs]] (title-matched anchors,
D23), [[entity recommendation belongs at the type layer, not the instance layer]] (the route is a direct
edit), [[in-place rewrite of a shipped delta requires that nothing has stamped it]] (applied on the
unstamped side). Evidence on [[each fix round manufactures the next round's defects]],
[[execution against real data catches what authoring and review miss]],
[[a check inherits the frame of whoever briefed it]], [[a generator reproduces its template's flaws]],
[[a claim restated into several artifacts starts reading as corroborated]],
[[justifying prose drifts from the thing it justifies]],
[[a list of negating phrasings cannot be complete, so allow what may follow]], and
[[a fail-safe argument holds only if a miss happens once]] (its second witness). Log lines on the
graph-patch, graph-init, and knowledge-commons plugin entities.

Synthesis: `docs/chronicle/2026-11-11.md`. Its lightweight check (agy, Gemini 3.8 Flash (High)) found the
check-placement prompt producing disclaimers rather than checks, and a seeded reviewer finding relayed to
Derek as corroboration; one prompt sharpened, one added.

Sinks: 3 Todoist tasks in claude code marketplace (obsidian sync and patch; the session-export lookup in two
graphs; airbnb-prep's config comment). A fourth was already open and the duplicate was deleted.

Open: two older tasks ("let /process establish an entity tier instead of deferring to a graph-init
re-interview", "...instantiate entity types...") and one on version-pinned plugin paths look resolved by
0.8.0 and 0.9.0; not closed by this run.

Promotions: Derek approved all three, and they landed in the commons as `182cac0`. Two attached to open
questions that were already multi-domain and unreviewed, so promote's graduation check ran both, and Derek
approved each review as proposed:
- `9fc9133`: "what does an approval cost..." graduated two claims to "an approval binds the proposal's text,
  not the act, so the act must run on the one reading the text was written from"; the two proposal-round
  claims, including this run's, moved under "a check cannot establish its own validity".
- `26de749`: "where does feedback land..." graduated three claims, including this run's, to "reactions reach
  whoever is present where the work runs, so an absent author must connect the channel on purpose"; one
  claim moved, one dropped from the question, and the original was retitled.

Both new principles are not yet steering. The third promotion joined the principle on guards written from
lists.


## 2026-12-20 — /process over session 4b9c9c9b: graph-patch says when its log is out of date

Processed by a session the source session started, after the source had archived itself; the export covers
the whole session. All four signal classes reported, by a reader each. Derek approved the plan in one pass.

Gate: the credential scan was clean. Derek ruled on the read-through's hits: redact the output of a
session-list call that named about 40 unrelated private sessions, and two private tool names. Nothing was
withheld.

Created: reference [[claude plugin update trusts the local marketplace copy]]; decisions
[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]] (spec
D25) and [[a generated skill names the plugin skill to run and says nothing about how it works]]; pattern
[[a generated copy that describes its generator goes stale when the generator changes]], whose two
witnesses include two existing observations from session df62349c; 9 observations.

Updated: [[a superseding delta states the full end state and the superseded one is never applied]] (its
second use), [[in-place rewrite of a shipped delta requires that nothing has stamped it]], and
[[the knowledge-commons plugin generates project-owned prose, not a runtime engine]]. Evidence on
[[an index omission silently disables the check that reads it]], [[justifying prose drifts from the thing it justifies]],
[[execution against real data catches what authoring and review miss]],
[[ambiguous prose in an LLM-executed skill is a correctness bug]],
[[break the self-review chain with a different agent]], [[a check inherits the frame of whoever briefed it]]
and [[a claim restated into several artifacts starts reading as corroborated]]. Log lines on the
graph-patch, knowledge-commons and generated process skill entities.

Synthesis: none. The processing session was not present, and
[[processing a live session is not delegable to a subagent]] puts the reflection with the session that did
the work.

Learned: `claude plugin update` judges "latest" from the local catalog clone and updates one scope per run;
the plugin's own staleness check can't reach installs older than itself, so devbox's marketplace auto-update
was turned on the same day.

Sinks: 2 Todoist tasks in claude code marketplace (whether the update steps should mention scope; two
unaddressed code-review nits on `check-version.sh`).

Promotions: Derek approved all four, and they landed in the commons as `699bcda`. One moved tier at
promote's review, from a corroboration claim to a reference note:
- "a description written into copies its author can no longer edit is removed rather than corrected, since
  each correction must be accepted again by every holder", under the derived-form principle
- reference: "claude plugin update judges the latest version from the local marketplace clone, so refresh
  the marketplace first"
- "a rule every exit must state, copied into each exit, misses the exit nobody listed, so route every exit
  through one step that states it", under the guard-from-a-list principle
- "a fix shipped inside the thing it fixes reaches only copies made after it, so existing copies need a
  channel of their own", which made its question eligible. Derek asked for the review, and approved it as
  proposed (`5393a11`): 4 claims graduated to the principle "a correction list built from where a defect
  appears leaves out what produces it…" (this graph's generator claim among them); 2 split off to a question
  on changes under a higher-precedence layer; 3 moved to existing principles, this claim to the derived-form
  one; the 2 that stay sit under the retitled "what makes a fix reach every copy of a rule held in more
  than one place". The new principle is not yet steering.

Pre-existing, not touched: `check-wikilinks.sh` reports one wikilink split across a line break, in the
session f64160a1 source note.

[patch-check-suggested] — last raised 2026-11-08. Run `/graph-patch` to see whether template fixes are
pending for this graph's skills.

[entity-type-gap: plugin scripts] — the graph keeps naming plugin scripts as things a reader looks up:
`check-version.sh`, `scan-secrets.sh`, `check-wikilinks.sh`, session-chronicle's `deep-review-status.py`,
session-export's `export-session.py`. Neither `plugin` nor `skill` covers them. Recommended, not done.

## 2026-12-24 — a script entity type, and one template delta stamped

Not a `/process` run. Derek approved both on 2026-12-20, while wrapping up the session that processed 4b9c9c9b.

Created: the `script` entity type, for executables the plugins ship, with notes for [[check-version script]],
[[check-wikilinks script]], [[deep-review-status script]], [[export-session script]] and
[[scan-secrets script]]. It shares `entities/` and `maps/entities.md`. Both generated skills and the atlas now
name it, which closes the gap that run raised.

Map correction: the meta-claude entry no longer says the repo's only tested scripts live there.

`/graph-patch` (0.11.0, log current): `report-patch-check-no-log-claim` was already satisfied and is stamped.

Later the same day, Derek approved the run's two remaining deltas: `report-wrapped-link-check` in the process
skill and `kg-wrapped-link-check` in the knowledge-graph skill. Runs and captures now end with
`check-wikilinks.sh`. Nothing is pending in the 0.11.0 log.
