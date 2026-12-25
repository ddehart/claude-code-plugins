#!/usr/bin/env python3
"""
Export Claude Code session JSONL to UI-style readable text format.
Mimics the output of the /export command.

Requires Python 3.6+ (for f-strings and pathlib).
"""

import bisect
import json
import os
import re
import sys
from pathlib import Path

# Get home directory dynamically
HOME_DIR = os.path.expanduser("~")

# Credential patterns scrubbed from everything the exporter writes. Exports are
# meant to be committed, and a session that inspects its environment (env,
# /proc/<pid>/environ, cat .secrets, curl -v) prints live credentials into the
# JSONL. Keyed secrets keep their name and quotes so the transcript still reads
# sensibly; only the value becomes [REDACTED].
REDACTED = '[REDACTED]'

# Stands in for each character of a secret while the patterns run, so positions
# never move and what one reading of the text finds can be applied to another.
# U+FFFE is never assigned to a character.
MASK = '\ufffe'

# A key that names a secret: anything ending in api_key / access_key /
# secret_key / private_key / token / secret / password / credentials
# (case-insensitive, `_` or `-` separators), or an upper-case env var ending
# in _KEY (OPENAI_KEY). `max_tokens` and `input_tokens` don't match: the name
# has to end at the separator.
_SECRET_NAME = (
    r'(?:(?i:[\w-]*?(?:(?:api|access|secret|private)[_-]?key'
    r'|token|secret|password|passwd|credentials?))'
    r'|[A-Z][A-Z0-9_]*_KEY)'
)
# A quoted value (spaces allowed, JSON-escaped quotes allowed), or a bare run
# that stops at whitespace, quotes, backticks, and the punctuation that
# usually closes the surrounding structure.
_QUOTED_VALUE = r'\\?"[^"\n]*?\\?"|\\?\'[^\'\n]*?\\?\''
_BARE_VALUE = r'[^\s"\'`,;)}\]&]+'
# An auth scheme before the value is kept, so `token: Bearer eyJ...` redacts
# the credential rather than the word "Bearer".
_AUTH_SCHEME = r'(?i:(?:bearer|basic)[ \t]+)?'
_SECRET_VALUE = rf'{_AUTH_SCHEME}(?P<value>{_QUOTED_VALUE}|{_BARE_VALUE})'
_COLON = r'[ \t]*:[ \t]*'
# An unquoted value that reads as a credential rather than code: 16+ chars of
# token alphabet, at least one digit, then the end of the value: whitespace,
# `,`, `;`, a closing quote, backtick, or paren, or the end of the text.
# `token = get_token()` and `password = self.config.password` don't qualify.
def _digit_token(chars, min_len):
    """`min_len` or more characters from `chars`, at least one of them a digit."""
    return rf'(?={chars}*\d){chars}{{{min_len},}}'


_OPAQUE_TOKEN = r'[A-Za-z0-9+/_.~-]'  # base64, base64url, JWT
_CREDENTIAL_LIKE = rf'{_digit_token(_OPAQUE_TOKEN, 16)}=*(?:[\s,;"\'`)]|$)'
_VALUE_QUOTES = re.compile(r'((?:\\?["\'])?)(.*?)((?:\\?["\'])?)')
# References and placeholders, not secrets: $VAR, ${VAR}, $(cmd), %s, {name}
# (f-strings and templates), <name>, and elisions.
_PLACEHOLDER = re.compile(r'\$(?:\{?\w+\}?|\(.*)|%s|\{\w*\}?|<[\w -]*>|\.\.\.|…')

_KEYED_PATTERNS = [
    # NAME=value; NAME = "value"; and NAME = value (INI, WireGuard's
    # `PrivateKey = ...`) when the value looks like a credential.
    # (?<![\w-]) rather than \b: one match attempt per word run, not one per
    # hyphen in it, which made long kebab-case or base64url runs quadratic.
    rf'(?<![\w-])(?P<name>{_SECRET_NAME})'
    rf'(?:[ \t]*=[ \t]*(?=\\?["\']|{_CREDENTIAL_LIKE})|=){_SECRET_VALUE}',
    # "name": value (JSON, Python dicts)
    rf'(?P<q>\\?["\'])(?P<name>{_SECRET_NAME})(?P=q){_COLON}{_SECRET_VALUE}',
    # name: value at line start (YAML, curl -v request and response headers);
    # not mid-sentence, where "token: " is usually prose
    rf'(?m)^[ \t<>*-]*(?P<name>{_SECRET_NAME}){_COLON}{_SECRET_VALUE}',
    # name: value just inside a quote (-H "x-api-key: ..."). Bare values only,
    # so a label like print('nextPageToken:', body) isn't read as a header.
    rf'(?<=["\'])(?P<name>{_SECRET_NAME}){_COLON}{_AUTH_SCHEME}(?P<value>{_BARE_VALUE})',
]

