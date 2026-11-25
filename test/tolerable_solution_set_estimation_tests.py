import unittest
import numpy as np

from intvalpy.linear import Neumaier
from intvalpy import Interval


class TolSolSetEstimationTests(unittest.TestCase):
    def test_Neumaier_method_for_straight_box(self):
        A = Interval([[1, 0], [0, 1]], [[1, 0], [0, 1]])
        b = Interval([-2, -3], [2, 3])
        w = np.array([2, 3])
        y_0 = np.array([0.0, 0.0])
        x = Neumaier(A, b, y_0, w)
        expected = [Interval(-2, 2), Interval(-3, 3)]
        assert all(xi == ei for xi, ei in zip(x, expected))

    def test_Neumaier_method_for_one_dim(self):
        A = Interval([[-1]], [[3]])
        b = Interval([-2], [4])
        y_0 = np.array([1.0])
        x = Neumaier(A, b, y_0)
        y = A @ x
        # directed rounding can push the upper bound one ulp outside b
        assert (y.a >= b.a).all()
        assert (y.b <= b.b + 1e-9).all()
        assert (abs(y.b - 4) < 0.0001).all() and (abs(y.a - (-1.33333)) < 0.0001).all()
