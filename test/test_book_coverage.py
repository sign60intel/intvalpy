"""Contracts for BOOK_THEOREM_INDEX.md and tools/book_coverage.py.

The index declares a proof status for each curated book theorem. These tests
make sure the declarations cannot drift from the manifest and the trusted-base
registry.
"""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL_PATH = ROOT / 'tools' / 'book_coverage.py'


def load_tool():
    specification = importlib.util.spec_from_file_location(
        'intvalpy_book_coverage', TOOL_PATH
    )
    if specification is None or specification.loader is None:
        raise RuntimeError('cannot load tools/book_coverage.py')
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class BookCoverageTests(unittest.TestCase):
    """Keep theorem-level book coverage measurable and honest."""

    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool()
        cls.index = cls.tool.load_index()
        cls.lean = cls.tool.load_manifest_claims()
        cls.registry = cls.tool.load_registry_claims()

    def test_index_is_consistent_with_code(self):
        errors = self.tool.validate(self.index, self.lean, self.registry)
        self.assertEqual(errors, [])

    def test_index_has_curated_size(self):
        self.assertEqual(len(self.index['theorems']), 65)

    def test_baseline_statuses_and_bci(self):
        summary = self.tool.summarize(self.index)
        self.assertEqual(summary['n'], 65)
        self.assertEqual(summary['statuses'], {'M': 10, 'C': 11, 'W': 41, 'A': 3})
        self.assertGreaterEqual(summary['bci'], 0.15)
        self.assertLess(summary['bci'], 0.35)

    def test_m_without_lean_theorem_is_rejected(self):
        entry = {
            'id': 'X.1',
            'chapter': 1,
            'status': 'M',
            'scope': 'full',
            'claim': 'formal_ae.inner_estimate.v1',
        }
        errors = self.tool.validate(
            {'theorems': [entry]}, self.lean, self.registry
        )
        self.assertTrue(any('declared M' in error for error in errors))

    def test_w_with_claim_is_rejected(self):
        entry = {
            'id': 'X.2',
            'chapter': 1,
            'status': 'W',
            'scope': 'none',
            'claim': 'kernel.operation_endpoint.v1',
        }
        errors = self.tool.validate(
            {'theorems': [entry]}, self.lean, self.registry
        )
        self.assertTrue(any('must not carry a claim' in error for error in errors))

    def test_unknown_claim_is_rejected(self):
        entry = {
            'id': 'X.3',
            'chapter': 1,
            'status': 'C',
            'scope': 'partial',
            'claim': 'kernel.no_such_claim.v1',
        }
        errors = self.tool.validate(
            {'theorems': [entry]}, self.lean, self.registry
        )
        self.assertTrue(any('not registered' in error for error in errors))

    def test_weights(self):
        self.assertEqual(self.tool.weight({'status': 'M', 'scope': 'full'}), 1.0)
        self.assertEqual(self.tool.weight({'status': 'M', 'scope': 'partial'}), 0.5)
        self.assertEqual(self.tool.weight({'status': 'C', 'scope': 'partial'}), 0.5)
        self.assertEqual(self.tool.weight({'status': 'W', 'scope': 'none'}), 0.1)
        self.assertEqual(self.tool.weight({'status': 'A', 'scope': 'none'}), 0.0)

    def test_generated_map_is_current(self):
        text = self.tool.MAP_PATH.read_text(encoding='utf-8')
        current = self.tool.extract_map_block(text)
        expected = self.tool.render_map_block(self.index).strip()
        self.assertEqual(current, expected)

    def test_write_map_is_idempotent(self):
        text = self.tool.MAP_PATH.read_text(encoding='utf-8')
        block = self.tool.render_map_block(self.index)
        updated = self.tool.update_map_text(text, block)
        self.assertEqual(updated, text)

    def test_missing_markers_are_rejected(self):
        with self.assertRaises(self.tool.CoverageError):
            self.tool.update_map_text('no markers here', 'block')
        with self.assertRaises(self.tool.CoverageError):
            self.tool.extract_map_block('no markers here')


if __name__ == '__main__':
    unittest.main()
