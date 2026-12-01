"""Tests for the WP-L4-1 slice 1 k-step Collatz contraction helper.

The helper is the executable counterpart of
``SolverContractCore.preconditioning_weighted_iterate``: it recomputes
``C^k * x`` with exact rationals and checks ``|image| <= r^k * v``. It proves
no spectral-radius, Collatz-Wielandt, preconditioner applicability or
solution-set claim; those remain external hypotheses.
"""

from fractions import Fraction
import unittest

import intvalpy as ip


def kstep_inputs():
    """Return a 2x2 half-contraction with a strictly bounded vector."""
    return {
        'matrix': [['1/2', '0'], ['0', '1/2']],
        'positive_vector': ['1', '1'],
        'radius': '1/2',
        'bounded_vector': ['1/2', '-1/2'],
    }


class CollatzKStepContractionTest(unittest.TestCase):
    def call(self, steps, **overrides):
        payload = kstep_inputs()
        payload.update(overrides)
        return ip.collatz_kstep_contraction_bound(
            payload['matrix'],
            payload['positive_vector'],
            payload['radius'],
            payload['bounded_vector'],
            steps,
        )

    def test_zero_steps_is_identity(self):
        ok, image, errors = self.call(0)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(image, (Fraction(1, 2), Fraction(-1, 2)))

    def test_one_step_halves(self):
        ok, image, errors = self.call(1)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(image, (Fraction(1, 4), Fraction(-1, 4)))

    def test_three_steps_scale(self):
        ok, image, errors = self.call(3)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(image, (Fraction(1, 16), Fraction(-1, 16)))

    def test_deterministic(self):
        first = self.call(2)
        second = self.call(2)
        self.assertEqual(first, second)

    def test_collatz_bound_violation_rejected(self):
        ok, image, errors = self.call(1, radius='1/4')
        self.assertFalse(ok)
        self.assertIsNone(image)
        self.assertTrue(any('Collatz bound fails' in e for e in errors))

    def test_image_violation_rejected(self):
        ok, image, errors = self.call(
            0, bounded_vector=['2', '0'])
        self.assertFalse(ok)
        self.assertIsNone(image)
        self.assertTrue(any('k-step contraction fails' in e for e in errors))

    def test_nonpositive_radius_rejected(self):
        for radius in ('0', '-1/2'):
            with self.subTest(radius=radius):
                ok, image, errors = self.call(1, radius=radius)
                self.assertFalse(ok)
                self.assertIsNone(image)

    def test_nonpositive_vector_rejected(self):
        ok, image, errors = self.call(
            1, positive_vector=['0', '1'])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_negative_matrix_rejected(self):
        ok, image, errors = self.call(
            1, matrix=[['-1/2', '0'], ['0', '1/2']])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_dimension_mismatch_rejected(self):
        ok, image, errors = self.call(
            1, bounded_vector=['1/2'])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_non_square_matrix_rejected(self):
        ok, image, errors = self.call(
            1, matrix=[['1/2', '0', '0'], ['0', '1/2', '0']])
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_non_rational_inputs_rejected(self):
        ok, image, errors = self.call(1, radius='nan-x')
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_steps_type_is_exact(self):
        for steps in (True, '1', 1.0, None, -1):
            with self.subTest(steps=steps):
                ok, image, errors = self.call(steps)
                self.assertFalse(ok)
                self.assertIsNone(image)

    def test_subclass_inputs_rejected(self):
        class Matrix(list):
            pass

        class Vector(list):
            pass

        ok, image, errors = ip.collatz_kstep_contraction_bound(
            Matrix([['1/2', '0'], ['0', '1/2']]),
            Vector(['1', '1']),
            '1/2',
            Vector(['1/2', '-1/2']),
            1,
        )
        self.assertFalse(ok)
        self.assertIsNone(image)

    def test_subclass_steps_rejected(self):
        class Steps(int):
            pass

        ok, image, errors = self.call(Steps(1))
        self.assertFalse(ok)
        self.assertIsNone(image)


if __name__ == '__main__':
    unittest.main()
