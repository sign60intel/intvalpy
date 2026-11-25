"""Tests for the initial-box precondition of nonlinear interval solvers."""

import unittest

import numpy as np

import intvalpy as ip
from intvalpy.nonlinear.external_evaluation import box_contains_zero


def identity_jacobian(x):
    return ip.Interval(np.eye(2), np.eye(2))


class InitialBoxPrecondition(unittest.TestCase):
    def test_box_contains_zero_requires_every_component(self):
        values = ip.asinterval([ip.Interval(-1, 1), ip.Interval(1, 2)])
        self.assertFalse(box_contains_zero(values))

        values = ip.asinterval([ip.Interval(-1, 1), ip.Interval(-2, 2)])
        self.assertTrue(box_contains_zero(values))

    def test_krawczyk_rejects_partial_zero_box(self):
        def func(x):
            return ip.asinterval([x[0] - 1, x[1] - 10])

        x0 = ip.Interval([0, 0], [2, 3])
        with self.assertRaisesRegex(Exception, "не содержит решений"):
            ip.nonlinear.Krawczyk(func, identity_jacobian, x0)

    def test_hansen_sengupta_rejects_partial_zero_box(self):
        def func(x):
            return ip.asinterval([x[0] - 1, x[1] - 10])

        x0 = ip.Interval([0, 0], [2, 3])
        with self.assertRaisesRegex(Exception, "не содержит решений"):
            ip.nonlinear.HansenSengupta(func, identity_jacobian, x0)

    def test_krawczyk_accepts_box_with_solution(self):
        def func(x):
            return ip.asinterval([x[0] - 1, x[1] - 2])

        x0 = ip.Interval([0, 1], [2, 3])
        result = ip.nonlinear.Krawczyk(func, identity_jacobian, x0)
        self.assertTrue(box_contains_zero(func(result)))


if __name__ == "__main__":
    unittest.main()
