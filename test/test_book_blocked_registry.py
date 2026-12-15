"""Contracts for BOOK_BLOCKED_REGISTRY.md.

The registry must cover exactly the index positions that are not ``M full``,
match their declared status and scope, and use only declared decision codes.
"""

import importlib.util
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / 'BOOK_BLOCKED_REGISTRY.md'
INDEX_PATH = ROOT / 'BOOK_THEOREM_INDEX.md'
TOOL_PATH = ROOT / 'tools' / 'book_coverage.py'


def load_tool():
    specification = importlib.util.spec_from_file_location(
        'intvalpy_book_coverage_blocked', TOOL_PATH
    )
    if specification is None or specification.loader is None:
        raise RuntimeError('cannot load tools/book_coverage.py')
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def load_registry():
    text = REGISTRY_PATH.read_text(encoding='utf-8')
    match = re.search(r'```json\s*(.*?)```', text, re.S)
    if not match:
        raise RuntimeError('BOOK_BLOCKED_REGISTRY.md has no json block')
    return json.loads(match.group(1)), text


class BlockedRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool()
        cls.registry, cls.text = load_registry()
        cls.index = cls.tool.load_index()
        cls.positions = {
            entry['id']: entry for entry in cls.index['theorems']
        }
        cls.entries = {
            entry['id']: entry for entry in cls.registry['entries']
        }

    def test_entries_are_unique(self):
        identifiers = [entry['id'] for entry in self.registry['entries']]
        self.assertEqual(len(identifiers), len(set(identifiers)))

    def test_every_entry_is_an_index_position(self):
        for ident in self.entries:
            self.assertIn(ident, self.positions)

    def test_status_and_scope_match_the_index(self):
        for ident, entry in self.entries.items():
            position = self.positions[ident]
            self.assertEqual(entry['status'], position['status'], ident)
            self.assertEqual(entry['scope'], position['scope'], ident)

    def test_registry_covers_exactly_the_unfinished_positions(self):
        expected = {
            ident
            for ident, position in self.positions.items()
            if not (position['status'] == 'M' and position['scope'] == 'full')
        }
        self.assertEqual(set(self.entries), expected)

    def test_blocked_by_codes_are_declared(self):
        decisions = self.registry['decisions']
        for ident, entry in self.entries.items():
            self.assertTrue(entry['blocked_by'], ident)
            for code in entry['blocked_by']:
                self.assertIn(code, decisions, (ident, code))

    def test_every_decision_is_used(self):
        used = {
            code
            for entry in self.registry['entries']
            for code in entry['blocked_by']
        }
        self.assertEqual(used, set(self.registry['decisions']))

    def test_unblocking_is_nonempty(self):
        for ident, entry in self.entries.items():
            self.assertTrue(entry['unblocking'].strip(), ident)

    def test_documented_bci_matches_the_index(self):
        match = re.search(r'BCI: ([0-9]+\.[0-9]+)', self.text)
        self.assertIsNotNone(match)
        summary = self.tool.summarize(self.index)
        self.assertAlmostEqual(float(match.group(1)), summary['bci'], places=4)


if __name__ == '__main__':
    unittest.main()
