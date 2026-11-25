"""Tests for isolated floating-point rounding contexts."""

import threading
import time
import unittest

import intvalpy as ip


class RoundingModeConfiguration(unittest.TestCase):
    def test_public_rounding_constants_are_distinct(self):
        modes = (
            ip.ROUND_DOWNWARD,
            ip.ROUND_UPWARD,
            ip.ROUND_TO_NEAREST,
            ip.ROUND_TOWARD_ZERO,
        )
        self.assertEqual(len(set(modes)), 4)

    def test_context_sets_and_reports_requested_mode(self):
        baseline_mode = ip.current_rounding_mode()
        with ip.RoundingContext(ip.ROUND_DOWNWARD) as rounding_context:
            self.assertIsInstance(rounding_context, ip.RoundingContext)
            self.assertEqual(ip.current_rounding_mode(), ip.ROUND_DOWNWARD)
        self.assertEqual(ip.current_rounding_mode(), baseline_mode)


class NestedRoundingContext(unittest.TestCase):
    def test_nested_contexts_restore_outer_mode(self):
        baseline_mode = ip.current_rounding_mode()
        with ip.RoundingContext(ip.ROUND_DOWNWARD):
            with ip.RoundingContext(ip.ROUND_UPWARD):
                self.assertEqual(ip.current_rounding_mode(), ip.ROUND_UPWARD)
            self.assertEqual(ip.current_rounding_mode(), ip.ROUND_DOWNWARD)
        self.assertEqual(ip.current_rounding_mode(), baseline_mode)

    def test_exception_restores_previous_mode(self):
        baseline_mode = ip.current_rounding_mode()
        with self.assertRaises(ValueError):
            with ip.RoundingContext(ip.ROUND_UPWARD):
                raise ValueError('simulated failure inside rounding context')
        self.assertEqual(ip.current_rounding_mode(), baseline_mode)


class ConcurrentRoundingContext(unittest.TestCase):
    def test_second_thread_waits_for_first_context(self):
        first_entered = threading.Event()
        second_entered = threading.Event()
        release_first = threading.Event()

        def hold_downward_context():
            with ip.RoundingContext(ip.ROUND_DOWNWARD):
                first_entered.set()
                release_first.wait(timeout=2.0)

        def enter_upward_context():
            if first_entered.wait(timeout=2.0):
                with ip.RoundingContext(ip.ROUND_UPWARD):
                    second_entered.set()

        first_thread = threading.Thread(target=hold_downward_context)
        second_thread = threading.Thread(target=enter_upward_context)
        first_thread.start()
        second_thread.start()
        try:
            self.assertTrue(first_entered.wait(timeout=2.0))
            time.sleep(0.05)
            self.assertFalse(second_entered.is_set())
        finally:
            release_first.set()
            first_thread.join(timeout=2.0)
            second_thread.join(timeout=2.0)
        self.assertTrue(second_entered.is_set())

    def test_parallel_interval_multiplication_stays_outward(self):
        expected_product = ip.Interval(2, 6)
        failures = []
        start_together = threading.Barrier(4)

        def multiply_in_context(requested_mode):
            try:
                start_together.wait(timeout=2.0)
                for _ in range(100):
                    with ip.RoundingContext(requested_mode):
                        product = ip.Interval(1, 2) * ip.Interval(2, 3)
                    if not ip.subset(expected_product, product):
                        failures.append(product)
            except Exception as error:
                failures.append(error)

        worker_threads = [
            threading.Thread(
                target=multiply_in_context,
                args=(ip.ROUND_DOWNWARD if index % 2 else ip.ROUND_UPWARD,),
            )
            for index in range(4)
        ]
        for worker_thread in worker_threads:
            worker_thread.start()
        for worker_thread in worker_threads:
            worker_thread.join(timeout=5.0)

        self.assertEqual(failures, [])


if __name__ == '__main__':
    unittest.main()