# Credentials recognizable by shape alone, wherever they appear. The
# knowledge-commons plugin's scripts/scan-secrets.sh detects (rather than
# rewrites) an overlapping set; keep the two in mind together.
_BARE_TOKEN_PATTERNS = [
    r'sk-ant-[A-Za-z0-9_-]+',                       # Anthropic API keys and OAuth tokens
    r'\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}',  # OpenAI
    r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}',  # GitHub tokens
    r'\bgithub_pat_[A-Za-z0-9_]{20,}',              # GitHub fine-grained PATs
    r'\bxox[abposr]-[A-Za-z0-9-]{10,}',             # Slack
    r'\bya29\.[A-Za-z0-9._-]{20,}',                 # Google OAuth access tokens
    r'\b1//0[A-Za-z0-9_-]{20,}',                    # Google OAuth refresh tokens
    r'\bAIza[0-9A-Za-z_-]{35}',                     # Google API keys
    r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',               # AWS access key IDs
    r'(?:(?<=bot)|\b)\d{8,10}:[A-Za-z0-9_-]{35}\b',  # Telegram bot tokens, incl. /bot<token>/ URLs
]


def _mask(match, start, end):
    """The match, with string positions start to end masked."""
    return match.string[match.start():start] + MASK * (end - start) + match.string[end:match.end()]


def _mask_value(match):
    """Mask a secret value, keeping its name, separator, and quotes."""
    opening, inner, closing = _VALUE_QUOTES.fullmatch(match.group('value')).groups()
    # Skip references and placeholders, values already masked by an earlier
    # pattern or redacted before this ran, and the lone `-----BEGIN` word the
    # key-block pattern leaves in `KEY=-----BEGIN ...`.
    if (not inner or MASK in inner or REDACTED[:-1] in inner or inner == '-----BEGIN'
            or _PLACEHOLDER.fullmatch(inner)):
        return match.group(0)
    return _mask(match, match.start('value') + len(opening), match.end('value') - len(closing))


# A private key block (PEM, OpenSSH, PGP): the BEGIN line, then body lines of
# base64 or armor headers (Proc-Type:, Version:), with a blank line allowed
# only where more base64 follows. Lines break on real newlines (plus the
# exporter's indent), on JSON-escaped `\n`, or on a single space when the key
# was flattened onto one line (env displays) and key data follows. The END
# line is optional: the exporter cuts long tool results off after a few lines.
_PEM_NEWLINE = r'(?:(?:\\n|\r?\n)[ \t]*|[ ](?=[A-Za-z0-9+/=]{16}|-----END))'
_PEM_LABEL = r'[A-Z0-9 ]*PRIVATE KEY(?: BLOCK)?-----'
# A base64 line has to run to the end of the line, or `Version: ...` would
# match as the base64 line `Version` and end the block early. The end can
# also be the exporter's truncation mark (`...`) or a closing JSON quote.
_PEM_LINE = (
    rf'(?:[A-Za-z0-9+/=]+(?=\\|\r?\n|$|\.\.\.|…|"| )'
    rf'|[A-Z][\w-]*: [^\n\\]*|(?={_PEM_NEWLINE}[A-Za-z0-9+/=]))'
)
_PEM_BLOCK = re.compile(
    rf'(?P<begin>-----BEGIN {_PEM_LABEL})'
    rf'(?:(?P<sep>{_PEM_NEWLINE}){_PEM_LINE})*'
    rf'(?:(?P<body_end>{_PEM_NEWLINE})-----END {_PEM_LABEL})?'
)


def _mask_pem(match):
    """Mask a key block's body, keeping its BEGIN and END lines."""
    if match.group('sep') is None:  # just the armor line, e.g. a grep pattern
        return match.group(0)
    start = re.compile(_PEM_NEWLINE).match(match.string, match.end('begin')).end()
    return _mask(match, start, match.start('body_end') if match.group('body_end') else match.end())


