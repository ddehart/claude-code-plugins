#!/usr/bin/env python3
"""
What an export must keep: everything a person said, every decision, and with
--full every tool result.

Run from this directory:
    python3 -m unittest test_export_fidelity.py
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

from test_export_session import ALNUM, armor

SCRIPT = Path(__file__).with_name('export-session.py')
spec = importlib.util.spec_from_file_location('export_session', SCRIPT)
export_session = importlib.util.module_from_spec(spec)
spec.loader.exec_module(export_session)


def user(content, **extra):
    return {'type': 'user', 'message': {'role': 'user', 'content': content}, **extra}


def use(name, tool_input, tid='t1'):
    return {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'id': tid, 'name': name, 'input': tool_input}]}}


def result(content, tid='t1', **extra):
    return user([{'type': 'tool_result', 'tool_use_id': tid, 'content': content, **extra}])


def queued(prompt, kind=None, **extra):
    origin = {'origin': {'kind': kind}} if kind else {}
    return {'type': 'attachment', 'attachment': {'type': 'queued_command', 'prompt': prompt, **origin, **extra}}


def export(*entries, folder=None, **options):
    with tempfile.TemporaryDirectory() as tmp:
        source, target = Path(folder or tmp, 's.jsonl'), Path(tmp, 'out.txt')
        source.write_text(''.join(json.dumps(e) + '\n' for e in entries))
        with redirect_stdout(StringIO()):
            export_session.export_session(source, target, **options)
        return target.read_text()


class WhatPeopleSaid(unittest.TestCase):
    def test_a_message_typed_while_claude_was_working(self):
        self.assertIn('> one at a time please', export(queued('one at a time please', 'human')))

    def test_the_same_words_said_twice_both_appear(self):
        self.assertEqual(export(user('yes'), queued('yes', 'human'), user('yes')).count('> yes'), 3)

    def test_only_a_persons_words_get_the_user_marker(self):
        for entry in (queued('job finished', commandMode='task-notification'), queued('job finished', 'unclassified', isMeta=True),
                      queued('job finished', isMeta=True),
                      queued('job finished', 'task-notification'), user('job finished', origin={'kind': 'plugin'})):
            with self.subTest(entry=entry):
                out = export(entry)
                self.assertIn('job finished', out)
                self.assertNotIn('> job finished', out)
        self.assertIn('> typed it', export(queued('typed it', commandMode='prompt')))

    def test_a_message_about_a_command_tag_is_kept_whole(self):
        text = 'Why does it show <command-name>/clear</command-name>? Fix it.'
        for content in (text, [{'type': 'text', 'text': text}]):
            self.assertIn('> ' + text, export(user(content)))

    def test_a_message_stored_as_blocks_reads_as_text(self):
        out = export(user([{'type': 'text', 'text': 'look at this'}, {'type': 'image', 'source': {}}]))
        self.assertIn('> look at this', out)
        self.assertIn('[image]', out)
        self.assertNotIn("{'type'", out)

    def test_slash_commands_keep_their_arguments(self):
        out = export(user('<command-message>doctor</command-message>\n<command-name>/doctor</command-name>\n'
                          '<command-args>prompt-audit</command-args>'))
        self.assertIn('> /doctor prompt-audit', out)
        self.assertNotIn('<command', out)

    def test_a_slash_command_without_arguments(self):
        self.assertIn('> /clear\n', export(user('<command-name>/clear</command-name>\n<command-args></command-args>')))

    def test_command_output_stays_out(self):
        self.assertNotIn('Set model', export(user('<local-command-stdout>Set model to x</local-command-stdout>')))


class Decisions(unittest.TestCase):
    ANSWERS = 'The user answered: ' + ' '.join(f'"Question {i}?"="{"because " * 40}answer {i}"' for i in range(12))

    def test_answers_are_never_cut(self):
        for content in (self.ANSWERS, [{'type': 'text', 'text': self.ANSWERS}]):
            out = export(use('AskUserQuestion', {'questions': []}), result(content))
            for i in range(12):
                self.assertIn(f'answer {i}"', out)

    def test_answers_are_kept_with_other_results_in_between(self):
        out = export(use('AskUserQuestion', {}, 'ask'), use('Bash', {'command': 'ls'}, 'sh'), result('x' * 900, 'sh'),
                     result(self.ANSWERS, 'ask'))
        self.assertIn('answer 11"', out)


    def test_a_plan_and_a_refusal_are_never_cut(self):
        plan = 'User has approved your plan:\n' + '\n'.join(f'step {i}' for i in range(400))
        self.assertIn('step 200\n', export(use('ExitPlanMode', {}), result(plan)))
        refusal = "The user doesn't want to proceed with this tool use. " + 'because ' * 100 + 'so stop'
        self.assertIn('so stop', export(use('Bash', {'command': 'x'}), result(refusal, is_error=True)))


class OtherAgents(unittest.TestCase):
    def test_a_report_handed_back_by_a_subagent(self):
        report = '<agent-message from="a1">\nThe merge is safe.\n</agent-message>'
        for entry in (user(report, isMeta=True, origin={'kind': 'peer'}), queued(report, 'peer')):
            out = export(entry)
            self.assertIn('The merge is safe.', out)
            self.assertIn('◆ Message from another agent', out)
            self.assertNotIn('> <agent-message', out)

    def test_context_loaded_by_the_app_stays_out(self):
        self.assertNotIn('Base directory', export(user([{'type': 'text', 'text': 'Base directory for this skill'}], isMeta=True)))


class ToolOutput(unittest.TestCase):
    LONG = '\n'.join(f'line {i}' for i in range(900))

    def test_the_reading_view_still_shortens_tool_output(self):
        self.assertIn('(900 lines)', export(use('Bash', {'command': 'x'}), result(self.LONG)))

    def test_full_keeps_every_line_of_a_result(self):
        out = export(use('Bash', {'command': 'x'}), result(self.LONG), full=True)
        for i in (0, 450, 899):
            self.assertIn(f'line {i}\n', out + '\n')

    def test_full_keeps_edits_and_written_files(self):
        old, new = '\n'.join(f'old {i}' for i in range(40)), '\n'.join(f'new {i}' for i in range(40))
        out = export(use('Edit', {'file_path': '/a.py', 'old_string': old, 'new_string': new}),
                     use('Write', {'file_path': '/b.py', 'content': self.LONG}, 't2'), full=True)
        for text in ('-old 39', '+new 39', 'line 899'):
            self.assertIn(text, out)

    def test_full_keeps_results_stored_as_blocks(self):
        blocks = [{'type': 'text', 'text': 'first\n\nsecond'}, {'type': 'image', 'source': {}}, {'type': 'text', 'text': 'agentId: a1\nrest'}]
        out = export(use('Task', {'description': 'x'}), result(blocks), full=True)
        for text in ('  first\n  \n  second', '[image]', 'agentId: a1', 'rest'):
            self.assertIn(text, out)

    def test_full_keeps_a_result_that_mentions_an_interruption(self):
        out = export(use('Bash', {'command': 'x'}), result('log\nRequest interrupted by peer\nend', is_error=True), full=True)
        self.assertIn('Request interrupted by peer', out)

    def oversized(self, folder, **stored):
        stub = '<persisted-output>\nOutput too large (90KB). Full output saved to: elsewhere\n\nPreview (first 2KB):\nline 0\n</persisted-output>'
        return result(stub) | {'toolUseResult': {**stored, **({'persistedOutputPath': str(folder)} if folder else {})}}

    def test_full_brings_back_output_that_was_saved_to_its_own_file(self):
        with tempfile.TemporaryDirectory() as home, mock.patch.object(export_session, 'HOME_DIR', home):
            saved = Path(home, '.claude', 'projects', 'p', 'tool-results', 'b1.txt')
            saved.parent.mkdir(parents=True)
            saved.write_text(self.LONG)
            self.assertIn('line 899', export(use('Bash', {'command': 'x'}), self.oversized(saved), full=True))
            self.assertNotIn('line 899', export(use('Bash', {'command': 'x'}), self.oversized(saved)))
            outside = Path(home, 'private.txt')
            outside.write_text('not a tool result')
            sneaky = saved.parent / '..' / '..' / '..' / '..' / 'private.txt'
            for path in (outside, sneaky):
                self.assertNotIn('not a tool result', export(use('Bash', {'command': 'x'}), self.oversized(path), full=True))
            saved.unlink()
            self.assertIn('line 899', export(use('Bash', {'command': 'x'}), self.oversized(saved, stdout=self.LONG), full=True))
            self.assertIn('output is missing', export(use('Bash', {'command': 'x'}), self.oversized(saved), full=True))

    def test_saved_output_is_found_from_the_stub_when_the_record_has_no_path(self):
        with tempfile.TemporaryDirectory() as home, mock.patch.object(export_session, 'HOME_DIR', home):
            saved = Path(home, '.claude', 'projects', 'p', 's', 'tool-results', 'b1.txt')
            saved.parent.mkdir(parents=True)
            saved.write_text(self.LONG)
            outside = Path(home, 'private.txt')
            outside.write_text('not a tool result')
            other = Path(home, '.claude', 'projects', 'q', 'other', 'tool-results', 'b1.txt')
            other.parent.mkdir(parents=True)
            other.write_text(self.LONG)
            for stored in ({}, [], 'text'):
                for path, kept in ((saved, True), (outside, False), (other, False)):
                    entry = result(f'<persisted-output>\nOutput too large (90KB). Full output saved to: {path}\n\nPreview (first 2KB):\nline 0\n</persisted-output>')
                    out = export(use('Bash', {'command': 'x'}), entry | {'toolUseResult': stored}, folder=saved.parent.parent.parent, full=True)
                    with self.subTest(stored=stored, path=path.name):
                        self.assertEqual('line 899' in out, kept)
                        self.assertEqual('output is missing' in out, not kept)
                        self.assertNotIn('not a tool result', out)

    def test_full_names_blocks_it_cannot_show(self):
        blocks = [{'type': 'tool_reference', 'tool_name': 'WebSearch'}, {'type': 'hologram'}]
        out = export(use('ToolSearch', {'query': 'x'}), result(blocks), full=True)
        self.assertIn('[tool_reference: WebSearch]', out)
        self.assertIn('[hologram]', out)

    def test_full_still_redacts(self):
        secret = 'sk-' + 'ant-' + 'api03-' + 'AbCdEfGhIjKlMnOpQrStUvWxYz0123456789'
        self.assertNotIn(secret, export(use('Bash', {'command': 'x'}), result(self.LONG + '\nkey ' + secret), full=True))

    def test_results_after_a_compaction_are_kept(self):
        out = export(use('Bash', {'command': 'x'}), {'type': 'system', 'subtype': 'compact_boundary'}, result('kept'))
        self.assertIn('kept', out)

    def test_progress_output_reads_as_lines(self):
        out = export(use('Bash', {'command': 'x'}), result('10%\r20%\x1b[?25l\x1b]0;title\x07 done\r\nend'))
        self.assertIn('  10%\n  20% done\n  end', out)

    def test_control_characters_do_not_make_the_export_binary(self):
        out = export(use('Bash', {'command': 'x'}), result('a\x00b\x07c\tok'))
        self.assertNotIn('\x00', out)
        self.assertIn('bc\tok', out)

    def test_terminal_colors_are_removed_whole(self):
        self.assertIn('  FAIL now', export(use('Bash', {'command': 'x'}), result('\x1b[31mFAIL\x1b[0m now')))


class SecretsBehindPrefixes(unittest.TestCase):
    """A line number, a file name or a diff sign in front must not hide a secret."""
    KEY = [ALNUM[i:] + ALNUM[:i] for i in range(26)]
    ARMOR = [armor('BEGIN', 'RSA '), *KEY, armor('END', 'RSA ')]
    YAML = [f'setting{i}: value{i}' for i in range(60)] + ['password: hunter2zz']

    def leaks(self, *entries, **options):
        out = export(*entries, **options)
        return [secret for secret in [*self.KEY, 'hunter2zz'] if secret in out]

    def test_numbered_and_searched_files(self):
        for lines in (self.ARMOR, self.YAML):
            for style in ('{n}\t{line}', '     {n}→{line}', '/etc/app.yml:{n}:{line}', 'app.yml-{n}-{line}', '{n}:{line}', '{n}-{line}',
                          'app.yml:{line}', 'my dir/app.yml:{n}:{line}', '{n}\tapp.yml:{line}'):
                text = '\n'.join(style.format(n=n, line=line) for n, line in enumerate(lines, 1))
                for full in (True, False):
                    with self.subTest(style=style, full=full, first=lines[0][:12]):
                        self.assertEqual(self.leaks(use('Read', {'file_path': '/k'}), result(text), full=full), [])

    def test_edits(self):
        for lines in (self.ARMOR, self.YAML):
            for old, new in (('\n'.join(lines), 'x'), ('x', '\n'.join(lines))):
                for full in (True, False):
                    self.assertEqual(self.leaks(use('Edit', {'file_path': '/k', 'old_string': old, 'new_string': new}), full=full), [])

    def test_a_key_that_an_edit_only_partly_changes(self):
        text = '\n'.join('-+ '[n % 3] + line for n, line in enumerate(self.ARMOR))
        self.assertEqual(self.leaks(use('Bash', {'command': 'git diff'}), result(text), full=True), [])

    def test_a_color_code_inside_a_secret(self):
        for start, stop in (('\x1b[31m', '\x1b[0m'), ('\x1b(B', '\x1b(B'), ('\x08', '\x07')):
            key = '\n'.join([*self.ARMOR[:3], start + self.ARMOR[3] + stop, *self.ARMOR[4:]])
            with self.subTest(start=start):
                self.assertEqual(self.leaks(use('Bash', {'command': 'x'}), result(key), full=True), [])
                out = export(use('Bash', {'command': 'x'}), result(f'{start}gh' + f'p_{ALNUM[:24]}{stop}{ALNUM[24:]} done{stop}'))
                self.assertNotIn(ALNUM[24:], out)
                self.assertIn('[REDACTED] done\n', out)

    def test_a_url_password_on_a_diff_line(self):
        for url in ('postgres://app:<S>@ip-10-0-0-1.ec2/app', 'https://u:<S>@db-01-prod/x', 'redis://:<S>@redis-12345-c1.cloud:6379', 'a.b://u:<S>@h/x'):
            for before in ('+', '-', '3\t+', '12:', 'app.yml:7:'):
                with self.subTest(url=url, before=before):
                    self.assertEqual(export_session.clean(before + url.replace('<S>', 'Hunter2Hunter2')), before + url.replace('<S>', '[REDACTED]'))

    def test_a_value_that_looks_like_a_second_prefix(self):
        end = 'S3CRET' + 'valueX9'
        for line in (f'-OPENAI_KEY=a/b:{end}', f'-OPENAI_KEY="+1-2-{end}"', f'5\tpassword:abc-12-{end}', f'5\tpassword:1234:{end}',
                     f'a.env-12-OPENAI_KEY=ab.cd:{end}', f'-SERVICE_KEY=1b2c-1234-5678-{end}'):
            with self.subTest(line=line):
                self.assertNotIn(end, export_session.clean(line))

    def test_a_removed_character_never_joins_a_token_to_a_word(self):
        ghp = 'gh' + 'p_' + ALNUM
        for scrub in (export_session.clean, export_session.redact):
            self.assertNotIn(ALNUM, scrub(f'foo\ufffe{ghp}'))

    def test_a_secret_that_starts_like_a_prefix(self):
        bot = '1234567' + '890:' + (ALNUM * 2)[:35]
        self.assertEqual(export_session.clean(f'{bot}\n3\t{bot}'), '[REDACTED]\n3\t[REDACTED]')

    def test_a_secret_found_inside_another_ends_with_the_longer_one(self):
        self.assertEqual(export_session.replace_ranges('0123456789', [(4, 5), (2, 8), (8, 9)]), '01[REDACTED]9')

    def test_only_the_key_loses_its_line_numbers(self):
        lines = ['first', *self.ARMOR, 'last']
        out = export(use('Read', {'file_path': '/k'}), result('\n'.join(f'{n}\t{line}' for n, line in enumerate(lines, 1))), full=True)
        self.assertIn('  1\tfirst\n  2\t-----BEGIN', out)
        self.assertIn(f'{len(lines)}\tlast', out)

    def test_line_numbers_survive_when_nothing_is_secret(self):
        self.assertIn('  1\tdef main():\n  2\t    pass', export(use('Read', {'file_path': '/k'}), result('1\tdef main():\n2\t    pass')))

    def test_a_numbered_key_inside_an_agents_report(self):
        report = 'I found this:\n' + '\n'.join(f'{n}\t{line}' for n, line in enumerate(self.ARMOR, 1))
        self.assertEqual(self.leaks(queued(report, 'peer')), [])

    def test_a_bare_return_in_a_written_file_is_still_a_line_break(self):
        self.assertIn('     one\n     two', export(use('Write', {'file_path': '/a', 'content': 'one\rtwo'}), full=True))

    def test_control_characters_next_to_a_secret(self):
        ghp, aws = 'gh' + 'p_' + ALNUM, 'AK' + 'IA' + 'ABCDEFGHIJ234567'
        for text, secret in ((f'SHELL=/bin/bash\x00OPENAI_KEY={ALNUM}\x00A=1', ALNUM), (f'x\x00{ghp}\x00y', ghp), (f'a\x00{aws}\x00b', aws),
                             (f'working\r{ghp}', ghp), (f'\x1b]0;title\x07{ghp}', ghp), (f'{ghp[:12]}\x1b[31m{ghp[12:]}', ghp),
                             (f'token\x1b[0m{ghp}', ghp)):
            with self.subTest(text=text[:20]):
                out = export(use('Bash', {'command': 'x'}), result(text))
                self.assertNotIn(secret, out)


class CommandLine(unittest.TestCase):
    def run_it(self, *args):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp, 's.jsonl')
            source.write_text(json.dumps(use('Bash', {'command': 'x'})) + '\n' + json.dumps(result(ToolOutput.LONG)) + '\n')
            target = Path(tmp, 'out.txt')
            got = subprocess.run([sys.executable, str(SCRIPT), *[a.format(s=source, t=target) for a in args]], capture_output=True, text=True)
            return got.returncode, target.read_text() if target.exists() else ''

    def test_full_flag_works_before_or_after_the_paths(self):
        for args in (('--full', '{s}', '{t}'), ('{s}', '{t}', '--full')):
            code, out = self.run_it(*args)
            self.assertEqual(code, 0)
            self.assertIn('line 899', out)

    def test_an_unknown_option_is_refused(self):
        self.assertEqual(self.run_it('--fulll', '{s}', '{t}')[0], 1)


if __name__ == '__main__':
    unittest.main()
