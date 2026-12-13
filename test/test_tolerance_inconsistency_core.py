"""Tests for the P2.2 theorem 6.4.1 Lean core (book §6.4)."""

import copy
from dataclasses import replace
from fractions import Fraction
import random
import unittest

import intvalpy as ip


def tolerance_inconsistency_payload():
    return {
        'matrix': [
            [[1, 2]],
            [[1, 1]],
        ],
        'rhs': [
            [2, 3],
            [-1, 1],
        ],
        'witness_row': 0,
        'chi_rhs': '2/3',
        'maximum_chi_matrix': '1/2',
        'rhs_avoids_zero': True,
        'narrowness_bound_holds': True,
        'solution_set_empty': True,
    }


def tolerance_inconsistency_certificate(payload=None):
    specification = ip.tolerance_inconsistency_spec_facts()
    inputs = copy.deepcopy(
        payload if payload is not None else tolerance_inconsistency_payload()
    )
    inputs.update(
        {
            'theorem_name': specification['theorem_name'],
            'external_hypotheses': list(specification['external_hypotheses']),
            'checked_facts': list(specification['checked_facts']),
            'excluded_claims': list(specification['excluded_claims']),
            'conclusion': specification['conclusion'],
        }
    )
    return ip.Certificate(
        claim=ip.TOLERANCE_INCONSISTENCY_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


class ToleranceInconsistencyExports(unittest.TestCase):
    def test_public_symbols_are_exported(self):
        for exported in (
            ip.TOLERANCE_INCONSISTENCY_CLAIM,
            ip.tolerance_inconsistency_spec_facts,
            ip.tolerance_inconsistency_facts,
            ip.check_tolerance_inconsistency_proof,
        ):
            self.assertIsNotNone(exported)

    def test_claim_stays_inside_the_rational_boundary(self):
        claim = ip.TOLERANCE_INCONSISTENCY_CLAIM
        self.assertNotIn('verified', claim)
        specification = ip.tolerance_inconsistency_spec_facts()
        self.assertEqual(specification['external_hypotheses'], ())
        for excluded in (
            'converse_nonemptiness_direction',
            'incomparability_measure_D',
            'recognizing_functional_maximum',
            'correction_procedures',
            'multidimensional_emptiness_recomputation',
            'floating_point_evaluation',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_book_reference_is_the_coarse_resolvability_theorem(self):
        self.assertEqual(
            ip.claim_book_references(ip.TOLERANCE_INCONSISTENCY_CLAIM),
            ('6.4.1',),
        )


class ToleranceInconsistencyFacts(unittest.TestCase):
    def test_recomputes_narrowness_and_flags(self):
        facts = ip.tolerance_inconsistency_facts(
            tolerance_inconsistency_payload()
        )
        self.assertEqual(facts['errors'], ())
        self.assertEqual(facts['chi_rhs'], Fraction(2, 3))
        self.assertEqual(facts['maximum_chi_matrix'], Fraction(1, 2))
        self.assertTrue(facts['rhs_avoids_zero'])
        self.assertTrue(facts['narrowness_bound_holds'])
        self.assertTrue(facts['solution_set_empty'])

    def test_book_example_of_empty_tolerance_set(self):
        facts = ip.tolerance_inconsistency_facts(
            {
                'matrix': [[[1, 2]]],
                'rhs': [[2, 3]],
                'witness_row': 0,
            }
        )
        self.assertEqual(facts['errors'], ())
        self.assertTrue(facts['narrowness_bound_holds'])
        self.assertTrue(facts['solution_set_empty'])

    def test_nonempty_tolerance_set_is_recomputed(self):
        facts = ip.tolerance_inconsistency_facts(
            {
                'matrix': [[[1, 1]]],
                'rhs': [[0, 2]],
                'witness_row': 0,
            }
        )
        self.assertEqual(facts['errors'], ())
        self.assertFalse(facts['solution_set_empty'])

    def test_criterion_implies_emptiness_on_random_witnesses(self):
        generator = random.Random(2222)
        for _ in range(60):
            rows = generator.randint(1, 2)
            matrix = [
                [[generator.randint(-2, 2), generator.randint(-2, 2)]]
                for _ in range(rows)
            ]
            matrix = [
                [[entry_lower, entry_upper]]
                for entry_lower, entry_upper in (
                    (min(row[0]), max(row[0])) for row in matrix
                )
            ]
            rhs = [
                [generator.randint(-3, 3), generator.randint(-3, 3)]
                for _ in range(rows)
            ]
            rhs = [
                [entry_lower, entry_upper]
                for entry_lower, entry_upper in (
                    (min(row), max(row)) for row in rhs
                )
            ]
            facts = ip.tolerance_inconsistency_facts(
                {
                    'matrix': matrix,
                    'rhs': rhs,
                    'witness_row': generator.randrange(rows),
                }
            )
            self.assertEqual(facts['errors'], ())
            if facts['rhs_avoids_zero'] and facts['narrowness_bound_holds']:
                self.assertTrue(facts['solution_set_empty'])

    def test_multi_column_matrix_is_rejected_for_emptiness(self):
        facts = ip.tolerance_inconsistency_facts(
            {
                'matrix': [[[1, 2], [1, 1]]],
                'rhs': [[2, 3]],
                'witness_row': 0,
            }
        )
        self.assertIn('single matrix column', ' '.join(facts['errors']))

    def test_out_of_range_row_is_rejected(self):
        payload = tolerance_inconsistency_payload()
        payload['witness_row'] = 5
        facts = ip.tolerance_inconsistency_facts(payload)
        self.assertIn('witness_row', ' '.join(facts['errors']))


class ToleranceInconsistencyContracts(unittest.TestCase):
    def setUp(self):
        self.certificate = tolerance_inconsistency_certificate()

    def test_valid_chain_is_accepted(self):
        report = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_direct_checker_matches_trusted_base(self):
        direct = ip.check_tolerance_inconsistency_proof(self.certificate)
        trusted = ip.check_certificate_by_trusted_base(self.certificate)
        self.assertEqual(direct.is_valid, trusted.is_valid)
        self.assertEqual(direct.claim_holds, trusted.claim_holds)

    def test_wrong_declared_narrowness_is_rejected(self):
        payload = tolerance_inconsistency_payload()
        payload['chi_rhs'] = '1/3'
        report = ip.check_certificate_by_trusted_base(
            tolerance_inconsistency_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('chi_rhs', ' '.join(report.errors))

    def test_false_declared_flag_is_rejected(self):
        payload = tolerance_inconsistency_payload()
        payload['narrowness_bound_holds'] = False
        report = ip.check_certificate_by_trusted_base(
            tolerance_inconsistency_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_rhs_containing_zero_fails_the_criterion(self):
        payload = tolerance_inconsistency_payload()
        payload['rhs'] = [[-1, 3], [-1, 1]]
        report = ip.check_certificate_by_trusted_base(
            tolerance_inconsistency_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_nonempty_set_cannot_be_declared_empty(self):
        payload = tolerance_inconsistency_payload()
        payload['matrix'] = [[[1, 1]]]
        payload['rhs'] = [[0, 2]]
        payload['chi_rhs'] = '1'
        payload['maximum_chi_matrix'] = '1'
        report = ip.check_certificate_by_trusted_base(
            tolerance_inconsistency_certificate(payload)
        )
        self.assertFalse(report.is_valid)
        self.assertIn('solution_set_empty', ' '.join(report.errors))

    def test_malformed_rhs_is_rejected(self):
        payload = tolerance_inconsistency_payload()
        payload['rhs'] = [[2, 3]]
        report = ip.check_certificate_by_trusted_base(
            tolerance_inconsistency_certificate(payload)
        )
        self.assertFalse(report.is_valid)

    def test_stale_hash_is_rejected(self):
        certificate = replace(self.certificate, inputs_hash='stale')
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_unknown_claim_is_rejected(self):
        certificate = replace(
            self.certificate,
            claim='kernel.tolerance_inconsistency_other.v1',
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)
        self.assertIn('no trusted-base checker', ' '.join(report.errors))


if __name__ == '__main__':
    unittest.main()
