"""Tests for twins and representative-wise twin arithmetic (§1.10)."""

import unittest

import intvalpy as ip


class InclusionTwinTests(unittest.TestCase):
    @staticmethod
    def make_twin():
        return ip.InclusionTwin(ip.Interval(1, 2), ip.Interval(1, 5))

    def test_twin_requires_lower_included_in_upper(self):
        with self.assertRaisesRegex(ValueError, 'lower'):
            ip.InclusionTwin(ip.Interval(3, 4), ip.Interval(1, 2))

    def test_twin_contains_intervals_between_its_endpoints(self):
        twin = self.make_twin()
        self.assertTrue(twin.contains(ip.Interval(1, 3)))
        self.assertFalse(twin.contains(ip.Interval(2, 3)))
        self.assertFalse(twin.contains(ip.Interval(0, 6)))

    def test_representatives_are_all_members(self):
        twin = self.make_twin()
        certificate = ip.inclusion_twin_membership_certificate(
            twin, twin.representatives(4)
        )
        self.assertTrue(certificate.is_certified)
        self.assertEqual(certificate.contained_count, certificate.sample_count)

    def test_membership_certificate_detects_outliers(self):
        certificate = ip.inclusion_twin_membership_certificate(
            self.make_twin(), (ip.Interval(1, 2), ip.Interval(2, 3))
        )
        self.assertFalse(certificate.is_certified)
        self.assertEqual(certificate.contained_count, 1)

    def test_addition_encloses_sampled_representative_sums(self):
        first = self.make_twin()
        second = ip.InclusionTwin(ip.Interval(2, 3), ip.Interval(2, 7))
        certificate = ip.inclusion_twin_operation_certificate(first, second, '+')
        self.assertTrue(certificate.is_certified)

    def test_operation_certificate_rejects_unsupported_operation(self):
        with self.assertRaisesRegex(ValueError, 'unsupported twin operation'):
            ip.inclusion_twin_operation_certificate(
                self.make_twin(), self.make_twin(), '*'
            )

    def test_empty_representative_set_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'at least one'):
            ip.inclusion_twin_membership_certificate(self.make_twin(), ())


class EndpointOrderTwinTests(unittest.TestCase):
    def test_twin_requires_componentwise_endpoint_order(self):
        with self.assertRaisesRegex(ValueError, 'componentwise'):
            ip.EndpointOrderTwin(ip.Interval(3, 0), ip.Interval(2, 1, sortQ=False))

    def test_twin_contains_endpointwise_between_values(self):
        twin = ip.EndpointOrderTwin(ip.Interval(1, 2), ip.Interval(3, 5))
        self.assertTrue(twin.contains(ip.Interval(2, 4)))
        self.assertFalse(twin.contains(ip.Interval(0.5, 4)))
        self.assertFalse(twin.contains(ip.Interval(2, 6)))

    def test_membership_certificate(self):
        twin = ip.EndpointOrderTwin(ip.Interval(1, 2), ip.Interval(3, 5))
        certificate = ip.endpoint_order_twin_membership_certificate(
            twin, (ip.Interval(2, 4), ip.Interval(1, 5))
        )
        self.assertTrue(certificate.is_certified)

    def test_addition_is_endpointwise(self):
        first = ip.EndpointOrderTwin(ip.Interval(1, 2), ip.Interval(3, 5))
        second = ip.EndpointOrderTwin(ip.Interval(0, 1), ip.Interval(2, 4))
        summed = first + second
        self.assertEqual((summed.lower.a, summed.lower.b), (1, 3))
        self.assertEqual((summed.upper.a, summed.upper.b), (5, 9))

    def test_subtraction_is_endpointwise_reversed(self):
        first = ip.EndpointOrderTwin(ip.Interval(1, 2), ip.Interval(3, 5))
        second = ip.EndpointOrderTwin(ip.Interval(0, 1), ip.Interval(2, 4))
        difference = first - second
        self.assertEqual((difference.lower.a, difference.lower.b), (-3, 0))
        self.assertEqual((difference.upper.a, difference.upper.b), (2, 5))


if __name__ == '__main__':
    unittest.main()
