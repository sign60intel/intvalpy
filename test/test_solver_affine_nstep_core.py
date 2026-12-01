"""Tests for the WP-L4-1 slice 6 affine n-step nesting helper.

The helper is the executable counterpart of
``SolverContractCore.affine_iteration_nsteps``: it recomputes the rational
iterates of ``A(X) = t + M*X`` with nonnegative ``M`` and checks every
consecutive nesting. The linear ``applyBox`` cores do not cover this case.
It proves no fixed-point existence, convergence rate, true Jacobian
enclosure or compiled execution; those remain excluded.
"""

from fractions import Fraction
import unittest

import intvalpy as ip


def affine_inputs():
    """Return a contracting affine map whose image nests in the box."""
    return {
        'matrix': [['1/2', '0'], ['0', '1/2']],
        'translation': ['1/4', '-1/4'],
        'box_lower': ['0', '-1'],
        'box_upper': ['1', '0'],
    }


class AffineNstepNestingTest(unittest.TestCase):
    def call(self, steps, **overrides):
        payload = affine_inputs()
        payload.update(overrides)
        return ip.affine_nstep_nesting_bound(
            payload['matrix'],
            payload['translation'],
            payload['box_lower'],
            payload['box_upper'],
            steps,
        )

    def test_zero_steps_returns_input_box(self):
        ok, final, errors = self.call(0)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(
            final, ((Fraction(0), Fraction(-1)), (Fraction(1), Fraction(0)))
        )

    def test_one_step_nests(self):
        ok, final, errors = self.call(1)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        lower, upper = final
        self.assertEqual(lower, (Fraction(1, 4), Fraction(-3, 4)))
        self.assertEqual(upper, (Fraction(3, 4), Fraction(-1, 4)))

    def test_three_steps_nest_and_shrink(self):
        ok, final, errors = self.call(3)
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        lower, upper = final
        for index in range(2):
            self.assertLessEqual(lower[index], upper[index])

    def test_constant_map_nests(self):
        ok, final, errors = self.call(
            2,
            matrix=[['0', '0'], ['0', '0']],
            translation=['1/2', '-1/2'],
        )
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        lower, upper = final
        self.assertEqual(lower, (Fraction(1, 2), Fraction(-1, 2)))
        self.assertEqual(upper, (Fraction(1, 2), Fraction(-1, 2)))

    def test_deterministic(self):
        self.assertEqual(self.call(2), self.call(2))

    def test_image_outside_box_is_rejected(self):
        ok, final, errors = self.call(1, translation=['2', '0'])
        self.assertFalse(ok)
        self.assertIsNone(final)
        self.assertTrue(any('affine n-step nesting fails' in e for e in errors))

    def test_unordered_box_is_rejected(self):
        ok, final, errors = self.call(1, box_lower=['2', '-1'])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_negative_matrix_is_rejected(self):
        ok, final, errors = self.call(
            1, matrix=[['-1/2', '0'], ['0', '1/2']])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_translation_dimension_mismatch_is_rejected(self):
        ok, final, errors = self.call(1, translation=['1/4'])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_dimension_mismatch_is_rejected(self):
        ok, final, errors = self.call(1, box_lower=['0'])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_non_square_matrix_is_rejected(self):
        ok, final, errors = self.call(
            1, matrix=[['1/2', '0', '0'], ['0', '1/2', '0']])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_non_rational_inputs_are_rejected(self):
        ok, final, errors = self.call(1, translation=['1/4', 'oops'])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_steps_type_is_exact(self):
        for steps in (True, '1', 1.0, None, -1):
            with self.subTest(steps=steps):
                ok, final, errors = self.call(steps)
                self.assertFalse(ok)
                self.assertIsNone(final)

    def test_subclass_inputs_are_rejected(self):
        class Matrix(list):
            pass

        class Vector(list):
            pass

        ok, final, errors = ip.affine_nstep_nesting_bound(
            Matrix([['1/2', '0'], ['0', '1/2']]),
            Vector(['1/4', '-1/4']),
            Vector(['0', '-1']),
            Vector(['1', '0']),
            1,
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_subclass_steps_are_rejected(self):
        class Steps(int):
            pass

        ok, final, errors = self.call(Steps(1))
        self.assertFalse(ok)
        self.assertIsNone(final)


if __name__ == '__main__':
    unittest.main()
