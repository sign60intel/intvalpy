"""Tests for the WP-L4-1 slice 9 Oettli batch residual helper.

The helper is the executable counterpart of
``OettliCore.oettli_united_residual_batch`` restricted to the directly
checkable conclusion: it recomputes the united residual inequality for every
candidate point. It constructs no perturbed system, proves no Oettli
converse, verifies no LP solver and allows no nonzero tolerance; those remain
excluded.
"""

import unittest

import intvalpy as ip


def batch_inputs():
    """Return a center system with two candidate points inside the bound."""
    return {
        'center_matrix': [['1', '0'], ['0', '1']],
        'radius_matrix': [['1/2', '0'], ['0', '1/2']],
        'rhs_center': ['1', '1'],
        'rhs_radius': ['1/2', '1/2'],
        'points': [['1/2', '1/2'], ['1', '1']],
        'tolerance': '0',
    }


class OettliBatchResidualTest(unittest.TestCase):
    def call(self, **overrides):
        payload = batch_inputs()
        payload.update(overrides)
        return ip.oettli_batch_residual_bound(
            payload['center_matrix'],
            payload['radius_matrix'],
            payload['rhs_center'],
            payload['rhs_radius'],
            payload['points'],
            payload['tolerance'],
        )

    def test_two_points_hold(self):
        ok, per_point, errors = self.call()
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(per_point, (True, True))

    def test_single_point_holds(self):
        ok, per_point, errors = self.call(points=[['1', '1']])
        self.assertTrue(ok)
        self.assertEqual(errors, ())
        self.assertEqual(per_point, (True,))

    def test_deterministic(self):
        self.assertEqual(self.call(), self.call())

    def test_failing_point_is_reported_per_point(self):
        ok, per_point, errors = self.call(
            points=[['1/2', '1/2'], ['0', '0']])
        self.assertFalse(ok)
        self.assertIsNone(per_point)
        self.assertTrue(any('point 1 row' in e for e in errors))

    def test_empty_batch_is_rejected(self):
        ok, per_point, errors = self.call(points=[])
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_nonzero_tolerance_is_rejected(self):
        for tolerance in ('1/2', 1, 0.5):
            with self.subTest(tolerance=tolerance):
                ok, per_point, errors = self.call(tolerance=tolerance)
                self.assertFalse(ok)
                self.assertIsNone(per_point)

    def test_non_rational_tolerance_is_rejected(self):
        ok, per_point, errors = self.call(tolerance='oops')
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_negative_radius_is_rejected(self):
        ok, per_point, errors = self.call(
            radius_matrix=[['-1/2', '0'], ['0', '1/2']])
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_dimension_mismatch_is_rejected(self):
        ok, per_point, errors = self.call(rhs_center=['1'])
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_non_square_matrix_is_rejected(self):
        ok, per_point, errors = self.call(
            center_matrix=[['1', '0', '0'], ['0', '1', '0']])
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_non_list_point_is_rejected(self):
        ok, per_point, errors = self.call(points=[('1', '1')])
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_non_rational_point_is_rejected(self):
        ok, per_point, errors = self.call(points=[['1', 'oops']])
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_non_rational_inputs_are_rejected(self):
        ok, per_point, errors = self.call(rhs_center=['1', 'oops'])
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_subclass_inputs_are_rejected(self):
        class Matrix(list):
            pass

        ok, per_point, errors = ip.oettli_batch_residual_bound(
            Matrix([['1', '0'], ['0', '1']]),
            [['1/2', '0'], ['0', '1/2']],
            ['1', '1'],
            ['1/2', '1/2'],
            [['1/2', '1/2']],
            '0',
        )
        self.assertFalse(ok)
        self.assertIsNone(per_point)

    def test_str_subclass_tolerance_parses_as_value(self):
        class Tolerance(str):
            pass

        ok, per_point, errors = self.call(tolerance=Tolerance('0'))
        # str subclass parses as exact rational; tolerance value is what matters
        self.assertTrue(ok)
        self.assertEqual(per_point, (True, True))


if __name__ == '__main__':
    unittest.main()
