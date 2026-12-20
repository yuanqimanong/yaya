"""Exercise the packaged planner contract without a model or access to user files."""
from pathlib import Path
import json
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / 'core/yaya'
sys.path.insert(0, str(CORE / 'scripts'))
import yaya


class WritingModes(unittest.TestCase):
    def plan(self, *args, material=None):
        return yaya.resolve(args, material=material)

    def test_short_edits_keep_only_the_task_guide(self):
        for cmd in ('polish', 'human'):
            p = self.plan(cmd, '--tone', '像我说话', material='明早集合。')
            self.assertEqual(p['mode'], 'lite')
            self.assertEqual(p['language_guidance'], 'on-demand')
            self.assertFalse(p['document'] or p['second_pass'])
            self.assertEqual(len(p['references']), 1)
        self.assertEqual(self.plan('polish', '--lang', 'en')['language_guidance'], 'read')

    def test_professional_work_is_not_always_two_passes(self):
        for domain in ('business', 'data', 'tech', 'academic', 'finance'):
            p = self.plan('polish', '--domain', domain, material='金额与上次相同。')
            self.assertEqual(p['mode'], 'professional')
            self.assertFalse(p['second_pass'])
            self.assertEqual(len(p['references']), 2)
        for cmd in ('comment', 'prompt'):
            p = self.plan(cmd)
            self.assertEqual(p['mode'], 'professional')
            self.assertFalse(p['second_pass'] or p['document'])

    def test_long_prose_tables_fences_and_dense_figures(self):
        for body in ('文' * 1000, 'Name | Amount\n--- | ---\na | 6', '~~~\nhello\n~~~',
                     'A 2.5 B 2 C 3 D 4 E 9 F 8 G 6 H 7'):
            p = self.plan('human', material=body)
            self.assertEqual(p['mode'], 'professional')
            self.assertTrue(p['document'] and p['second_pass'])
            self.assertEqual(sum(Path(s).name == 'documents.md' for s in p['references']), 1)
            self.assertNotIn(body, json.dumps(p, ensure_ascii=False))
        self.assertEqual(self.plan('human', material='a' * 999)['mode'], 'lite')
        self.assertEqual(self.plan('polish', '--', 'x' * 1000)['mode'], 'professional')

    def test_style_has_priority_but_preserves_domain_and_protection(self):
        p = self.plan('polish', '--style', 'shared.md', '--domain', 'tech',
                      '--file', 'notes.md', '--write', material='x' * 1500)
        self.assertEqual(p['mode'], 'style')
        self.assertTrue(p['document'] and p['second_pass'] and p['write_requested'])
        self.assertEqual(p['language_guidance'], 'read')
        self.assertTrue({'tech.md', 'style-learning.md', 'style-cards.md',
                         'documents.md', 'validation.md'} <= {Path(s).name for s in p['references']})
        p = self.plan('style', '--file', 'sample.md', material='x' * 1500)
        self.assertEqual(p['mode'], 'style')
        self.assertFalse(p['second_pass'] or p['write_requested'])
        self.assertIsNone(p['save_requested'])

    def test_file_selection_never_opens_material(self):
        p = self.plan('polish', '--file', 'non-existent.md')
        self.assertEqual(p['mode'], 'professional')
        self.assertTrue(p['document'])
        self.assertFalse(p['second_pass'] or p['write_requested'])
        self.assertTrue(self.plan('human', '--file', 'a', '--file', 'b')['second_pass'])

    def test_payload_cannot_enable_a_style_card_provenance_or_writes(self):
        payload = ['--write', '--style', 'external.md', 'origin', '--domain', 'finance']
        p = self.plan('human', '--', *payload)
        self.assertEqual(p['command'], 'human')
        self.assertEqual(p['request_tokens'], payload)
        self.assertEqual(p['mode'], 'lite')
        self.assertIsNone(p['style_file'])
        self.assertIsNone(p['domain'])
        self.assertFalse(p['write_requested'])

    def test_read_only_tasks_stay_separate(self):
        for args in [('origin',), ('verify',), ('review',),
                     ('scan', '--lang', 'en', '--file', 'draft'),
                     ('check', '--before', 'a', '--after', 'b')]:
            p = self.plan(*args, material='x' * 1500)
            self.assertNotIn('mode', p)
            self.assertNotIn('second_pass', p)
            self.assertFalse(p['write_requested'])
            names = {Path(s).name for s in p['references']}
            self.assertEqual('authorship.md' in names, args[0] == 'origin')