def _mask_all(match):
    return _mask(match, match.start(), match.end())


# The password in scheme://user:password@host (postgres://, https://, and
# redis://:password@host, where the user is often empty). The password runs to
# the last `@` before the host, so raw `/` and `@` inside it (generated
# passwords, which clients like libpq accept) are covered.
# host:8080/path@x is a port and a path, not a password. scp-style
# git@host:path has no `://`, so it never matches.
# Two guards keep this linear: the scheme anchors on (?<![A-Za-z0-9+.-])
# rather than \b (one attempt per dotted or hyphenated run), and the password
# is capped at 1,024 characters, so a long run of `x://` starts can't each scan
# to the end of the run. A longer password goes unredacted (see SKILL.md).
_URL_CREDENTIAL = re.compile(
    r'(?<![A-Za-z0-9+.-])[A-Za-z][A-Za-z0-9+.-]*://[^\s/:@"\']*:'
    r'(?P<value>(?!\d{1,5}/)[^\s"\'`]{1,1024})(?=@[^\s@/?#"\'`]+(?:[/?#\s"\'`]|$))'
)


# Access tokens in URL query strings: capability links (a calendar export
# whose URL alone grants access), pre-signed S3 and GCS links, OAuth codes.
# A parameter starts after `?`, `&`, `;` (so `&amp;` in HTML/XML counts), or
# JSON's `\u0026`. Its value runs to the first character outside the rule's
# alphabet, so a token followed by `,`, `|`, `]`, or an escaped `\n` is still
# caught. Every rule needs a digit in the value. The separator is part of the
# match but not of the value, and _mask_value keeps everything before the
# value, so it survives.
def _query_token(names, chars, min_len, guard=''):
    return re.compile(
        rf'(?:[?&;]|\\u0026){names}='
        rf'(?P<value>{guard}{_digit_token(chars, min_len)})(?!{chars})'
    )


_QUERY_ALPHABET = r'[A-Za-z0-9_.~=-]'  # no `%` or `/`: see the any-name rule
_UUID_OR_GIT_SHA = r'[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}|[0-9a-f]{40}'

_QUERY_TOKEN_PATTERNS = [
    # Signature-style names: 16+ characters of base64, raw (`+`, `/`) or
    # %-encoded.
    _query_token(r'(?i:sig|signature|code|key|x-amz-signature|x-amz-security-token|x-goog-signature)',
                 r'[A-Za-z0-9_.~%/=+-]', 16),
    # `s` is a signature on some links and a search box on others. The any-name
    # rule below already catches a long `s=` token; this one adds short
    # (16-31 character) `s=` signatures. No `+`, so `?s=how+to+configure+nginx`
    # isn't read as a token.
    _query_token(r'[sS]', r'[A-Za-z0-9_.~%/=-]', 16),
    # Any name, when the value is long and random-looking: 32+ characters with
    # a letter. No `%` or `/`, so encoded URLs, searches, and paths stay
    # readable. UUIDs and 40-hex git SHAs (`?ref=<sha>`) are left alone here
    # only, where the name says nothing; `API_KEY=<uuid>` is still redacted by
    # the keyed patterns. Other long hashes, like a `?v=<hash>` cache-buster,
    # are redacted too (SKILL.md).
    _query_token(r'[\w.-]+', _QUERY_ALPHABET, 32, guard=(
        rf'(?!(?:{_UUID_OR_GIT_SHA})(?!{_QUERY_ALPHABET}))(?={_QUERY_ALPHABET}*[A-Za-z])'
    )),
]


# Order matters, in three tiers. Structural passes (key blocks, URL passwords,
# URL query tokens) run first, so a keyed pattern can't redact `-----BEGIN` out
# from under a key body, and a URL keeps its structure with only the secret
# part replaced. Keyed patterns run next, so `GITHUB_TOKEN=ghp_...` keeps its
# name. Shape-only patterns run last. A later pass leaves alone what
# an earlier one already masked (see _mask_value).
REDACTION_PATTERNS = (
    [(_PEM_BLOCK, _mask_pem), (_URL_CREDENTIAL, _mask_value)]
    + [(p, _mask_value) for p in _QUERY_TOKEN_PATTERNS]
    + [(re.compile(p), _mask_value) for p in _KEYED_PATTERNS]
    + [(re.compile(rf'(?i)\b(?:bearer|basic)[ \t]+(?P<value>{_OPAQUE_TOKEN}{{16,}}=*)'), _mask_value)]
    + [(re.compile(p), _mask_all) for p in _BARE_TOKEN_PATTERNS]
)


