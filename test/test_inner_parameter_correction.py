"""Certificates for §11.5 compression and expansion of interval parameters."""

import unittest
from dataclasses import replace

import numpy as np

import intvalpy as ip


def scalar_system():
    """The scalar equation from §11.5 used to motivate parameter correction."""
    matrix = ip.asinterval([[ip.Interval(-1, 1)]])
    rhs = ip.asinterval([ip.Interval(-1, 2)])
    return matrix, rhs


class PublicApiTests(unittest.TestCase):
    def test_certificate_class_is_exported(self):
        self.assertIsNotNone(ip.ParameterCorrectionCertificate)

    def test_certificate_function_is_exported(self):
        self.assertIsNotNone(ip.parameter_correction_certificate)

    def test_negative_tolerance_is_rejected(self):
        matrix, rhs = scalar_system()
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            ip.parameter_correction_certificate(
                matrix, rhs, matrix, rhs, tolerance=-1.0
            )

    def test_nonboolean_proof_flag_is_rejected(self):
        matrix, rhs = scalar_system()
        with self.assertRaisesRegex(ValueError, 'must be a boolean'):
            ip.parameter_correction_certificate(
                matrix, rhs, matrix, rhs, original_inner_is_proven=1
            )

    def test_wrong_matrix_shape_is_rejected(self):
        matrix, rhs = scalar_system()
        corrected = ip.asinterval([
            [ip.Interval(-1, 1), ip.Interval(0, 0)],
            [ip.Interval(0, 0), ip.Interval(-1, 1)],
        ])
        with self.assertRaisesRegex(ValueError, 'original shape'):
            ip.parameter_correction_certificate(matrix, rhs, corrected, rhs)

    def test_wrong_rhs_dimension_is_rejected(self):
        matrix, rhs = scalar_system()
        corrected_rhs = ip.asinterval([
            ip.Interval(-1, 1),
            ip.Interval(-1, 1),
        ])
        with self.assertRaisesRegex(ValueError, 'different dimension'):
            ip.parameter_correction_certificate(
                matrix, rhs, matrix, corrected_rhs
            )

    def test_certificate_rejects_negative_tolerance(self):
        matrix, rhs = scalar_system()
        certificate = ip.parameter_correction_certificate(matrix, rhs, matrix, rhs)
        with self.assertRaisesRegex(ValueError, 'tolerance must be finite'):
            replace(certificate, tolerance=-1.0)

    def test_certificate_rejects_negative_violation(self):
        matrix, rhs = scalar_system()
        certificate = ip.parameter_correction_certificate(matrix, rhs, matrix, rhs)
        with self.assertRaisesRegex(ValueError, 'violations must be finite'):
            replace(certificate, matrix_lower_violation=-1.0)


