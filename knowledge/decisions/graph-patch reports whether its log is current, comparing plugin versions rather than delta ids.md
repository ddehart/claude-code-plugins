---
genitor: "[[decisions]]"
tags: [knowledge-commons, graph-patch, staleness]
---

# graph-patch reports whether its log is current, comparing plugin versions rather than delta ids

`/graph-patch` reads the delta log that shipped in the installed plugin, and an install moves only when
someone updates it. So "no pending deltas" from an old install is a clean bill of health resting on a
partial list. From 0.11.0 the skill runs `scripts/check-version.sh` first and puts the log's status in
the same sentence as its result. Behind: the report gives both versions and the update commands, then
carries on with the log it has, since its deltas are real. Couldn't check: it says the log may be out of
date and never treats it as current. It never updates the plugin itself.

**Versions, not delta ids.** An id comparison would be exact about new entries, but would call an install
current when a release only reworded a delta or changed the skill, as 0.8.1 and 0.9.1 did. The cost of
comparing versions is a warning that can fire with no delta missing (0.10.1 and 0.10.2 added none), so the
report says the log *may* be missing fixes. The remedy is the same update either way. Revisit if the
warning proves noisy enough to be ignored.

The first draft gave a different reason (comparing ids would mean reading a downloaded log into the
session). When a `/simplify` reviewer proposed comparing ids, the session kept versions and replaced that
reason with this one, after checking it against the manifests of four past releases. See
[[the recorded reason for comparing versions was not the real one until a reviewer challenged it]].

The rest of the design:

- **One plain HTTPS GET** of the published `plugin.json`, needing no account, `gh` or git. Not the local
  marketplace clone, which calls a stale install "already at the latest version"; see
  [[claude plugin update trusts the local marketplace copy]]. HTTPS-only, with timeouts; a failed transfer
  or a reply without exactly one plain `X.Y.Z` version is "couldn't check", and no network text is printed.
- **Exit 0 / 1 / 2, and 2 is never a pass.** An offline check must not read as current.
- **The script compares, not the model.** `0.9.1` and `0.10.2` sort the wrong way as text.
- **"Installed" means the `plugin.json` beside the script**, the copy the session loaded, because that is
  the copy whose log gets read, even when a newer one was installed mid-session.
- **One exit.** Every early stop routes through the report step, so the status rule is written once.
- **Two update commands, the catalog refresh first,** then a restart.

The check reaches only installs that already have it. Older ones need one manual update, which is why
devbox's marketplace auto-update was turned on the same day.

*Decided 2026-12-20 (spec D25). Shipped in knowledge-commons v0.11.0 (PR #88).*

## evidence
- [[a graph-patch run on an old install found every delta applied while two more were published]]
- [[claude plugin update called a stale install the latest version until the catalog was refreshed]]
- [[the recorded reason for comparing versions was not the real one until a reviewer challenged it]]
- [[a rule every exit must state was copied to each early stop until review routed all stops through one]]
- [[version comparison went into a tested script because 0.9.1 and 0.10.2 sort the wrong way as text]]
- [[a staleness check shipped inside a plugin cannot reach installs older than itself]]

## related
- [[a generated skill names the plugin skill to run and says nothing about how it works]]
- [[an index omission silently disables the check that reads it]]
- [[graph-patch skill]]
