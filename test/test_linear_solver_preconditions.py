"""Tests for applicability checks in interval linear solvers."""

import unittest

import numpy as np

import intvalpy as ip
from intvalpy.linear.PPS import reactivation_threshold


class HMatrixPrecondition(unittest.TestCase):
    RADIUS = np.array([
        [0.0, 3.58180218, 1.95040740],
        [3.02233133, 0.0, 1.51256943],
        [0.16779173, 0.33654951, 0.0],
    ])

    def setUp(self):
        self.non_h_matrix = ip.Interval(
            np.eye(3) - self.RADIUS, np.eye(3) + self.RADIUS, sortQ=False
        )
        self.b = ip.Interval(np.ones(3), 2 * np.ones(3))

    def test_gauss_seidel_rejects_non_h_matrix(self):
        with self.assertRaisesRegex(AssertionError, "not an H-matrix"):
            ip.linear.Gauss_Seidel(self.non_h_matrix, self.b)

    def test_hbr_rejects_non_h_matrix(self):
        with self.assertRaisesRegex(AssertionError, "not an H-matrix"):
            ip.linear.HBR(self.non_h_matrix, self.b)

    def test_h_matrix_is_still_accepted(self):
        matrix = ip.Interval([[2.0, -1.0], [-1.0, 2.0]], [[2.0, -1.0], [-1.0, 2.0]])
        result = ip.linear.HBR(matrix, ip.Interval([1.0, 1.0], [2.0, 2.0]))
        self.assertEqual(result.shape, (2,))


class PPSReactivation(unittest.TestCase):
    def test_threshold_is_midpoint_of_bounds(self):
        self.assertEqual(reactivation_threshold(4.0, 1.0), 2.5)

    def test_pps_runs_on_standard_systems(self):
        matrix, rhs = ip.Shary_system(3)
        result = ip.linear.PPS(matrix, rhs, maxiter=50)
        self.assertEqual(result.shape, (3,))


if __name__ == "__main__":
    unittest.main()
