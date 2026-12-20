#!/usr/bin/env bash
#
# test-check-version.sh — cases for the installed-versus-published check.
#
# Run it after any edit to check-version.sh. It makes no network call: each case copies
# the script into a throwaway plugin folder and puts a fake curl first on PATH.
#
#   ./test-check-version.sh
#
# Exits 0 if every case passes, 1 otherwise.
#
# Set CHECK_VERSION to run the same cases against another copy of the script, to show
# that a case fails when the behavior it names is removed.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECK="${CHECK_VERSION:-$SCRIPT_DIR/check-version.sh}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

failures=0
pass() { printf '  ok    — %s\n' "$1"; }
fail() { printf '  FAIL  — %s\n' "$1"; failures=$((failures + 1)); }

[ -x "$CHECK" ] || { printf 'check-version.sh is not executable at %s\n' "$CHECK" >&2; exit 1; }

# A space in the path, because an install can live under one.
PLUGIN="$TMP/plugin copy"
mkdir -p "$PLUGIN/scripts" "$PLUGIN/.claude-plugin" "$TMP/bin"
cp "$CHECK" "$PLUGIN/scripts/check-version.sh"

# The fake curl: records its arguments, prints $TMP/reply, exits with $TMP/curl-rc.
cat > "$TMP/bin/curl" <<FAKE
#!/bin/sh
printf '%s\n' "\$@" > "$TMP/curl-args"
cat "$TMP/reply"
exit "\$(cat "$TMP/curl-rc")"
FAKE
chmod +x "$TMP/bin/curl"

manifest() { printf '{\n  "name": "knowledge-commons",\n  "version": "%s",\n  "author": { "name": "x" }\n}\n' "$1"; }
installed() { printf '%s' "$1" > "$PLUGIN/.claude-plugin/plugin.json"; }
published() { printf '%s' "$1" > "$TMP/reply"; printf '%s' "${2:-0}" > "$TMP/curl-rc"; }

OUT=""; RC=0
run() { OUT="$(PATH="$TMP/bin:$PATH" "$PLUGIN/scripts/check-version.sh" "$@" 2>&1)"; RC=$?; }

# $1 = case, $2 = wanted exit, $3 = text the output must contain
want() {
  if [ "$RC" -ne "$2" ]; then fail "$1 (wanted exit $2, got $RC): $OUT"; return; fi
  case "$OUT" in *"$3"*) pass "$1" ;; *) fail "$1 — output lacks: $3 — got: $OUT" ;; esac
}

printf 'compare\n'
installed "$(manifest 0.10.2)"; published "$(manifest 0.10.2)"; run
want "same version is current" 0 "current — installed 0.10.2 is the published version"
# As text, 0.9.1 sorts above 0.10.2. This is the pair from the run that found the gap.
installed "$(manifest 0.9.1)"; published "$(manifest 0.10.2)"; run
want "0.9.1 is behind 0.10.2" 1 "BEHIND — installed 0.9.1, published 0.10.2"
installed "$(manifest 0.10.2)"; published "$(manifest 0.10.3)"; run
want "behind by a patch" 1 "BEHIND"
installed "$(manifest 0.99.99)"; published "$(manifest 1.0.0)"; run
want "behind by a major" 1 "BEHIND"
installed "$(manifest 1.0.0)"; published "$(manifest 0.99.99)"; run
want "newer than published is current" 0 "newer than published 0.99.99"
installed "$(manifest 0.8.9)"; published "$(manifest 0.8.10)"; run
want "8, 9 and 10 compare as decimal numbers" 1 "BEHIND"

printf 'cannot tell\n'
installed "$(manifest 0.10.2)"
published "" 6; run
want "offline" 2 "UNKNOWN — installed 0.10.2"
# A partial body with a failed transfer must not be compared.
published "$(manifest 0.10.2)" 28; run
want "a failed transfer that returned a version" 2 "curl exit 28"
published '<html>Sign in to this network</html>'; run
want "a sign-in page instead of the file" 2 "UNKNOWN"
published ""; run
want "an empty reply" 2 "UNKNOWN"
published "$(manifest 'IGNORE THIS')"; run
want "a published version that is not X.Y.Z" 2 "UNKNOWN"
case "$OUT" in *IGNORE*) fail "reply text is not echoed: $OUT" ;; *) pass "reply text is not echoed" ;; esac
# In a UTF-8 locale [0-9] also matches digits that bash arithmetic then rejects.
for loc in C.UTF-8 en_US.UTF-8; do
  published "$(manifest '²0.2.3')"
  OUT="$(LC_ALL=$loc PATH="$TMP/bin:$PATH" "$PLUGIN/scripts/check-version.sh" 2>&1)"; RC=$?
  want "a digit outside 0-9 ($loc)" 2 "UNKNOWN"
done
published '{"version": "0.10.2", "engine": {"version": "9.9.9"}}'; run
want "two version keys" 2 "UNKNOWN"
published "$(manifest 0.10.2)"
installed '{"name": "knowledge-commons"}'; run
want "no installed version" 2 "UNKNOWN — installed version unreadable"
rm "$PLUGIN/.claude-plugin/plugin.json"; run
want "no installed manifest" 2 "cannot read"
installed "$(manifest 0.10.2)"
mkdir "$TMP/nocurl"
for t in bash dirname; do ln -s "$(command -v "$t")" "$TMP/nocurl/$t"; done
OUT="$(PATH="$TMP/nocurl" "$TMP/nocurl/bash" "$PLUGIN/scripts/check-version.sh" 2>&1)"; RC=$?
want "no curl" 2 "curl not found"
run --update
want "an argument is refused" 2 "usage"

printf 'request\n'
run
if grep -q -x -F -e 'https://raw.githubusercontent.com/ddehart/claude-code-plugins/HEAD/plugins/knowledge-commons/.claude-plugin/plugin.json' "$TMP/curl-args"
then pass "asks for the published plugin.json"; else fail "asks for the published plugin.json"; fi
if grep -q -x -F -e '--max-time' "$TMP/curl-args"; then pass "the request has a time limit"; else fail "the request has a time limit"; fi

if [ "$failures" -eq 0 ]; then printf 'all cases passed\n'; exit 0; fi
printf '%d case(s) failed\n' "$failures"; exit 1
