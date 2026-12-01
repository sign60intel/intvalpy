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


def batch_certificate(**overrides):
    """Build a well-formed certificate for the Oettli batch core."""
    specification = ip.oettli_batch_core_spec_facts()
    inputs = {
        'center_matrix': [['1', '0'], ['0', '1']],
        'radius_matrix': [['1/2', '0'], ['0', '1/2']],
        'rhs_center': ['1', '1'],
        'rhs_radius': ['1/2', '1/2'],
        'points': [['1/2', '1/2'], ['1', '1']],
        'tolerance': '0',
        'solution_set_kind': 'united',
        'batch_residual_holds': True,
        'theorem_name': specification['theorem_name'],
        'external_hypotheses': list(specification['external_hypotheses']),
        'checked_facts': list(specification['checked_facts']),
        'excluded_claims': list(specification['excluded_claims']),
        'conclusion': specification['conclusion'],
    }
    inputs.update(overrides)
    return ip.Certificate(
        claim=ip.OETTLI_BATCH_CORE_CLAIM,
        proof={'inputs': inputs},
        checker_version=ip.CERTIFICATE_CHECKER_VERSION,
        inputs_hash=ip.canonical_digest(inputs),
    )


def retampered_certificate(certificate, mutate):
    """Return a certificate whose hash matches mutated inputs."""
    import copy

    inputs = copy.deepcopy(certificate.proof['inputs'])
    mutate(inputs)
    return ip.Certificate(
        claim=certificate.claim,
        proof={'inputs': inputs},
        checker_version=certificate.checker_version,
        inputs_hash=ip.canonical_digest(inputs),
    )


class OettliBatchCoreCheckerTest(unittest.TestCase):
    def test_spec_declares_no_external_hypotheses(self):
        specification = ip.oettli_batch_core_spec_facts()
        self.assertEqual(
            specification['theorem_name'], 'oettli_united_residual_batch'
        )
        self.assertEqual(specification['external_hypotheses'], ())
        self.assertTrue(specification['checked_facts'])
        for excluded in (
            'full_oettli_equivalence',
            'perturbed_system_witness_constructed',
            'lp_solver_verification',
            'nonzero_tolerance_membership',
            'candidate_enumeration_completeness',
            'compiled_kernel_verification',
        ):
            self.assertIn(excluded, specification['excluded_claims'])

    def test_claim_is_in_trusted_base(self):
        self.assertIn(
            ip.OETTLI_BATCH_CORE_CLAIM, ip.trusted_base_checkers()
        )
        self.assertIsNotNone(
            ip.solver_core_contract_facts(ip.OETTLI_BATCH_CORE_CLAIM)
        )

    def test_valid_certificate_holds(self):
        report = ip.check_certificate_by_trusted_base(batch_certificate())
        self.assertTrue(report.is_valid, report.errors)
        self.assertTrue(report.claim_holds)
        self.assertEqual(report.errors, ())

    def test_failing_point_is_rejected(self):
        certificate = retampered_certificate(
            batch_certificate(),
            lambda inputs: inputs.update(points=[['1/2', '1/2'], ['0', '0']]),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('point 1 row', ' '.join(report.errors))

    def test_wrong_kind_is_rejected(self):
        certificate = retampered_certificate(
            batch_certificate(),
            lambda inputs: inputs.update(solution_set_kind='tolerance'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_missing_flag_is_rejected(self):
        certificate = retampered_certificate(
            batch_certificate(),
            lambda inputs: inputs.update(batch_residual_holds=False),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.claim_holds)
        self.assertIn('batch residual flag', ' '.join(report.errors))

    def test_tampered_contract_field_is_rejected(self):
        certificate = retampered_certificate(
            batch_certificate(),
            lambda inputs: inputs.update(conclusion='full_oettli_equivalence'),
        )
        report = ip.check_certificate_by_trusted_base(certificate)
        self.assertFalse(report.is_valid)

    def test_wrong_claim_is_rejected(self):
        import dataclasses

        certificate = batch_certificate()
        wrong = dataclasses.replace(
            certificate, claim=ip.OETTLI_CORE_CLAIM
        )
        report = ip.check_oettli_batch_core_proof(wrong)
        self.assertFalse(report.is_valid)

    def test_changed_inputs_without_hash_update_are_rejected(self):
        import dataclasses

        certificate = batch_certificate()
        stale = dataclasses.replace(
            certificate,
            proof={'inputs': dict(
                certificate.proof['inputs'],
                points=[['1', '1'], ['1/2', '1/2']],
            )},
        )
        # reordered points still satisfy the bound; only the hash is stale
        report = ip.check_certificate_by_trusted_base(stale)
        self.assertFalse(report.is_valid)
        self.assertIn('inputs hash', ' '.join(report.errors))

    def test_tolerance_type_is_exact_in_checker(self):
        for tolerance in (True, '1/2', 0.5, None):
            with self.subTest(tolerance=tolerance):
                certificate = retampered_certificate(
                    batch_certificate(),
                    lambda inputs, t=tolerance: inputs.update(tolerance=t),
                )
                report = ip.check_certificate_by_trusted_base(certificate)
                self.assertFalse(report.claim_holds)


if __name__ == '__main__':
    unittest.main()
