"""Tests for Oettli predicates, Rohn cells and Jansson guarantees."""

import copy
from dataclasses import replace
import unittest

import numpy as np

import intvalpy as ip


class OettliSolutionPredicates(unittest.TestCase):
    @staticmethod
    def scalar_system():
        return (
            ip.asinterval([[ip.Interval(2, 3)]]),
            ip.asinterval([ip.Interval(1, 2)]),
        )

    def test_residuals_follow_oettli_inequality(self):
        matrix, rhs = self.scalar_system()
        left_side, right_side = ip.oettli_residuals(matrix, rhs, [0.5])
        self.assertAlmostEqual(float(left_side[0]), 0.25, places=12)
        self.assertAlmostEqual(float(right_side[0]), 0.75, places=12)

    def test_united_membership_matches_exact_scalar_range(self):
        matrix, rhs = self.scalar_system()
        self.assertTrue(ip.is_united_solution(matrix, rhs, [1 / 3]))
        self.assertTrue(ip.is_united_solution(matrix, rhs, [1.0]))
        self.assertFalse(ip.is_united_solution(matrix, rhs, [0.2]))
        self.assertFalse(ip.is_united_solution(matrix, rhs, [1.2]))

    def test_tolerance_and_controlled_sets_on_exact_system(self):
        matrix = ip.asinterval([[ip.Interval(2, 2)]])
        rhs = ip.asinterval([ip.Interval(2, 2)])
        self.assertTrue(ip.is_tolerance_solution(matrix, rhs, [1.0]))
        self.assertTrue(ip.is_controlled_solution(matrix, rhs, [1.0]))
        self.assertFalse(ip.is_tolerance_solution(matrix, rhs, [2.0]))
        self.assertFalse(ip.is_controlled_solution(matrix, rhs, [2.0]))

    def test_point_dimension_is_checked(self):
        matrix, rhs = self.scalar_system()
        with self.assertRaisesRegex(ValueError, 'dimension'):
            ip.oettli_residuals(matrix, rhs, [1.0, 2.0])


