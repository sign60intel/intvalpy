"""Contracts for claim metadata: kind and book references.

P0.3/P0.4 of BOOK_COVERAGE_PLAN.md add two non-wire fields to every
trusted-base claim:

* ``kind`` — ``theorem`` (Lean-backed), ``contract`` (proof-carrying but not
  Lean), or ``applicability`` (a contract whose external hypothesis already
  contains the theorem it is named after);
* ``book_reference`` — the theorem number in BOOK_THEOREM_INDEX.md.

These tests keep the metadata consistent with the manifest, the index and the
registry.
"""

import json
import re
import unittest
from pathlib import Path

import intvalpy as ip

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / 'proofs' / 'theorem_manifest.json'
INDEX_PATH = ROOT / 'BOOK_THEOREM_INDEX.md'

APPLICABILITY = {
    'solver.theorem.preconditioning_section_7_5.v1',
    'solver.theorem.krawczyk_uniqueness.v1',
    'solver.theorem.oettli_membership.v1',
    'solver.theorem.oettli_section_9_1_cell_feasibility.v1',
    'solver.theorem.checked_cell_prefix.v1',
    'solver.theorem.pss_pps_bounds_guarantee.v1',
    'solver.theorem.formal_ae_inner.v1',
    'solver.theorem.formal_ae_maximality.v1',
}


def load_manifest_claims():
    data = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
    return {item['bound_claim'] for item in data['theorems']}


def load_index():
    text = INDEX_PATH.read_text(encoding='utf-8')
    match = re.search(r'```json\s*(.*?)```', text, re.S)
    if not match:
        raise RuntimeError('BOOK_THEOREM_INDEX.md has no json block')
    return json.loads(match.group(1))


class ClaimMetadataTests(unittest.TestCase):
    """Keep claim kind and book references honest."""

    @classmethod
    def setUpClass(cls):
        cls.claims = ip.trusted_base_claims()
        cls.lean = load_manifest_claims()
        cls.index = load_index()
        cls.index_ids = {entry['id'] for entry in cls.index['theorems']}

    def test_every_claim_has_a_kind(self):
        for claim in self.claims:
            self.assertIn(ip.claim_kind(claim), ip.CLAIM_KINDS)

    def test_kind_matches_manifest(self):
        for claim in self.claims:
            expected = 'theorem' if claim in self.lean else None
            kind = ip.claim_kind(claim)
            if expected == 'theorem':
                self.assertEqual(kind, 'theorem', claim)
            else:
                self.assertIn(kind, {'contract', 'applicability'}, claim)

    def test_applicability_is_exactly_the_solver_theorem_contracts(self):
        found = {
            claim for claim in self.claims
            if ip.claim_kind(claim) == 'applicability'
        }
        self.assertEqual(found, APPLICABILITY)
        for claim in APPLICABILITY:
            self.assertTrue(claim.startswith('solver.theorem.'), claim)

    def test_known_claims(self):
        self.assertEqual(ip.claim_kind('kernel.operation_endpoint.v1'), 'theorem')
        self.assertEqual(
            ip.claim_kind('solver.theorem.krawczyk_uniqueness.v1'),
            'applicability',
        )
        self.assertEqual(ip.claim_kind('oettli.membership.v1'), 'contract')

    def test_book_references_point_into_the_index(self):
        for claim in self.claims:
            for reference in ip.claim_book_references(claim):
                self.assertIn(reference, self.index_ids, (claim, reference))

    def test_index_claims_are_mapped_back(self):
        for entry in self.index['theorems']:
            claim = entry.get('claim')
            if not claim:
                continue
            self.assertIn(
                entry['id'],
                ip.claim_book_references(claim),
                (entry['id'], claim),
            )

    def test_metadata_shape(self):
        metadata = ip.claim_metadata('kernel.operation_endpoint.v1')
        self.assertEqual(
            set(metadata),
            {'claim', 'kind', 'book_reference', 'book_references'},
        )
        self.assertEqual(metadata['book_reference'], '1.2.1')
        self.assertEqual(metadata['book_references'], ('1.2.1',))

    def test_unknown_claim_is_rejected(self):
        with self.assertRaises(KeyError):
            ip.claim_kind('kernel.no_such_claim.v1')
        with self.assertRaises(KeyError):
            ip.claim_book_references('kernel.no_such_claim.v1')

    def test_full_metadata_covers_every_claim(self):
        table = ip.trusted_base_claim_metadata()
        self.assertEqual(set(table), set(self.claims))
        for claim, metadata in table.items():
            self.assertEqual(metadata['claim'], claim)

    def test_global_book_non_claim_is_declared(self):
        boundary = ip.trusted_base_boundary_facts()
        token = 'book_theorems_are_not_machine_checked'
        self.assertIn(token, boundary['excluded_claims'])
        note = boundary['excluded_claim_notes'][token]
        self.assertIn('BOOK_THEOREM_INDEX.md', note)
        self.assertIn('M', note)

    def test_book_non_claim_matches_index(self):
        index = load_index()
        machine_checked = [
            entry for entry in index['theorems'] if entry['status'] == 'M'
        ]
        self.assertTrue(machine_checked)
        self.assertLess(len(machine_checked), len(index['theorems']))


if __name__ == '__main__':
    unittest.main()