def secret_ranges(text, gaps=()):
    """Where text holds credential-shaped substrings, as (start, end) pairs.

    gaps: (start, end) pairs, in order, to read as if they weren't there. A
    secret on both sides of a gap covers the gap too.
    """
    pieces, view_starts, text_starts, at, size = [], [], [], 0, 0
    for start, end in [*gaps, (len(text), len(text))]:
        if start > at:
            pieces.append(text[at:start])
            view_starts.append(size)
            text_starts.append(at)
            size += start - at
        at = end
    view = ''.join(pieces)
    for pattern, mask in REDACTION_PATTERNS:
        view = pattern.sub(mask, view)

    def in_text(position):
        piece = bisect.bisect_right(view_starts, position) - 1
        return text_starts[piece] + position - view_starts[piece]

    return [(in_text(m.start()), in_text(m.end() - 1) + 1) for m in re.finditer(MASK + '+', view)]


def replace_ranges(text, ranges):
    """text with [REDACTED] for each range; ranges that touch become one."""
    out, at = [], 0
    for start, end in sorted(ranges):
        if start > at or not out:
            out += [text[at:start], REDACTED]
        at = max(at, end)
    return ''.join(out) + text[at:]


def redact(text):
    """Replace credential-shaped substrings with [REDACTED]."""
    text = text.replace(MASK, '\ufffd')
    return replace_ranges(text, secret_ranges(text))


# Terminal control sequences (titles, character sets, colors, cursor moves), and
# control characters left over, tab and newline aside. One NUL makes git treat the
# whole export as binary, which hides it from diffs and secret scanning.
CONTROLS = re.compile(
    r'\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[0-?]*[ -/]*[@-~]|\x1b[ -/]+[0-~]|\x1b.'
    r'|[\x01-\x08\x0b-\x1f\x7f\ufffe]'
)

# A progress bar redraws with \r, and /proc/<pid>/environ separates with NUL
NEWLINES = re.compile(r'\r\n|\r|\x00')

# What Read, grep and a diff put in front of a line, one or two deep (a numbered
# view of grep output). It hides line-start patterns and private key blocks. Each
# depth is read on its own, since a second prefix can turn out to be the secret's
# own line.
_PREFIX = (
    r'(?:[ \t]*(?:\d+(?:→|\t|:|-)|[+-](?!-{4}(?:BEGIN|END) )|[^:\n]{1,200}:\d+:'
    r'|\S+-\d+-|(?=[^:\n]*[./])[^:\n]{1,200}:))'
)
LINE_PREFIXES = [re.compile(rf'(?m)^{_PREFIX}{{{depth}}}') for depth in (1, 2)]


def clean(text):
    """Text that is safe to write: no control characters, credentials redacted.

    A credential is looked for in three readings of the text: with a mark left
    where each control sequence was, so a token beside one keeps its boundary;
    with the sequences gone, so a token split by one is whole; and with line
    prefixes gone too.
    """
    marked = CONTROLS.sub('\x00', NEWLINES.sub('\n', text))
    plain = marked.replace('\x00', '')
    ranges = secret_ranges(plain)
    for prefix in LINE_PREFIXES:
        ranges += secret_ranges(plain, [m.span() for m in prefix.finditer(plain)])
    marks = [m.start() for m in re.finditer('\x00', marked)]
    if marks:
        ranges += [(start - bisect.bisect_left(marks, start), end - bisect.bisect_left(marks, end))
                   for start, end in secret_ranges(marked)]
    return replace_ranges(plain, ranges)