class CharacteristicCorrectionTests(unittest.TestCase):
    def test_controlled_compression_certifies_scalar_example(self):
        matrix, rhs = scalar_system()
        compressed_rhs = ip.asinterval([ip.Interval(-1, 1)])
        distribution = ip.ae_distribution_from_kind(
            ip.CONTROLLED_SOLUTION_SET, 1, 1
        )
        certificate = ip.parameter_correction_certificate(
            matrix,
            rhs,
            matrix,
            compressed_rhs,
            distribution,
            original_inner_is_proven=True,
        )
        self.assertTrue(certificate.universal_parameters_shrunk)
        self.assertTrue(certificate.characteristic_rhs_expanded)
        self.assertTrue(certificate.is_correction_certified)

    def test_united_compression_of_existential_rhs_is_not_certified(self):
        matrix, rhs = scalar_system()
        compressed_rhs = ip.asinterval([ip.Interval(-1, 1)])
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, matrix, compressed_rhs, original_inner_is_proven=True
        )
        self.assertFalse(certificate.existential_parameters_expanded)
        self.assertFalse(certificate.characteristic_rhs_expanded)
        self.assertFalse(certificate.is_correction_certified)

    def test_united_expansion_of_existential_rhs_is_certified(self):
        matrix = ip.asinterval([[ip.Interval(-1, 1)]])
        rhs = ip.asinterval([ip.Interval(-1, 1)])
        expanded_rhs = ip.asinterval([ip.Interval(-1, 2)])
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, matrix, expanded_rhs, original_inner_is_proven=True
        )
        self.assertTrue(certificate.existential_parameters_expanded)
        self.assertTrue(certificate.characteristic_rhs_expanded)
        self.assertTrue(certificate.is_correction_certified)

    def test_united_expansion_of_existential_matrix_is_certified(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        expanded = ip.asinterval([[ip.Interval(1, 4)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, expanded, rhs, original_inner_is_proven=True
        )
        self.assertTrue(certificate.characteristic_matrix_shrunk)
        self.assertEqual(certificate.matrix_lower_violation, 0.0)
        self.assertEqual(certificate.matrix_upper_violation, 0.0)

    def test_united_shrinking_existential_matrix_is_not_certified(self):
        matrix = ip.asinterval([[ip.Interval(1, 4)]])
        shrunk = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, shrunk, rhs, original_inner_is_proven=True
        )
        self.assertFalse(certificate.characteristic_matrix_shrunk)
        self.assertGreater(certificate.matrix_lower_violation, 0.0)
        self.assertFalse(certificate.is_correction_certified)

    def test_universal_matrix_compression_with_tolerance_is_certified(self):
        matrix = ip.asinterval([[ip.Interval(1, 4)]])
        compressed = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 1, 1
        )
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, compressed, rhs, distribution, True
        )
        self.assertTrue(certificate.universal_parameters_shrunk)
        self.assertTrue(certificate.characteristic_matrix_shrunk)

    def test_universal_matrix_expansion_is_not_certified(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        expanded = ip.asinterval([[ip.Interval(1, 4)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        distribution = ip.ae_distribution_from_kind(
            ip.TOLERANCE_SOLUTION_SET, 1, 1
        )
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, expanded, rhs, distribution, True
        )
        self.assertFalse(certificate.universal_parameters_shrunk)
        self.assertFalse(certificate.characteristic_matrix_shrunk)

    def test_mixed_distribution_allows_both_parameter_directions(self):
        matrix = ip.asinterval([
            [ip.Interval(1, 4), ip.Interval(-2, 2)],
            [ip.Interval(-3, 3), ip.Interval(1, 4)],
        ])
        corrected = ip.asinterval([
            [ip.Interval(2, 3), ip.Interval(-4, 4)],
            [ip.Interval(-3, 3), ip.Interval(0, 5)],
        ])
        rhs = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        distribution = ip.ae_distribution_from_index_sets([0], [], 2, 2)
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, corrected, rhs, distribution, True
        )
        self.assertTrue(certificate.parameters_correction_certified)
        self.assertTrue(certificate.characteristic_matrix_shrunk)
        self.assertTrue(certificate.is_correction_certified)

    def test_mixed_distribution_rejects_wrong_direction(self):
        matrix = ip.asinterval([
            [ip.Interval(2, 3), ip.Interval(-2, 2)],
            [ip.Interval(-3, 3), ip.Interval(1, 4)],
        ])
        corrected = ip.asinterval([
            [ip.Interval(1, 4), ip.Interval(-2, 2)],
            [ip.Interval(-3, 3), ip.Interval(1, 4)],
        ])
        rhs = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-1, 1)])
        distribution = ip.ae_distribution_from_index_sets([0], [], 2, 2)
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, corrected, rhs, distribution, True
        )
        self.assertFalse(certificate.parameters_correction_certified)
        self.assertFalse(certificate.characteristic_matrix_shrunk)

    def test_original_proof_flag_is_required(self):
        matrix = ip.asinterval([[ip.Interval(-1, 1)]])
        rhs = ip.asinterval([ip.Interval(-1, 1)])
        expanded = ip.asinterval([ip.Interval(-1, 2)])
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, matrix, expanded
        )
        self.assertTrue(certificate.characteristic_correction_certified)
        self.assertFalse(certificate.original_inner_is_proven)
        self.assertFalse(certificate.is_correction_certified)

    def test_distribution_is_reported(self):
        matrix, rhs = scalar_system()
        distribution = ip.ae_distribution_from_kind(
            ip.CONTROLLED_SOLUTION_SET, 1, 1
        )
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, matrix, rhs, distribution
        )
        self.assertEqual(certificate.distribution, distribution)

    def test_default_distribution_is_united(self):
        matrix, rhs = scalar_system()
        certificate = ip.parameter_correction_certificate(matrix, rhs, matrix, rhs)
        self.assertEqual(
            certificate.distribution.canonical_kind, ip.UNITED_SOLUTION_SET
        )

    def test_violations_are_zero_for_identical_system(self):
        matrix, rhs = scalar_system()
        certificate = ip.parameter_correction_certificate(matrix, rhs, matrix, rhs)
        self.assertEqual(certificate.matrix_lower_violation, 0.0)
        self.assertEqual(certificate.matrix_upper_violation, 0.0)
        self.assertEqual(certificate.rhs_lower_violation, 0.0)
        self.assertEqual(certificate.rhs_upper_violation, 0.0)
        self.assertTrue(certificate.characteristic_correction_certified)

    def test_improper_characteristic_rhs_inclusion_is_detected(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        compressed = ip.asinterval([ip.Interval(1.2, 1.8)])
        distribution = ip.ae_distribution_from_kind(
            ip.CONTROLLED_SOLUTION_SET, 1, 1
        )
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, matrix, compressed, distribution, True
        )
        self.assertTrue(certificate.characteristic_rhs_expanded)
        self.assertEqual(certificate.rhs_lower_violation, 0.0)
        self.assertEqual(certificate.rhs_upper_violation, 0.0)

    def test_signed_matrix_inclusion_uses_endpoint_order(self):
        matrix = ip.asinterval([[ip.Interval(-3, -2)]])
        expanded = ip.asinterval([[ip.Interval(-4, -1)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, expanded, rhs, original_inner_is_proven=True
        )
        self.assertTrue(certificate.characteristic_matrix_shrunk)

    def test_large_tolerance_accepts_small_violation(self):
        matrix = ip.asinterval([[ip.Interval(2, 3)]])
        shrunk = ip.asinterval([[ip.Interval(2.1, 2.9)]])
        rhs = ip.asinterval([ip.Interval(1, 2)])
        strict = ip.parameter_correction_certificate(
            matrix, rhs, shrunk, rhs, original_inner_is_proven=True
        )
        relaxed = ip.parameter_correction_certificate(
            matrix, rhs, shrunk, rhs, original_inner_is_proven=True, tolerance=0.2
        )
        self.assertFalse(strict.characteristic_matrix_shrunk)
        self.assertTrue(relaxed.characteristic_matrix_shrunk)

    def test_certificate_properties_are_consistent(self):
        matrix, rhs = scalar_system()
        compressed = ip.asinterval([ip.Interval(-1, 1)])
        distribution = ip.ae_distribution_from_kind(
            ip.CONTROLLED_SOLUTION_SET, 1, 1
        )
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, matrix, compressed, distribution, True
        )
        self.assertTrue(certificate.parameters_correction_certified)
        self.assertTrue(certificate.characteristic_correction_certified)
        self.assertTrue(certificate.is_correction_certified)

    def test_numpy_boolean_proof_flag_is_accepted(self):
        matrix, rhs = scalar_system()
        certificate = ip.parameter_correction_certificate(
            matrix, rhs, matrix, rhs, original_inner_is_proven=np.bool_(True)
        )
        self.assertTrue(certificate.original_inner_is_proven)


if __name__ == '__main__':
    unittest.main()