class RohnOrthantEnumeration(unittest.TestCase):
    @staticmethod
    def diagonal_two_dimensional_system():
        matrix = ip.asinterval([
            [ip.Interval(2, 3), ip.Interval(0, 0)],
            [ip.Interval(0, 0), ip.Interval(2, 3)],
        ])
        rhs = ip.asinterval([ip.Interval(1, 2), ip.Interval(1, 2)])
        return matrix, rhs

    def test_scalar_enumeration_returns_exact_positive_orthant(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        result = ip.enumerate_solution_cells(matrix, rhs)

        self.assertIsInstance(result, ip.RohnEnumerationResult)
        self.assertEqual(result.total_orthants, 2)
        self.assertTrue(result.is_exhaustive)
        positive_cell = next(
            cell for cell in result.cells if cell.sign_pattern == (1,)
        )
        self.assertTrue(positive_cell.is_feasible)
        self.assertAlmostEqual(positive_cell.enclosure[0].a, 1 / 3, places=6)
        self.assertAlmostEqual(positive_cell.enclosure[0].b, 1.0, places=6)

    def test_two_dimensional_cells_cover_the_inner_square(self):
        matrix, rhs = self.diagonal_two_dimensional_system()
        result = ip.enumerate_solution_cells(matrix, rhs)
        positive_cell = next(
            cell for cell in result.cells if cell.sign_pattern == (1, 1)
        )

        self.assertEqual(result.dimension, 2)
        self.assertEqual(len(result.cells), 4)
        self.assertTrue(positive_cell.is_feasible)
        self.assertAlmostEqual(positive_cell.enclosure[0].a, 1 / 3, places=6)
        self.assertAlmostEqual(positive_cell.enclosure[1].b, 1.0, places=6)
        self.assertTrue(ip.is_united_solution(matrix, rhs, [0.5, 0.5]))
        self.assertFalse(ip.is_united_solution(matrix, rhs, [1.2, 0.5]))

    def test_ae_enumeration_is_rejected_explicitly(self):
        matrix, rhs = self.diagonal_two_dimensional_system()
        with self.assertRaisesRegex(ValueError, 'unavailable'):
            ip.enumerate_solution_cells(matrix, rhs, ip.AE_SOLUTION_SET)

    def test_dimension_mismatch_is_rejected(self):
        matrix, _ = self.diagonal_two_dimensional_system()
        mismatched_rhs = ip.asinterval([ip.Interval(1, 2)])
        with self.assertRaisesRegex(ValueError, 'dimension'):
            ip.enumerate_solution_cells(matrix, mismatched_rhs)


class JanssonStopGuarantees(unittest.TestCase):
    def test_interrupted_enumeration_is_sequential_but_not_final(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        interrupted_result = ip.enumerate_solution_cells(matrix, rhs, max_cells=1)
        guarantee = ip.jansson_guarantee(interrupted_result)

        self.assertIsInstance(guarantee, ip.JanssonGuarantee)
        self.assertTrue(guarantee.is_sequentially_guaranteed)
        self.assertFalse(guarantee.is_finally_guaranteed)
        self.assertEqual(guarantee.processed_cells, 1)
        self.assertEqual(guarantee.total_cells, 2)

    def test_complete_enumeration_is_finally_guaranteed(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        complete_result = ip.enumerate_solution_cells(matrix, rhs)
        guarantee = ip.jansson_guarantee(complete_result)

        self.assertTrue(guarantee.is_sequentially_guaranteed)
        self.assertTrue(guarantee.is_finally_guaranteed)
        self.assertEqual(guarantee.processed_cells, guarantee.total_cells)


class ProofCarryingOettliMembership(unittest.TestCase):
    def setUp(self):
        self.matrix = ip.asinterval([[ip.Interval(2, 3)]])
        self.rhs = ip.asinterval([ip.Interval(1, 2)])
        self.certificate = ip.oettli_membership_certificate(
            self.matrix, self.rhs, [0.5]
        )

    def test_certificate_is_a_generic_certificate(self):
        self.assertIsInstance(self.certificate, ip.Certificate)
        self.assertEqual(self.certificate.claim, ip.OETTLI_MEMBERSHIP_CLAIM)
        self.assertEqual(
            self.certificate.checker_version, ip.CERTIFICATE_CHECKER_VERSION
        )

    def test_exact_checker_accepts_united_membership(self):
        report = self.certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.certificate.is_member)
        self.assertTrue(self.certificate.is_certified)

    def test_membership_proof_is_exact_not_approximate(self):
        matrix = ip.asinterval([[ip.Interval(1, 1)]])
        rhs = ip.asinterval([ip.Interval(0, 1)])
        inside = ip.oettli_membership_certificate(matrix, rhs, [1.0])
        self.assertTrue(inside.is_member)
        self.assertTrue(inside.is_certified)
        slightly_outside = ip.oettli_membership_certificate(
            matrix, rhs, [1.0 + 5e-13]
        )
        self.assertFalse(slightly_outside.is_member)
        self.assertFalse(slightly_outside.is_certified)

    def test_nonzero_tolerance_is_rejected_by_the_builder(self):
        with self.assertRaisesRegex(ValueError, 'zero tolerance'):
            ip.oettli_membership_certificate(
                self.matrix, self.rhs, [0.5], tolerance=1e-12
            )

    def test_nonzero_tolerance_is_rejected_by_the_checker(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['tolerance'] = 1e-12
        tampered = replace(
            self.certificate,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = tampered.check()
        self.assertFalse(report.is_valid)
        self.assertIn('zero tolerance', ' '.join(report.errors))
        self.assertFalse(tampered.is_certified)

    def test_united_nonmembership_is_a_valid_negative_claim(self):
        certificate = ip.oettli_membership_certificate(
            self.matrix, self.rhs, [1.2]
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertFalse(report.claim_holds)
        self.assertFalse(certificate.is_member)
        self.assertFalse(certificate.is_certified)

    def test_tolerance_and_controlled_kinds_are_checked_exactly(self):
        exact = ip.asinterval([[ip.Interval(2, 2)]])
        rhs = ip.asinterval([ip.Interval(2, 2)])
        tolerance = ip.oettli_membership_certificate(
            exact, rhs, [1.0], ip.TOLERANCE_SOLUTION_SET
        )
        controlled = ip.oettli_membership_certificate(
            exact, rhs, [1.0], ip.CONTROLLED_SOLUTION_SET
        )
        self.assertTrue(tolerance.is_certified)
        self.assertTrue(controlled.is_certified)

        outside = ip.oettli_membership_certificate(
            exact, rhs, [2.0], ip.TOLERANCE_SOLUTION_SET
        )
        self.assertFalse(outside.is_member)
        self.assertFalse(outside.is_certified)

    def test_tampered_residual_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['left_side'][0] += 0.1
        certificate = replace(self.certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('left side', ' '.join(report.errors))

    def test_changed_point_with_stale_hash_is_rejected(self):
        proof = copy.deepcopy(self.certificate.proof)
        proof['inputs']['point'][0] = 0.7
        certificate = replace(self.certificate, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_incompatible_checker_version_is_rejected(self):
        certificate = replace(self.certificate, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_inputs_hash_is_enforced(self):
        report = ip.check_oettli_proof(
            self.certificate, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_unsupported_solution_set_kind_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unavailable'):
            ip.oettli_membership_certificate(
                self.matrix, self.rhs, [0.5], ip.AE_SOLUTION_SET
            )


class ProofCarryingRohnAndJansson(unittest.TestCase):
    def setUp(self):
        self.matrix = ip.asinterval([[ip.Interval(2, 3)]])
        self.rhs = ip.asinterval([ip.Interval(1, 2)])
        self.infeasible = ip.rohn_cell_certificate(self.matrix, self.rhs, (-1,))
        self.feasible = ip.rohn_cell_certificate(self.matrix, self.rhs, (1,))

    def test_rational_point_witness_is_certified(self):
        self.assertTrue(self.feasible.is_feasible)
        self.assertTrue(self.feasible.is_decided)
        report = self.feasible.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(self.feasible.is_certified)

    def test_elimination_trace_certifies_empty_cell(self):
        self.assertFalse(self.infeasible.is_feasible)
        self.assertTrue(self.infeasible.is_decided)
        self.assertEqual(self.infeasible.proof['witness']['kind'], 'infeasible')
        self.assertTrue(self.infeasible.is_certified)

    def test_tampered_point_witness_is_rejected(self):
        proof = copy.deepcopy(self.feasible.proof)
        proof['witness']['point'][0] = '10'
        certificate = replace(self.feasible, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('point witness', ' '.join(report.errors))
        self.assertFalse(certificate.is_certified)

    def test_tampered_elimination_trace_is_rejected(self):
        proof = copy.deepcopy(self.infeasible.proof)
        proof['witness']['trace'][0]['operations'] = []
        certificate = replace(self.infeasible, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('contradiction', ' '.join(report.errors))

    def test_changed_system_with_stale_hash_is_rejected(self):
        proof = copy.deepcopy(self.feasible.proof)
        proof['inputs']['radius_matrix'][0][0] = '0'
        certificate = replace(self.feasible, proof=proof)
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_incompatible_cell_checker_version_is_rejected(self):
        certificate = replace(self.feasible, checker_version='0.0.0')
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('checker version', ' '.join(report.errors))

    def test_expected_cell_hash_is_enforced(self):
        report = ip.check_rohn_cell_proof(
            self.feasible, expected_inputs_hash='0' * 64
        )
        self.assertFalse(report.is_valid)
        self.assertIn('expected inputs', ' '.join(report.errors))

    def test_complete_enumeration_has_finally_guaranteed_certificate(self):
        enumeration = ip.proof_carrying_enumeration(self.matrix, self.rhs)
        guarantee = enumeration.guarantee
        self.assertIsInstance(guarantee, ip.Certificate)
        self.assertEqual(guarantee.claim, ip.JANSSON_GUARANTEE_CLAIM)
        self.assertTrue(guarantee.is_sequentially_guaranteed)
        self.assertTrue(guarantee.is_finally_guaranteed)
        report = guarantee.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertTrue(guarantee.is_certified)

    def test_interrupted_enumeration_is_sequentially_guaranteed_only(self):
        enumeration = ip.proof_carrying_enumeration(
            self.matrix, self.rhs, max_cells=1
        )
        guarantee = enumeration.guarantee
        self.assertTrue(guarantee.is_sequentially_guaranteed)
        self.assertFalse(guarantee.is_finally_guaranteed)
        self.assertTrue(guarantee.is_certified)

    def test_tampered_cell_in_guarantee_is_rejected(self):
        enumeration = ip.proof_carrying_enumeration(self.matrix, self.rhs)
        proof = copy.deepcopy(enumeration.guarantee.proof)
        cell = proof['inputs']['cell_certificates'][1]
        cell['proof']['witness']['point'][0] = '10'
        certificate = replace(
            enumeration.guarantee,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn('cell 1 has no valid witness', ' '.join(report.errors))
        self.assertFalse(certificate.is_certified)

    def test_swapped_patterns_without_matching_cells_are_rejected(self):
        enumeration = ip.proof_carrying_enumeration(self.matrix, self.rhs)
        proof = copy.deepcopy(enumeration.guarantee.proof)
        proof['inputs']['sign_patterns'] = [[1], [-1]]
        certificate = replace(
            enumeration.guarantee,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertFalse(report.is_valid)
        self.assertIn(
            'cell sign pattern does not match the checked cell',
            ' '.join(report.errors),
        )

    def test_noncanonical_order_with_matching_cells_is_accepted(self):
        enumeration = ip.proof_carrying_enumeration(self.matrix, self.rhs)
        proof = copy.deepcopy(enumeration.guarantee.proof)
        proof['inputs']['sign_patterns'].reverse()
        proof['inputs']['cell_certificates'].reverse()
        certificate = replace(
            enumeration.guarantee,
            proof=proof,
            inputs_hash=ip.canonical_digest(proof['inputs']),
        )
        report = certificate.check()
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)

    def test_ae_enumeration_is_rejected_for_cell_certificates(self):
        with self.assertRaisesRegex(ValueError, 'unavailable'):
            ip.rohn_cell_certificate(
                self.matrix, self.rhs, (1,), ip.AE_SOLUTION_SET
            )


if __name__ == '__main__':
    unittest.main()
