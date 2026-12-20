#!/usr/bin/env bash
#
# check-version.sh — is this install of knowledge-commons the latest published one?
# /graph-patch reads a delta log that ships inside the plugin, so an out-of-date install
# answers "nothing pending" about fixes it has never heard of.
#
# Usage:  check-version.sh        (no arguments)
#
# Read-only: it updates nothing. One line on stdout says what was found.
#
# Exit codes: 0 this install is the published version, or newer (a development copy);
# 1 this install is behind; 2 the check could not run (offline, no curl, an unreadable
# version on either side). 2 is not a pass: the install may be out of date.
#
# Installed: the plugin.json beside this script, i.e. the copy this session loaded. That
# is the copy whose log gets read, even when a newer one was installed mid-session.
#
# Published: plugin.json on the public repository's default branch, over HTTPS, no
# account needed. Not the marketplace clone under ~/.claude: that is refreshed only on
# demand, and a stale one calls a stale install "already at the latest version". GitHub
# caches this file for about five minutes, so a release younger than that can be missed.
# A copy installed from a fork is still compared with the original repository.

set -uo pipefail
LC_ALL=C   # so [0-9] below means exactly those ten characters

readonly EXIT_CURRENT=0
readonly EXIT_BEHIND=1
readonly EXIT_UNKNOWN=2

readonly REPO="ddehart/claude-code-plugins"
readonly PUBLISHED_URL="https://raw.githubusercontent.com/$REPO/HEAD/plugins/knowledge-commons/.claude-plugin/plugin.json"

INSTALLED=""

unknown() {
  printf 'check-version: UNKNOWN — installed %s, published version not determined: %s. This install may be out of date.\n' \
    "${INSTALLED:-version unreadable}" "$1"
  exit "$EXIT_UNKNOWN"
}

# Prints the version in the text of a plugin.json. Fails unless the text holds exactly one
# "version" key with a plain X.Y.Z value: anything else (an error page, a manifest whose
# shape changed) is not something to compare. The offending text is never printed, since
# on the published side it came off the network.
read_version() {
  local re='"version"[[:space:]]*:[[:space:]]*"([^"]*)"' text="$1" v
  [[ "$text" =~ $re ]] || return 1
  v="${BASH_REMATCH[1]}"
  text="${text#*"${BASH_REMATCH[0]}"}"
  [[ "$text" =~ $re ]] && return 1
  [[ "$v" =~ ^[0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9}$ ]] || return 1
  printf '%s' "$v"
}

# True when version $1 is lower than $2. By number, not as text: 0.9.1 is below 0.10.2.
lower() {
  local IFS=. i
  local -a a b
  read -r -a a <<< "$1"
  read -r -a b <<< "$2"
  for i in 0 1 2; do
    if (( 10#${a[i]} < 10#${b[i]} )); then return 0; fi
    if (( 10#${a[i]} > 10#${b[i]} )); then return 1; fi
  done
  return 1
}

[ "$#" -eq 0 ] || { printf 'usage: check-version.sh (no arguments)\n' >&2; exit "$EXIT_UNKNOWN"; }

MANIFEST="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." 2>/dev/null && pwd)/.claude-plugin/plugin.json"
[ -r "$MANIFEST" ] || unknown "cannot read $MANIFEST"
INSTALLED="$(read_version "$(< "$MANIFEST")")" || unknown "no single X.Y.Z version in $MANIFEST"

command -v curl >/dev/null 2>&1 || unknown "curl not found on PATH"
BODY="$(curl -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 5 --max-time 15 "$PUBLISHED_URL" 2>/dev/null)" ||
  unknown "could not fetch $PUBLISHED_URL (curl exit $?)"
PUBLISHED="$(read_version "$BODY")" || unknown "no single X.Y.Z version in the reply from $PUBLISHED_URL"

if lower "$INSTALLED" "$PUBLISHED"; then
  printf 'check-version: BEHIND — installed %s, published %s.\n' "$INSTALLED" "$PUBLISHED"
  exit "$EXIT_BEHIND"
fi
if lower "$PUBLISHED" "$INSTALLED"; then
  printf 'check-version: current — installed %s is newer than published %s (a development copy).\n' "$INSTALLED" "$PUBLISHED"
else
  printf 'check-version: current — installed %s is the published version.\n' "$INSTALLED"
fi
exit "$EXIT_CURRENT"
