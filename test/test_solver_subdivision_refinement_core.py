"""Tests for the WP-L4-1 slice 14 subdivision refinement helper.

The helper is the executable counterpart of
``FamilyHullMonotonicity.family_hull_refinement_monotonicity``: given a
coarse family, a fine family and an assignment map, it checks every
``fine_j ⊆ coarse_{a(j)}`` and verifies ``hull(fine) ⊆ hull(coarse)``. It
proves no solution-set soundness, PSS/PPS optimality, convergence or
compiled execution; those remain excluded.
"""

from fractions import Fraction
import unittest

import intvalpy as ip


class SubdivisionRefinementHullTest(unittest.TestCase):
    def call(self, coarse, fine, assignment):
        return ip.subdivision_refinement_hull_bound(coarse, fine, assignment)

    def test_split_halves_nest(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['0', '1']], [['1', '4']]],
            [0, 0],
        )
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(final, ((Fraction(0),), (Fraction(4),)))

    def test_strict_shrink(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['1', '3']]],
            [0],
        )
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(final, ((Fraction(1),), (Fraction(3),)))

    def test_two_dimensional_refinement(self):
        ok, final, errors = self.call(
            [[['0', '4'], ['0', '4']]],
            [[['0', '4'], ['0', '1']], [['0', '4'], ['1', '4']]],
            [0, 0],
        )
        self.assertTrue(ok)
        self.assertEqual(errors, ())

    def test_deterministic(self):
        args = ([[['0', '4']]], [[['1', '3']]], [0])
        self.assertEqual(self.call(*args), self.call(*args))

    def test_fine_outside_coarse_is_rejected(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['0', '5']]],
            [0],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)
        self.assertTrue(any('refinement inclusion fails' in e for e in errors))

    def test_assignment_out_of_range_is_rejected(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['1', '3']]],
            [1],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_assignment_length_mismatch_is_rejected(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['1', '3']], [['0', '1']]],
            [0],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_empty_family_is_rejected(self):
        ok, final, errors = self.call([], [[['1', '3']]], [0])
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_unordered_box_is_rejected(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['3', '1']]],
            [0],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_non_rational_inputs_are_rejected(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['1', 'oops']]],
            [0],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_dimension_mismatch_is_rejected(self):
        ok, final, errors = self.call(
            [[['0', '4']]],
            [[['1', '3'], ['0', '1']]],
            [0],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_assignment_type_is_exact(self):
        for assignment in ([True], ['0'], [0.0], [None], [[0]]):
            with self.subTest(assignment=assignment):
                ok, final, errors = self.call(
                    [[['0', '4']]], [[['1', '3']]], assignment
                )
                self.assertFalse(ok)
                self.assertIsNone(final)

    def test_bool_assignment_is_rejected(self):
        ok, final, errors = self.call(
            [[['0', '4'], ['0', '4']]],
            [[['1', '3'], ['0', '1']]],
            [True],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_subclass_inputs_are_rejected(self):
        class Boxes(list):
            pass

        ok, final, errors = ip.subdivision_refinement_hull_bound(
            Boxes([[[ '0', '4']]]),
            [[[ '1', '3']]],
            [0],
        )
        self.assertFalse(ok)
        self.assertIsNone(final)

    def test_subclass_assignment_is_rejected(self):
        class Assignment(list):
            pass

        ok, final, errors = ip.subdivision_refinement_hull_bound(
            [[['0', '4']]],
            [[['1', '3']]],
            Assignment([0]),
        )
        self.assertFalse(ok)
        self.assertIsNone(final)


if __name__ == '__main__':
    unittest.main()
