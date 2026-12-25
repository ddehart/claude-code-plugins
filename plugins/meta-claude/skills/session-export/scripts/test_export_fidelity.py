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


def queued(prompt, kind):
    return {'type': 'attachment', 'attachment': {'type': 'queued_command', 'prompt': prompt, 'origin': {'kind': kind}}}


def export(*entries, **options):
    with tempfile.TemporaryDirectory() as tmp:
        source, target = Path(tmp, 's.jsonl'), Path(tmp, 'out.txt')
        source.write_text(''.join(json.dumps(e) + '\n' for e in entries))
        with redirect_stdout(StringIO()):
            export_session.export_session(source, target, **options)
        return target.read_text()


class WhatPeopleSaid(unittest.TestCase):
    def test_a_message_typed_while_claude_was_working(self):
        self.assertIn('> one at a time please', export(queued('one at a time please', 'human')))

    def test_a_queued_message_that_was_also_recorded_appears_once(self):
        out = export(queued('one at a time please', 'human'), user('one at a time please'))
        self.assertEqual(out.count('one at a time please'), 1)

    def test_the_same_words_said_twice_both_appear(self):
        self.assertEqual(export(user('yes'), user('yes')).count('> yes'), 2)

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

    def test_full_still_redacts(self):
        secret = 'sk-' + 'ant-' + 'api03-' + 'AbCdEfGhIjKlMnOpQrStUvWxYz0123456789'
        self.assertNotIn(secret, export(use('Bash', {'command': 'x'}), result(self.LONG + '\nkey ' + secret), full=True))

    def test_results_after_a_compaction_are_kept(self):
        out = export(use('Bash', {'command': 'x'}), {'type': 'system', 'subtype': 'compact_boundary'}, result('kept'))
        self.assertIn('kept', out)

    def test_control_characters_do_not_make_the_export_binary(self):
        out = export(use('Bash', {'command': 'x'}), result('a\x00b\x07c\tok'))
        self.assertIn('abc\tok', out)

    def test_terminal_colors_are_removed_whole(self):
        self.assertIn('  FAIL now', export(use('Bash', {'command': 'x'}), result('\x1b[31mFAIL\x1b[0m now')))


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