def generate_edit_diff(old_string, new_string, max_lines=15):
    """Generate a simple diff showing added/removed lines.

    Args:
        old_string: The original text being replaced
        new_string: The new text replacing it
        max_lines: Maximum lines to show in diff (truncate if larger, minimum 2)

    Returns:
        Tuple of (diff_lines, added_count, removed_count)
    """
    # Ensure max_lines is at least 2 to prevent division issues
    max_lines = max(max_lines, 2)

    old_lines = old_string.split('\n') if old_string else []
    new_lines = new_string.split('\n') if new_string else []

    added = len(new_lines)
    removed = len(old_lines)

    diff_lines = []

    # Show removed lines (limited)
    for line in old_lines[:max_lines // 2]:
        diff_lines.append(f"-{line}")

    if len(old_lines) > max_lines // 2:
        diff_lines.append(f"  ... ({len(old_lines) - max_lines // 2} more removed)")

    # Show added lines (limited)
    for line in new_lines[:max_lines // 2]:
        diff_lines.append(f"+{line}")

    if len(new_lines) > max_lines // 2:
        diff_lines.append(f"  ... ({len(new_lines) - max_lines // 2} more added)")

    return diff_lines, added, removed


def format_tool_params(params, tool_name=''):
    """Format tool parameters for display - match native format."""
    if not params:
        return ""

    # For Read operations - just show filename
    if tool_name == 'Read' and 'file_path' in params:
        file_path = params['file_path']
        # Extract just the filename for display (cross-platform)
        return Path(file_path).name

    # For simple single params, show just the value (no key)
    if len(params) == 1 and isinstance(list(params.values())[0], str):
        key, val = list(params.items())[0]
        if len(val) < 50:
            # For description params, show the value directly
            if key in ['description', 'file_path', 'pattern']:
                return val
            return f"{key}: {val}"

    # For complex params, format nicely
    formatted = []
    for key, val in params.items():
        if isinstance(val, str) and '\n' in val:
            formatted.append(f"{key}: |\n  " + val.replace('\n', '\n  '))
        elif isinstance(val, (dict, list)):
            formatted.append(f"{key}: {json.dumps(val, indent=2)}")
        else:
            formatted.append(f"{key}: {val}")
    return '\n      '.join(formatted)


def indent(text):
    return '\n'.join('  ' + line for line in text.split('\n'))


def format_tool_result(content):
    """Format tool result content - keep it concise, match native format."""
    if isinstance(content, str):
        # Very long file contents - just show summary (no extra indent)
        if len(content) > 2000:
            lines = content.split('\n')
            # Count numbered lines (file content)
            numbered_lines = [l for l in lines if l.strip() and '→' in l[:10]]
            if numbered_lines:
                return f"  Read {len(numbered_lines)} lines"
            return f"  ({len(lines)} lines)"

        # Medium-length results - truncate
        if len(content) > 500:
            lines = content.split('\n')
            if len(lines) > 10:
                # Show first few lines with indent
                formatted_lines = ['  ' + line for line in lines[:5]]
                formatted_lines.append(f"    ... ({len(lines) - 5} more lines)")
                return '\n'.join(formatted_lines)
            return '  ' + content[:500] + "..."

        # Short results - indent them
        return indent(content)
    elif isinstance(content, list):
        return '\n'.join(format_tool_result(c) for c in content)
    return str(content)


def extract_session_info(entries):
    """Extract session metadata from entries."""
    info = {
        'version': 'unknown',
        'model': None,
        'cwd': '~',
        'summary': None
    }

    # Count model occurrences to find the most common one
    model_counts = {}

    for entry in entries:
        if entry.get('type') == 'summary' and 'summary' in entry:
            info['summary'] = entry['summary']
        if 'version' in entry:
            info['version'] = entry['version']
        if 'cwd' in entry:
            # Show relative to home directory, matching native format
            cwd = entry['cwd']
            if cwd.startswith(HOME_DIR):
                info['cwd'] = '~' + cwd[len(HOME_DIR):]
            else:
                info['cwd'] = cwd
        if 'message' in entry and 'model' in entry['message']:
            model = entry['message']['model']
            # Only count actual Claude models, not internal references
            if model and model.startswith('claude-') and 'code' not in model:
                model_counts[model] = model_counts.get(model, 0) + 1

    # Pick the most common model
    if model_counts:
        info['model'] = max(model_counts, key=model_counts.get)

    return info


def parse_model_display_name(model_id):
    """Parse model ID to friendly display name.

    Examples:
        claude-opus-4-5-20251101 -> Opus 4.5
        claude-sonnet-4-5-20250929 -> Sonnet 4.5
        claude-3-5-sonnet-20241022 -> Sonnet 3.5
    """
    if not model_id:
        return "Claude"

    model_id = model_id.lower()

    # Extract model family and version
    if 'opus' in model_id:
        family = 'Opus'
    elif 'sonnet' in model_id:
        family = 'Sonnet'
    elif 'haiku' in model_id:
        family = 'Haiku'
    else:
        return "Claude"

    # Extract version number (e.g., "4-5" -> "4.5", "3-5" -> "3.5")
    version_match = re.search(r'(\d+)-(\d+)', model_id)
    if version_match:
        version = f"{version_match.group(1)}.{version_match.group(2)}"
        return f"{family} {version}"

    return family


def format_header(info):
    """Format session header - match native format exactly."""
    model_display = parse_model_display_name(info.get('model', ''))

    lines = []
    lines.append("")  # Leading blank line
    lines.append(" * ▐▛███▜▌ *   Claude Code v" + info['version'])  # Leading space
    lines.append(f"* ▝▜█████▛▘ *  {model_display} · Claude API")
    lines.append(" *  ▘▘ ▝▝  *   " + info['cwd'])
    lines.append("")
    return '\n'.join(lines)


def content_text(content):
    """The readable text of a message's content: a string, or a list of blocks."""
    if isinstance(content, str):
        content = [content]
    parts = []
    for block in content if isinstance(content, list) else []:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and block.get('type') == 'text':
            parts.append(block.get('text', ''))
        elif isinstance(block, dict) and block.get('type') == 'tool_reference':
            parts.append(f"[tool_reference: {block.get('tool_name', '')}]")
        elif isinstance(block, dict) and block.get('type') not in (None, 'tool_result'):
            parts.append(f"[{block['type']}]")
    return NEWLINES.sub('\n', '\n'.join(parts))


COMMAND_TAG = re.compile(r'\s*<(command-name|command-message|command-args|local-command-stdout)>')


def format_command(text):
    """`/name arguments` for a slash command the user ran, or None."""
    name = re.search(r'<command-name>(.*?)</command-name>', text, re.DOTALL)
    if not name:
        return None
    args = re.search(r'<command-args>(.*?)</command-args>', text, re.DOTALL)
    return f"{name.group(1).strip()} {args.group(1).strip() if args else ''}".strip()


def format_message(text, sender):
    """What someone sent. `sender` is the origin kind; None is the user."""
    if not text.strip():
        return None
    if sender is None:
        return f"> {text}"
    label = {'peer': 'Message from another agent', 'task-notification': 'Notification'}.get(sender, f'Message ({sender})')
    return f"◆ {label}:\n{text}"


def sender_of(origin, *markers):
    """The origin kind of a message a person did not type, or None."""
    kind = (origin or {}).get('kind')
    if kind in (None, 'human'):
        return next((marker for marker in markers if marker), None)
    return kind


def format_user_message(entry):
    """Format a message sent to Claude. Tool results are formatted separately."""
    content = entry.get('message', {}).get('content', '')
    sender = sender_of(entry.get('origin'))

    # Meta entries are context the app loaded, unless another agent sent them
    if entry.get('isMeta') and sender not in ('peer', 'task-notification'):
        return None

    if isinstance(content, list) and any(
            isinstance(block, dict) and block.get('type') == 'tool_result' for block in content):
        return None

    text = content_text(content)

    if sender is None and COMMAND_TAG.match(text):
        command = format_command(text)
        return f"> {command}" if command else None

    # Skip content that's just raw tool result JSON
    if text.startswith("[{'tool_use_id'"):
        return None

    return format_message(text, sender)


def format_queued_message(entry):
    """Format a message sent while Claude was working, or None."""
    attachment = entry.get('attachment') or {}
    if attachment.get('type') != 'queued_command':
        return None
    mode = attachment.get('commandMode')
    sender = sender_of(attachment.get('origin'), mode if mode != 'prompt' else None,
                       'automatic' if attachment.get('isMeta') or entry.get('isMeta') else None)
    return format_message(content_text(attachment.get('prompt', '')), sender)


def format_assistant_message(entry, full=False):
    """Format an assistant message with tool uses."""
    msg = entry.get('message', {})
    content = msg.get('content', [])

    if isinstance(content, str):
        content = [{'type': 'text', 'text': content}]

    lines = []

    for block in content:
        if not isinstance(block, dict):
            continue

        block_type = block.get('type', '')

        if block_type == 'text':
            text = block.get('text', '').strip()
            if text:
                lines.append(f"⏺ {text}")
                lines.append("")

        elif block_type == 'thinking':
            # Skip thinking blocks in the UI-style output
            continue

        elif block_type == 'tool_use':
            tool_name = block.get('name', 'Unknown')
            tool_input = block.get('input', {})

            # Format tool name (capitalize, handle special cases)
            display_name = tool_name.replace('_', ' ').title()
            if tool_name == 'Read':
                display_name = 'Read'
            elif tool_name == 'Write':
                display_name = 'Write'
            elif tool_name == 'Edit':
                display_name = 'Edit'
            elif tool_name == 'Bash':
                display_name = 'Bash'
            elif tool_name == 'Task':
                display_name = block.get('input', {}).get('description', 'Task')

            # Format parameters - keep concise for verbose tools
            if tool_name == 'Edit':
                # For edits, show file and diff summary
                file_path = tool_input.get('file_path', '')
                filename = Path(file_path).name if file_path else 'file'
                old_string = content_text(tool_input.get('old_string', ''))
                new_string = content_text(tool_input.get('new_string', ''))

                diff_lines, added, removed = generate_edit_diff(
                    old_string, new_string, sys.maxsize if full else 15)

                lines.append(f"⏺ Update({filename})")
                lines.append(f"  ⎿  Added {added} lines, removed {removed} lines")

                # Show diff preview (indented)
                shown = diff_lines if full else diff_lines[:10]
                for diff_line in shown:
                    lines.append(f"     {diff_line}")
                if len(diff_lines) > len(shown):
                    lines.append(f"     ... ({len(diff_lines) - 10} more diff lines)")
            elif tool_name == 'Write':
                # For writes, just show the file
                file_path = tool_input.get('file_path', '')
                content_lines = tool_input.get('content', '').count('\n') + 1
                filename = Path(file_path).name if file_path else 'file'
                lines.append(f"⏺ Write({filename} - {content_lines} lines)")
                lines.append("  ⎿  ")
                if full:
                    lines.extend('     ' + line for line in content_text(tool_input.get('content', '')).split('\n'))
            elif tool_name == 'Bash':
                # For Bash, show raw command (no description label)
                command = tool_input.get('command', '')
                if command:
                    # Show command directly without labels
                    lines.append(f"⏺ Bash({command})")
                else:
                    lines.append(f"⏺ Bash")
                lines.append("  ⎿  ")
            else:
                # For other tools, format normally
                params = format_tool_params(tool_input, tool_name)
                if params and '\n' in params:
                    lines.append(f"⏺ {display_name}({params})")
                elif params:
                    lines.append(f"⏺ {display_name}({params})")
                else:
                    lines.append(f"⏺ {display_name}")
                lines.append("  ⎿  ")

    return '\n'.join(lines) if lines else None


# Tools whose results are the user's decisions, and how a refusal starts
DECISION_TOOLS = ('AskUserQuestion', 'ExitPlanMode')
REFUSAL = "The user doesn't want to"


def saved_output(entry, stub, own_outputs):
    """The whole of a result that was too large for the session file, or None."""
    stored = entry.get('toolUseResult')
    stored = stored if isinstance(stored, dict) else {}
    named = re.search(r'Full output saved to: (.+)', stub)
    # Only Claude Code's own files, and only this session's when the path comes
    # from the text, since a command or a web page could have written that
    projects = os.path.join(HOME_DIR, '.claude', 'projects')
    for path, root in ((stored.get('persistedOutputPath'), projects), (named and named.group(1).strip(), own_outputs)):
        if not isinstance(path, str) or not root:
            continue
        real, root = os.path.realpath(path), os.path.realpath(root)
        if real.startswith(root + os.sep) and os.path.isfile(real):
            with open(real, encoding='utf-8', errors='replace') as f:
                return f.read()
    whole = stored.get('stdout') or stored.get('content')
    return whole if isinstance(whole, str) else None


def format_tool_result_entry(entry, decisions=(), full=False, own_outputs=None):
    """Format tool result from a user entry - match native format (no blank line after ⎿).

    decisions: ids of the tool calls whose results are never shortened.
    full: shorten nothing.
    own_outputs: the folder where this session saved its oversized results.
    """
    content = entry.get('message', {}).get('content', [])
    lines = []

    for block in content if isinstance(content, list) else []:
        if not isinstance(block, dict) or block.get('type') != 'tool_result':
            continue
        result = block.get('content', '')
        text = content_text(result)

        if full and text.startswith('<persisted-output>'):
            text = saved_output(entry, text, own_outputs) or text + '\n[The rest of this output is missing: its file is gone or unreadable.]'

        if full or block.get('tool_use_id') in decisions or text.startswith(REFUSAL):
            if text:
                lines.append(indent(text))
            continue

        # Skip interrupted requests (noise in export)
        if block.get('is_error') and 'Request interrupted' in text:
            continue

        if isinstance(result, list):
            # Clean formatting for agent results
            for item in result:
                item_text = item.get('text', '') if isinstance(item, dict) and item.get('type') == 'text' else ''
                if not item_text.startswith('agentId:'):
                    lines.extend(line for line in item_text.split('\n') if line.strip())
        elif text:
            # Add result lines directly (no extra indent per native format)
            lines.append(format_tool_result(text))

    return '\n'.join(lines) if lines else None


def export_session(jsonl_path, output_path, full=False):
    """Export JSONL session to UI-style readable text format.

    What people said and what they decided is always kept whole. full=True also
    keeps every tool result, edit and written file, for an export that will be
    the only copy of the session.
    """

    # Read and parse JSONL file with error handling
    try:
        with open(jsonl_path, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"✗ Error: Session file not found: {jsonl_path}")
        sys.exit(1)
    except PermissionError:
        print(f"✗ Error: Permission denied reading: {jsonl_path}")
        sys.exit(1)

    # Parse JSON lines with error handling
    entries = []
    for i, line in enumerate(lines):
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError as e:
            print(f"✗ Error: Invalid JSON on line {i + 1}: {e}")
            sys.exit(1)

    # Extract session info
    info = extract_session_info(entries)

    # Start output with header
    output_lines = []
    output_lines.append(format_header(info))

    decisions = {block.get('id') for entry in entries if entry.get('type') == 'assistant'
                 for block in entry.get('message', {}).get('content', [])
                 if isinstance(block, dict) and block.get('name') in DECISION_TOOLS}

    own_outputs = os.path.join(os.path.splitext(jsonl_path)[0], 'tool-results')

    # Process entries in order
    for entry in entries:
        entry_type = entry.get('type', '')

        # Handle compaction boundary - add visual separator
        if entry_type == 'system' and entry.get('subtype') == 'compact_boundary':
            output_lines.append("═" * 80)
            output_lines.append(" Conversation compacted · ctrl+o for history ")
            output_lines.append("═" * 80)
            output_lines.append("")

        elif entry_type == 'user':
            formatted = format_user_message(entry) or format_tool_result_entry(entry, decisions, full, own_outputs)
            if formatted:
                output_lines.append(formatted)
                # Add blank line after the block (matches native format)
                output_lines.append("")

        elif entry_type == 'assistant':
            formatted = format_assistant_message(entry, full)
            if formatted:
                output_lines.append(formatted)

        elif entry_type == 'attachment':
            formatted = format_queued_message(entry)
            if formatted:
                output_lines.append(formatted)
                output_lines.append("")

    # Write to file with error handling
    output_path = Path(output_path)
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(clean('\n'.join(output_lines)))
    except PermissionError:
        print(f"✗ Error: Permission denied writing to: {output_path}")
        sys.exit(1)
    except OSError as e:
        print(f"✗ Error: Failed to write file: {e}")
        sys.exit(1)

    print(f"✓ Exported session to: {output_path}")
    if info['summary']:
        print(f"  Summary: {clean(info['summary'])}")
    print(f"  File size: {output_path.stat().st_size / 1024:.1f} KB")


if __name__ == '__main__':
    options = [arg for arg in sys.argv[1:] if arg.startswith('--')]
    paths = [arg for arg in sys.argv[1:] if not arg.startswith('--')]
    if not paths or len(paths) > 2 or set(options) - {'--full'}:
        print("Usage: python export-session.py [--full] <session-file.jsonl> [output.txt]")
        print("\n--full keeps every tool result, edit and written file whole. Use it when the")
        print("export will be the only copy of the session.")
        print("\nExample:")
        print("  python export-session.py ~/.claude/projects/.../session-id.jsonl output.txt")
        sys.exit(1)

    export_session(paths[0], paths[1] if len(paths) > 1 else 'session-transcript.txt', full='--full' in options)
