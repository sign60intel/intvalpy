"""Machine-checkable contract for the generated proof specification page."""

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

import intvalpy as ip


WORKSPACE = os.environ.get(
    'GITHUB_WORKSPACE', os.environ.get('INTVALPY_SOURCE_ROOT')
)
ROOT = Path(WORKSPACE) if WORKSPACE else Path(__file__).resolve().parents[1]
GENERATOR_PATH = ROOT / 'doc' / 'generate_proof_specs.py'
DOCUMENT_PATH = ROOT / 'doc' / 'src' / 'proof_specs.rst'
INDEX_PATH = ROOT / 'doc' / 'src' / 'index.rst'


def load_generator():
    """Load the documentation generator from its repository location."""
    specification = importlib.util.spec_from_file_location(
        'intvalpy_proof_specs_generator', GENERATOR_PATH
    )
    if specification is None or specification.loader is None:
        raise RuntimeError('cannot load the proof specifications generator')
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class GeneratedProofSpecs(unittest.TestCase):
    """Keep the generated document synchronized with the live spec functions."""

    @classmethod
    def setUpClass(cls):
        cls.generator = load_generator()
        cls.document = DOCUMENT_PATH.read_text(encoding='utf-8')

    def _run_check(self, output):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            status = self.generator.main(
                ['--check', '--output', str(output)]
            )
        return status, stdout.getvalue()

    def test_generator_and_document_are_present(self):
        self.assertTrue(GENERATOR_PATH.is_file())
        self.assertTrue(DOCUMENT_PATH.is_file())
        self.assertTrue(self.document.strip())

    def test_render_is_deterministic(self):
        self.assertEqual(self.generator.render(), self.generator.render())

    def test_generated_page_matches_live_specs(self):
        self.assertEqual(self.document, self.generator.render())

    def test_check_mode_accepts_current_page(self):
        status, message = self._run_check(DOCUMENT_PATH)
        self.assertEqual(status, 0, message)
        self.assertIn('generated document is current', message)

    def test_check_mode_rejects_missing_page(self):
        with tempfile.TemporaryDirectory() as directory:
            status, message = self._run_check(
                Path(directory) / 'proof_specs.rst'
            )
        self.assertEqual(status, 1)
        self.assertIn('missing generated document', message)

    def test_check_mode_rejects_tampered_page(self):
        target = '"theorem_name": "krawczyk_existence_uniqueness"'
        self.assertIn(target, self.document)
        with tempfile.TemporaryDirectory() as directory:
            tampered_path = Path(directory) / 'proof_specs.rst'
            tampered_path.write_text(
                self.document.replace(
                    target, '"theorem_name": "tampered_krawczyk"'
                ),
                encoding='utf-8',
            )
            status, message = self._run_check(tampered_path)
            self.assertEqual(status, 1)
            self.assertIn('generated document is stale', message)
            self.assertIn('tampered_krawczyk', tampered_path.read_text())

    def test_all_solver_theorem_contracts_are_documented(self):
        for claim in ip.SOLVER_THEOREM_CLAIMS:
            with self.subTest(claim=claim):
                specification = ip.solver_theorem_contract_facts(claim)
                self.assertIsNotNone(specification)
                self.assertIn(claim, self.document)
                self.assertIn(
                    '"theorem_name": "' + specification['theorem_name'] + '"',
                    self.document,
                )
                for fact in specification['excluded_claims']:
                    self.assertIn('"' + fact + '"', self.document)

    def test_all_expression_form_contracts_are_documented(self):
        for claim in ip.EXPRESSION_FORM_CLAIMS:
            with self.subTest(claim=claim):
                specification = ip.expression_form_spec_facts(claim)
                self.assertIsNotNone(specification)
                self.assertIn(claim, self.document)
                self.assertIn(
                    '"conclusion": "' + specification['conclusion'] + '"',
                    self.document,
                )

    def test_formal_theorem_manifest_is_documented(self):
        manifest = json.loads(
            (ROOT / 'proofs' / 'theorem_manifest.json').read_text(encoding='utf-8')
        )
        self.assertIn('Formal theorem manifest', self.document)
        self.assertIn('"status": "scoped_only"', self.document)
        self.assertIn('Stage 1 through Stage 6', self.document)
        self.assertNotIn('machine-checked Stage 1 statements', self.document)
        for theorem in manifest['theorems']:
            with self.subTest(theorem_id=theorem['theorem_id']):
                self.assertIn('"' + theorem['theorem_id'] + '"', self.document)
                self.assertIn('"' + theorem['bound_claim'] + '"', self.document)
                self.assertIn('"' + theorem['proof_sha256'] + '"', self.document)

    def test_stage_six_solver_core_contracts_are_documented(self):
        self.assertIn('Machine-checked solver core contracts', self.document)
        for claim in ip.SOLVER_CONTRACT_CORE_CLAIMS:
            with self.subTest(claim=claim):
                specification = ip.solver_core_contract_facts(claim)
                self.assertIn(claim, self.document)
                self.assertIn(specification['theorem_name'], self.document)
                self.assertIn(
                    '"conclusion": "' + specification['conclusion'] + '"',
                    self.document,
                )

    def test_recorded_bridge_case_core_contract_is_documented(self):
        spec = ip.bridge_case_core_spec_facts()
        self.assertIn('Recorded bridge-case core contract', self.document)
        self.assertIn(ip.BRIDGE_CASE_CORE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn(spec['batch_theorem_name'], self.document)
        self.assertIn(
            '"conclusion": "' + spec['conclusion'] + '"', self.document
        )
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_rational_polynomial_core_contract_is_documented(self):
        spec = ip.expression_polynomial_core_spec_facts()
        self.assertIn('Rational polynomial DAG core contract', self.document)
        self.assertIn(ip.EXPRESSION_POLYNOMIAL_CORE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)
        self.assertIn('post-Stage 6 algebraic slice', self.document)
        self.assertIn('Zero-dimensional boxes', self.document)

    def test_interval_subdistributivity_core_contract_is_documented(self):
        spec = ip.interval_subdistributivity_spec_facts()
        self.assertIn('Rational interval subdistributivity core contract', self.document)
        self.assertIn(ip.INTERVAL_SUBDISTRIBUTIVITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_polynomial_dag_width_core_contract_is_documented(self):
        spec = ip.polynomial_dag_width_spec_facts()
        self.assertIn('Polynomial DAG width monotonicity core contract', self.document)
        self.assertIn(ip.POLYNOMIAL_DAG_WIDTH_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_split_refinement_enclosure_core_contract_is_documented(self):
        spec = ip.split_refinement_enclosure_spec_facts()
        self.assertIn('Polynomial DAG split refinement enclosure contract', self.document)
        self.assertIn(ip.SPLIT_REFINEMENT_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_multi_box_hull_enclosure_core_contract_is_documented(self):
        spec = ip.multi_box_hull_enclosure_spec_facts()
        self.assertIn('Polynomial DAG family-hull enclosure contract', self.document)
        self.assertIn(ip.MULTI_BOX_HULL_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_interval_width_additivity_core_contract_is_documented(self):
        spec = ip.interval_width_additivity_spec_facts()
        self.assertIn('Interval width additivity core contract', self.document)
        self.assertIn(ip.INTERVAL_WIDTH_ADDITIVITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_family_hull_monotonicity_core_contract_is_documented(self):
        spec = ip.family_hull_monotonicity_spec_facts()
        self.assertIn('Family-hull monotonicity core contract', self.document)
        self.assertIn(ip.FAMILY_HULL_MONOTONICITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_family_hull_refinement_monotonicity_core_contract_is_documented(self):
        spec = ip.family_hull_refinement_monotonicity_spec_facts()
        self.assertIn('Family-hull refinement monotonicity core contract', self.document)
        self.assertIn(ip.FAMILY_HULL_REFINEMENT_MONOTONICITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_box_lattice_laws_core_contract_is_documented(self):
        spec = ip.box_lattice_laws_spec_facts()
        self.assertIn('Box lattice laws core contract', self.document)
        self.assertIn(ip.BOX_LATTICE_LAWS_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_polynomial_dag_point_evaluation_core_contract_is_documented(self):
        spec = ip.polynomial_dag_point_evaluation_spec_facts()
        self.assertIn('Polynomial DAG point evaluation core contract', self.document)
        self.assertIn(ip.POLYNOMIAL_DAG_POINT_EVALUATION_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_split_hull_equality_core_contract_is_documented(self):
        spec = ip.split_hull_equality_spec_facts()
        self.assertIn('Split hull equality core contract', self.document)
        self.assertIn(ip.SPLIT_HULL_EQUALITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_split_width_additivity_core_contract_is_documented(self):
        spec = ip.split_width_additivity_spec_facts()
        self.assertIn('Split width additivity core contract', self.document)
        self.assertIn(ip.SPLIT_WIDTH_ADDITIVITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_two_member_family_hull_join_core_contract_is_documented(self):
        spec = ip.family_hull_join_of_two_spec_facts()
        self.assertIn('Two-member family hull join core contract', self.document)
        self.assertIn(ip.FAMILY_HULL_JOIN_OF_TWO_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_split_tree_hull_equality_core_contract_is_documented(self):
        spec = ip.split_tree_hull_equality_spec_facts()
        self.assertIn('Split tree hull equality core contract', self.document)
        self.assertIn(ip.SPLIT_TREE_HULL_EQUALITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_inclusion_order_laws_core_contract_is_documented(self):
        spec = ip.interval_inclusion_order_laws_spec_facts()
        self.assertIn('Interval inclusion order laws core contract', self.document)
        self.assertIn(ip.INTERVAL_INCLUSION_ORDER_LAWS_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_lattice_associativity_core_contract_is_documented(self):
        spec = ip.interval_lattice_associativity_spec_facts()
        self.assertIn('Interval lattice associativity core contract', self.document)
        self.assertIn(ip.INTERVAL_LATTICE_ASSOCIATIVITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_lattice_distributivity_core_contract_is_documented(self):
        spec = ip.interval_lattice_distributivity_spec_facts()
        self.assertIn('Interval lattice distributivity core contract', self.document)
        self.assertIn(ip.INTERVAL_LATTICE_DISTRIBUTIVITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_lattice_duality_core_contract_is_documented(self):
        spec = ip.interval_lattice_duality_spec_facts()
        self.assertIn('Interval lattice duality core contract', self.document)
        self.assertIn(ip.INTERVAL_LATTICE_DUALITY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_subdistributivity_right_core_contract_is_documented(self):
        spec = ip.interval_subdistributivity_right_spec_facts()
        self.assertIn('Interval subdistributivity right core contract', self.document)
        self.assertIn(ip.INTERVAL_SUBDISTRIBUTIVITY_RIGHT_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_width_negation_subtraction_core_contract_is_documented(self):
        spec = ip.interval_width_negation_subtraction_spec_facts()
        self.assertIn(
            'Interval width negation and subtraction core contract', self.document
        )
        self.assertIn(ip.INTERVAL_WIDTH_NEGATION_SUBTRACTION_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_rational_midpoint_bisection_core_contract_is_documented(self):
        spec = ip.rational_midpoint_bisection_spec_facts()
        self.assertIn('Scalar rational midpoint bisection core contract', self.document)
        self.assertIn(ip.RATIONAL_MIDPOINT_BISECTION_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_width_mono_helper_contract_is_documented(self):
        spec = ip.interval_width_mono_spec_facts()
        self.assertIn('Interval width monotonicity helper contract', self.document)
        self.assertIn(ip.INTERVAL_WIDTH_MONO_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_add_proper_helper_contract_is_documented(self):
        spec = ip.add_proper_spec_facts()
        self.assertIn('Addition properness helper contract', self.document)
        self.assertIn(ip.ADD_PROPER_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_family_hull_member_helper_contract_is_documented(self):
        spec = ip.family_hull_contains_member_spec_facts()
        self.assertIn('Family hull member containment helper contract', self.document)
        self.assertIn(ip.FAMILY_HULL_CONTAINS_MEMBER_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_split_boxes_subset_parent_helper_contract_is_documented(self):
        spec = ip.split_boxes_subset_parent_spec_facts()
        self.assertIn('Split boxes subset parent helper contract', self.document)
        self.assertIn(ip.SPLIT_BOXES_SUBSET_PARENT_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_included_transitive_helper_contract_is_documented(self):
        spec = ip.included_transitive_spec_facts()
        self.assertIn('Inclusion transitivity helper contract', self.document)
        self.assertIn(ip.INCLUDED_TRANSITIVE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_zero_free_division_core_contract_is_documented(self):
        spec = ip.rational_division_zero_free_spec_facts()
        self.assertIn('Zero-free rational division core contract', self.document)
        self.assertIn(ip.RATIONAL_DIVISION_ZERO_FREE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_improper_zero_divisor_witness_contract_is_documented(self):
        spec = ip.improper_crossing_zero_divisor_spec_facts()
        self.assertIn(
            'Improper crossing zero-divisor witness contract', self.document
        )
        self.assertIn(ip.IMPROPER_CROSSING_ZERO_DIVISOR_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_zero_free_product_nonzero_contract_is_documented(self):
        spec = ip.zero_free_product_nonzero_spec_facts()
        self.assertIn('Zero-free product nonzero core contract', self.document)
        self.assertIn(ip.ZERO_FREE_PRODUCT_NONZERO_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_improper_touching_zero_witness_contract_is_documented(self):
        spec = ip.improper_touching_zero_divisor_spec_facts()
        self.assertIn(
            'Improper touching-zero zero-divisor witness contract',
            self.document,
        )
        self.assertIn(
            ip.IMPROPER_TOUCHING_ZERO_DIVISOR_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_nonnegative_proper_natural_power_contract_is_documented(self):
        spec = ip.nonnegative_proper_natural_power_spec_facts()
        self.assertIn(
            'Nonnegative proper natural-power core contract', self.document
        )
        self.assertIn(
            ip.NONNEGATIVE_PROPER_NATURAL_POWER_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_decorated_mul_boundary_contract_is_documented(self):
        spec = ip.decorated_mul_boundary_policy_spec_facts()
        self.assertIn('Decorated multiplication boundary contract', self.document)
        self.assertIn(
            ip.DECORATED_MUL_BOUNDARY_POLICY_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_crossing_touching_zero_divisor_contract_is_documented(self):
        spec = ip.improper_crossing_touching_zero_divisor_spec_facts()
        self.assertIn(
            'Improper crossing-touching zero-divisor contract', self.document
        )
        self.assertIn(
            ip.IMPROPER_CROSSING_TOUCHING_ZERO_DIVISOR_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_decorated_add_boundary_contract_is_documented(self):
        spec = ip.decorated_add_boundary_policy_spec_facts()
        self.assertIn('Decorated addition boundary contract', self.document)
        self.assertIn(ip.DECORATED_ADD_BOUNDARY_POLICY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_positive_proper_negative_power_contract_is_documented(self):
        spec = ip.positive_proper_negative_power_spec_facts()
        self.assertIn('Positive proper negative-power contract', self.document)
        self.assertIn(ip.POSITIVE_PROPER_NEGATIVE_POWER_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_negative_proper_natural_power_contract_is_documented(self):
        spec = ip.negative_proper_natural_power_spec_facts()
        self.assertIn('Negative proper natural-power contract', self.document)
        self.assertIn(ip.NEGATIVE_PROPER_NATURAL_POWER_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_zero_free_improper_division_contract_is_documented(self):
        spec = ip.zero_free_improper_division_spec_facts()
        self.assertIn('Zero-free improper-division contract', self.document)
        self.assertIn(ip.ZERO_FREE_IMPROPER_DIVISION_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_negative_proper_negative_power_contract_is_documented(self):
        spec = ip.negative_proper_negative_power_spec_facts()
        self.assertIn('Negative proper negative-power contract', self.document)
        self.assertIn(ip.NEGATIVE_PROPER_NEGATIVE_POWER_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_proper_zero_divisor_boundary_contract_is_documented(self):
        spec = ip.proper_zero_divisor_boundary_spec_facts()
        self.assertIn('Proper zero-divisor boundary contract', self.document)
        self.assertIn(ip.PROPER_ZERO_DIVISOR_BOUNDARY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_proper_zero_inverse_boundary_contract_is_documented(self):
        spec = ip.proper_zero_inverse_boundary_spec_facts()
        self.assertIn('Proper zero-inverse boundary contract', self.document)
        self.assertIn(ip.PROPER_ZERO_INVERSE_BOUNDARY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_true_zero_interval_division_contract_is_documented(self):
        spec = ip.true_zero_interval_division_spec_facts()
        self.assertIn('True zero-interval division contract', self.document)
        self.assertIn(ip.TRUE_ZERO_INTERVAL_DIVISION_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_kaucher_zero_divisor_iff_contract_is_documented(self):
        spec = ip.kaucher_zero_divisor_iff_spec_facts()
        self.assertIn('Kaucher zero-divisor iff contract', self.document)
        self.assertIn(ip.KAUCHER_ZERO_DIVISOR_IFF_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_normal_decode_contract_is_documented(self):
        spec = ip.binary64_positive_normal_decode_spec_facts()
        self.assertIn('Binary64 positive-normal decode contract', self.document)
        self.assertIn(ip.BINARY64_POSITIVE_NORMAL_DECODE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_normal_outward_rounding_contract_is_documented(self):
        spec = ip.binary64_normal_outward_rounding_spec_facts()
        self.assertIn(
            'Binary64 positive-normal outward rounding contract',
            self.document,
        )
        self.assertIn(ip.BINARY64_NORMAL_OUTWARD_ROUNDING_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_normal_addition_contract_is_documented(self):
        spec = ip.binary64_positive_normal_addition_spec_facts()
        self.assertIn(
            'Binary64 positive-normal addition enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_NORMAL_ADDITION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_negative_normal_addition_contract_is_documented(self):
        spec = ip.binary64_negative_normal_addition_spec_facts()
        self.assertIn(
            'Binary64 negative-normal addition enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_NEGATIVE_NORMAL_ADDITION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_same_binade_addition_contract_is_documented(self):
        spec = ip.binary64_positive_same_binade_addition_spec_facts()
        self.assertIn(
            'Binary64 positive same-binade addition enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_SAME_BINADE_ADDITION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_negative_normal_subtraction_contract_is_documented(self):
        spec = ip.binary64_negative_normal_subtraction_spec_facts()
        self.assertIn(
            'Binary64 negative-normal subtraction enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_negative_normal_subtraction_positive_contract_is_documented(
        self,
    ):
        spec = ip.binary64_negative_normal_subtraction_positive_spec_facts()
        self.assertIn(
            'Binary64 negative-normal positive-result subtraction '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_same_binade_subtraction_positive_contract_is_documented(
        self,
    ):
        spec = ip.binary64_positive_same_binade_subtraction_positive_spec_facts()
        self.assertIn(
            'Binary64 positive same-binade positive-result subtraction '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_SAME_BINADE_SUBTRACTION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_negative_normal_multiplication_contract_is_documented(
        self,
    ):
        spec = ip.binary64_negative_normal_multiplication_spec_facts()
        self.assertIn(
            'Binary64 negative-normal multiplication enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_same_binade_multiplication_contract_is_documented(
        self,
    ):
        spec = ip.binary64_positive_same_binade_multiplication_spec_facts()
        self.assertIn(
            'Binary64 positive same-binade multiplication enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_SAME_BINADE_MULTIPLICATION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_negative_normal_division_contract_is_documented(self):
        spec = ip.binary64_negative_normal_division_spec_facts()
        self.assertIn(
            'Binary64 negative-normal division enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_NEGATIVE_NORMAL_DIVISION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_same_binade_division_contract_is_documented(
        self,
    ):
        spec = ip.binary64_positive_same_binade_division_spec_facts()
        self.assertIn(
            'Binary64 positive same-binade division enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_SAME_BINADE_DIVISION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_negative_normal_zero_difference_contract_is_documented(
        self,
    ):
        spec = ip.binary64_negative_normal_zero_difference_spec_facts()
        self.assertIn(
            'Binary64 negative-normal zero-difference enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_NEGATIVE_NORMAL_ZERO_DIFFERENCE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_normal_zero_difference_contract_is_documented(
        self,
    ):
        spec = ip.binary64_positive_normal_zero_difference_spec_facts()
        self.assertIn(
            'Binary64 positive-normal zero-difference enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_NORMAL_ZERO_DIFFERENCE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_zero_sum_contract_is_documented(self):
        spec = ip.binary64_mixed_sign_zero_sum_spec_facts()
        self.assertIn(
            'Binary64 mixed-sign zero-sum enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_ZERO_SUM_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_addition_positive_contract_is_documented(
        self,
    ):
        spec = ip.binary64_mixed_sign_addition_positive_spec_facts()
        self.assertIn(
            'Binary64 mixed-sign addition (positive result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_ADDITION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_addition_nonpositive_contract_is_documented(
        self,
    ):
        spec = ip.binary64_mixed_sign_addition_nonpositive_spec_facts()
        self.assertIn(
            'Binary64 mixed-sign addition (nonpositive result) enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_addition_reversed_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_mixed_sign_addition_reversed_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 reversed mixed-sign addition (positive result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_addition_reversed_nonpositive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_mixed_sign_addition_reversed_nonpositive_spec_facts()
        )
        self.assertIn(
            'Binary64 reversed mixed-sign addition (nonpositive result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_multiplication_negative_contract_is_documented(
        self,
    ):
        spec = ip.binary64_mixed_sign_multiplication_negative_spec_facts()
        self.assertIn(
            'Binary64 mixed-sign multiplication (negative result) enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_multiplication_reversed_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_mixed_sign_multiplication_reversed_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 reversed mixed-sign multiplication (negative result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_division_negative_contract_is_documented(
        self,
    ):
        spec = ip.binary64_mixed_sign_division_negative_spec_facts()
        self.assertIn(
            'Binary64 mixed-sign division (negative result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_division_reversed_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_mixed_sign_division_reversed_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 reversed mixed-sign division (negative result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_subtraction_positive_contract_is_documented(
        self,
    ):
        spec = ip.binary64_mixed_sign_subtraction_positive_spec_facts()
        self.assertIn(
            'Binary64 mixed-sign subtraction (positive result) enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_SUBTRACTION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_addition_contract_is_documented(self):
        spec = ip.binary64_cross_binade_addition_spec_facts()
        self.assertIn(
            'Binary64 cross-binade addition enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_ADDITION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_negative_addition_contract_is_documented(
        self,
    ):
        spec = ip.binary64_cross_binade_negative_addition_spec_facts()
        self.assertIn(
            'Binary64 cross-binade negative addition enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_NEGATIVE_ADDITION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_negative_addition_contract_is_documented(
        self,
    ):
        spec = ip.binary64_automatic_binade_negative_addition_spec_facts()
        self.assertIn(
            'Binary64 automatic-binade negative addition enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_ADDITION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_mixed_sign_subtraction_negative_contract_is_documented(
        self,
    ):
        spec = ip.binary64_mixed_sign_subtraction_negative_spec_facts()
        self.assertIn(
            'Binary64 mixed-sign subtraction (negative result) enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_subtraction_positive_contract_is_documented(
        self,
    ):
        spec = ip.binary64_cross_binade_subtraction_positive_spec_facts()
        self.assertIn(
            'Binary64 cross-binade subtraction (positive result) enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_SUBTRACTION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_negative_subtraction_contract_is_documented(
        self,
    ):
        spec = ip.binary64_cross_binade_negative_subtraction_spec_facts()
        self.assertIn(
            'Binary64 cross-binade negative subtraction enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_NEGATIVE_SUBTRACTION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_negative_subtraction_contract_is_documented(
        self,
    ):
        spec = ip.binary64_automatic_binade_negative_subtraction_spec_facts()
        self.assertIn(
            'Binary64 automatic-binade negative subtraction enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_negative_normal_subtraction_contract_is_documented(
        self,
    ):
        spec = ip.binary64_cross_binade_negative_normal_subtraction_spec_facts()
        self.assertIn(
            'Binary64 cross-binade negative-normal subtraction enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_negative_normal_subtraction_contract_is_documented(
        self,
    ):
        spec = ip.binary64_automatic_binade_negative_normal_subtraction_spec_facts()
        self.assertIn(
            'Binary64 automatic-binade negative-normal subtraction enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_SUBTRACTION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_addition_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_addition_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade mixed-sign addition (positive result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_addition_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_addition_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade mixed-sign addition enclosure '
            'contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_subtraction_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_subtraction_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade mixed-sign subtraction (negative result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_subtraction_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_subtraction_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade mixed-sign subtraction (negative '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_multiplication_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_multiplication_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade mixed-sign multiplication (negative result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_multiplication_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_multiplication_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade mixed-sign multiplication (negative '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_division_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_division_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade mixed-sign division (negative result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_division_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_division_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade mixed-sign division (negative '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_multiplication_reversed_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_multiplication_reversed_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade reversed mixed-sign multiplication (negative '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_multiplication_reversed_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_multiplication_reversed_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade reversed mixed-sign multiplication '
            '(negative result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_MULTIPLICATION_REVERSED_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_division_reversed_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_division_reversed_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade reversed mixed-sign division (negative '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_division_reversed_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_division_reversed_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade reversed mixed-sign division '
            '(negative result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_DIVISION_REVERSED_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_subtraction_reversed_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_subtraction_reversed_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade reversed mixed-sign subtraction (positive '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_subtraction_reversed_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_subtraction_reversed_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade reversed mixed-sign subtraction '
            '(positive result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_SUBTRACTION_REVERSED_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_negative_subtraction_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_negative_subtraction_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade neg/neg subtraction (positive '
            'difference) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_SUBTRACTION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_negative_normal_subtraction_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_negative_normal_subtraction_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade neg/neg subtraction (positive '
            'difference) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_SUBTRACTION_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_addition_reversed_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_addition_reversed_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade reversed mixed-sign addition (positive '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_addition_reversed_positive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_addition_reversed_positive_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade reversed mixed-sign addition '
            '(positive result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_POSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_addition_nonpositive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_addition_nonpositive_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade mixed-sign addition (nonpositive result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_addition_nonpositive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_addition_nonpositive_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade mixed-sign addition (nonpositive '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_NONPOSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_mixed_sign_addition_reversed_nonpositive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_cross_binade_mixed_sign_addition_reversed_nonpositive_spec_facts()
        )
        self.assertIn(
            'Binary64 cross-binade reversed mixed-sign addition (nonpositive '
            'result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_automatic_binade_mixed_sign_addition_reversed_nonpositive_spec_facts()
        )
        self.assertIn(
            'Binary64 automatic-binade reversed mixed-sign addition '
            '(nonpositive result) enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_MIXED_SIGN_ADDITION_REVERSED_NONPOSITIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_multiplication_contract_is_documented(self):
        spec = ip.binary64_cross_binade_multiplication_spec_facts()
        self.assertIn(
            'Binary64 cross-binade multiplication enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_MULTIPLICATION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_negative_normal_multiplication_contract_is_documented(
        self,
    ):
        spec = ip.binary64_cross_binade_negative_normal_multiplication_spec_facts()
        self.assertIn(
            'Binary64 cross-binade neg-neg multiplication enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_negative_normal_multiplication_contract_is_documented(
        self,
    ):
        spec = ip.binary64_automatic_binade_negative_normal_multiplication_spec_facts()
        self.assertIn(
            'Binary64 automatic-binade neg-neg multiplication enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_MULTIPLICATION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_division_contract_is_documented(self):
        spec = ip.binary64_cross_binade_division_spec_facts()
        self.assertIn(
            'Binary64 cross-binade division enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_DIVISION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_cross_binade_negative_normal_division_contract_is_documented(
        self,
    ):
        spec = ip.binary64_cross_binade_negative_normal_division_spec_facts()
        self.assertIn(
            'Binary64 cross-binade neg-neg division enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CROSS_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_negative_normal_division_contract_is_documented(
        self,
    ):
        spec = ip.binary64_automatic_binade_negative_normal_division_spec_facts()
        self.assertIn(
            'Binary64 automatic-binade neg-neg division enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_NEGATIVE_NORMAL_DIVISION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_selection_contract_is_documented(self):
        spec = ip.binary64_automatic_binade_selection_spec_facts()
        self.assertIn(
            'Binary64 automatic binade selection enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_selection_subtraction_contract_is_documented(self):
        spec = ip.binary64_automatic_binade_selection_subtraction_spec_facts()
        self.assertIn(
            'Binary64 automatic binade selection subtraction enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_SUBTRACTION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_selection_multiplication_contract_is_documented(self):
        spec = ip.binary64_automatic_binade_selection_multiplication_spec_facts()
        self.assertIn(
            'Binary64 automatic binade selection multiplication enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_MULTIPLICATION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_automatic_binade_selection_division_contract_is_documented(self):
        spec = ip.binary64_automatic_binade_selection_division_spec_facts()
        self.assertIn(
            'Binary64 automatic binade selection division enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_AUTOMATIC_BINADE_SELECTION_DIVISION_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_normal_subtraction_contract_is_documented(self):
        spec = ip.binary64_positive_normal_subtraction_spec_facts()
        self.assertIn(
            'Binary64 positive-normal subtraction enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_normal_subtraction_negative_contract_is_documented(
        self,
    ):
        spec = (
            ip.binary64_positive_normal_subtraction_negative_spec_facts()
        )
        self.assertIn(
            'Binary64 positive-normal subtraction (negative result) '
            'enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_NORMAL_SUBTRACTION_NEGATIVE_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_normal_multiplication_contract_is_documented(self):
        spec = ip.binary64_positive_normal_multiplication_spec_facts()
        self.assertIn(
            'Binary64 positive-normal multiplication enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_NORMAL_MULTIPLICATION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_positive_normal_division_contract_is_documented(self):
        spec = ip.binary64_positive_normal_division_spec_facts()
        self.assertIn(
            'Binary64 positive-normal division enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_POSITIVE_NORMAL_DIVISION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_zero_subnormal_contract_is_documented(self):
        spec = ip.binary64_zero_subnormal_spec_facts()
        self.assertIn(
            'Binary64 zero/subnormal enclosure contract',
            self.document,
        )
        self.assertIn(ip.BINARY64_ZERO_SUBNORMAL_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_out_of_range_boundary_contract_is_documented(self):
        spec = ip.binary64_out_of_range_boundary_spec_facts()
        self.assertIn(
            'Binary64 out-of-range boundary contract',
            self.document,
        )
        self.assertIn(ip.BINARY64_OUT_OF_RANGE_BOUNDARY_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_infinity_nan_exclusion_contract_is_documented(self):
        spec = ip.binary64_infinity_nan_exclusion_spec_facts()
        self.assertIn(
            'Binary64 infinity/NaN exclusion contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_INFINITY_NAN_EXCLUSION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_binary64_checker_fenv_independence_contract_is_documented(self):
        spec = ip.binary64_checker_fenv_independence_spec_facts()
        self.assertIn(
            'Binary64 checker fenv independence contract',
            self.document,
        )
        self.assertIn(
            ip.BINARY64_CHECKER_FENV_INDEPENDENCE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_sqrt_outward_rounding_contract_is_documented(self):
        spec = ip.sqrt_outward_rounding_spec_facts()
        self.assertIn('Sqrt outward rounding contract', self.document)
        self.assertIn(ip.SQRT_OUTWARD_ROUNDING_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_sqrt_rational_witness_contract_is_documented(self):
        spec = ip.sqrt_rational_witness_enclosure_spec_facts()
        self.assertIn(
            'Sqrt rational witness enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.SQRT_RATIONAL_WITNESS_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_exp_rational_witness_contract_is_documented(self):
        spec = ip.exp_rational_witness_enclosure_spec_facts()
        self.assertIn(
            'Exp rational witness enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.EXP_RATIONAL_WITNESS_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_exp_outward_rounding_contract_is_documented(self):
        spec = ip.exp_outward_rounding_spec_facts()
        self.assertIn(
            'Exp outward rounding contract',
            self.document,
        )
        self.assertIn(
            ip.EXP_OUTWARD_ROUNDING_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_log_outward_rounding_contract_is_documented(self):
        spec = ip.log_outward_rounding_spec_facts()
        self.assertIn('Log outward rounding contract', self.document)
        self.assertIn(ip.LOG_OUTWARD_ROUNDING_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_log_artanh_tail_contract_is_documented(self):
        spec = ip.log_artanh_tail_witness_enclosure_spec_facts()
        self.assertIn(
            'Log artanh-tail rational witness enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.LOG_ARTANH_TAIL_WITNESS_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_cos_outward_rounding_contract_is_documented(self):
        spec = ip.cos_outward_rounding_spec_facts()
        self.assertIn('Cos outward rounding contract', self.document)
        self.assertIn(ip.COS_OUTWARD_ROUNDING_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_cos_rational_witness_contract_is_documented(self):
        spec = ip.cos_rational_witness_enclosure_spec_facts()
        self.assertIn(
            'Cos rational witness enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.COS_RATIONAL_WITNESS_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_sin_cos_primary_enclosure_contract_is_documented(self):
        spec = ip.sin_cos_primary_enclosure_spec_facts()
        self.assertIn('Sin cos primary enclosure contract', self.document)
        self.assertIn(ip.SIN_COS_PRIMARY_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sin_cos_full_outward_enclosure_contract_is_documented(self):
        spec = ip.sin_cos_full_outward_enclosure_spec_facts()
        self.assertIn('Sin cos full outward enclosure contract', self.document)
        self.assertIn(ip.SIN_COS_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sin_cos_monotone_ring_contract_is_documented(self):
        spec = ip.sin_cos_monotone_ring_spec_facts()
        self.assertIn('Sin cos monotone ring contract', self.document)
        self.assertIn(ip.SIN_COS_MONOTONE_RING_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sin_cos_monotone_ring_q_contract_is_documented(self):
        spec = ip.sin_cos_monotone_ring_q_spec_facts()
        self.assertIn('Sin cos monotone ring q contract', self.document)
        self.assertIn(ip.SIN_COS_MONOTONE_RING_Q_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sin_cos_tight_full_outward_enclosure_q_contract_is_documented(self):
        spec = ip.sin_cos_tight_full_outward_enclosure_q_spec_facts()
        self.assertIn(
            'Sin cos tight full outward enclosure q contract',
            self.document,
        )
        self.assertIn(
            ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_Q_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sin_cos_tight_full_outward_enclosure_contract_is_documented(self):
        spec = ip.sin_cos_tight_full_outward_enclosure_spec_facts()
        self.assertIn(
            'Sin cos tight full outward enclosure contract', self.document
        )
        self.assertIn(
            ip.SIN_COS_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_exp_full_outward_enclosure_contract_is_documented(self):
        spec = ip.exp_full_outward_enclosure_spec_facts()
        self.assertIn('Exp full outward enclosure contract', self.document)
        self.assertIn(ip.EXP_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_exp_tight_full_outward_enclosure_contract_is_documented(self):
        spec = ip.exp_tight_full_outward_enclosure_spec_facts()
        self.assertIn(
            'Exp tight full outward enclosure contract', self.document
        )
        self.assertIn(
            ip.EXP_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_log_tight_full_outward_enclosure_contract_is_documented(self):
        spec = ip.log_tight_full_outward_enclosure_spec_facts()
        self.assertIn(
            'Log tight full outward enclosure contract', self.document
        )
        self.assertIn(
            ip.LOG_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_log_full_outward_enclosure_contract_is_documented(self):
        spec = ip.log_full_outward_enclosure_spec_facts()
        self.assertIn('Log full outward enclosure contract', self.document)
        self.assertIn(ip.LOG_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sqrt_full_outward_enclosure_contract_is_documented(self):
        spec = ip.sqrt_full_outward_enclosure_spec_facts()
        self.assertIn('Sqrt full outward enclosure contract', self.document)
        self.assertIn(ip.SQRT_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sqrt_tight_outward_enclosure_contract_is_documented(self):
        spec = ip.sqrt_tight_outward_enclosure_spec_facts()
        self.assertIn('Sqrt tight outward enclosure contract', self.document)
        self.assertIn(ip.SQRT_TIGHT_OUTWARD_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sqrt_tight_full_outward_enclosure_contract_is_documented(self):
        spec = ip.sqrt_tight_full_outward_enclosure_spec_facts()
        self.assertIn('Sqrt tight full outward enclosure contract', self.document)
        self.assertIn(ip.SQRT_TIGHT_FULL_OUTWARD_ENCLOSURE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sin_cos_symmetry_reduction_contract_is_documented(self):
        spec = ip.sin_cos_symmetry_reduction_spec_facts()
        self.assertIn('Sin cos symmetry reduction contract', self.document)
        self.assertIn(ip.SIN_COS_SYMMETRY_REDUCTION_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('\"conclusion\": \"' + spec['conclusion'] + '\"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('\"' + non_claim + '\"', self.document)

    def test_sin_cos_period_reduction_contract_is_documented(self):
        spec = ip.sin_cos_period_reduction_spec_facts()
        self.assertIn('Sin cos period reduction contract', self.document)
        self.assertIn(ip.SIN_COS_PERIOD_REDUCTION_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_sin_outward_rounding_contract_is_documented(self):
        spec = ip.sin_outward_rounding_spec_facts()
        self.assertIn('Sin outward rounding contract', self.document)
        self.assertIn(ip.SIN_OUTWARD_ROUNDING_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_sin_rational_witness_contract_is_documented(self):
        spec = ip.sin_rational_witness_enclosure_spec_facts()
        self.assertIn(
            'Sin rational witness enclosure contract',
            self.document,
        )
        self.assertIn(
            ip.SIN_RATIONAL_WITNESS_ENCLOSURE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_stage5_extracted_endpoint_order_contract_is_documented(self):
        spec = ip.stage5_extracted_endpoint_order_spec_facts()
        self.assertIn(
            'Stage 5 extracted endpoint order contract',
            self.document,
        )
        self.assertIn(ip.KERNEL_STAGE5_ENDPOINT_ORDER_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_stage5_exported_endpoint_order_contract_is_documented(self):
        spec = ip.stage5_exported_endpoint_order_spec_facts()
        self.assertIn(
            'Stage 5 exported endpoint order contract',
            self.document,
        )
        self.assertIn(
            ip.KERNEL_STAGE5_EXPORTED_ENDPOINT_ORDER_CLAIM,
            self.document,
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_stage5_pinned_native_conformance_contract_is_documented(self):
        spec = ip.stage5_pinned_native_conformance_spec_facts()
        self.assertIn(
            'Stage 5 pinned native conformance contract', self.document
        )
        self.assertIn(
            ip.KERNEL_STAGE5_PINNED_NATIVE_CONFORMANCE_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_stage5_bridge_role_contract_is_documented(self):
        spec = ip.stage5_bridge_role_spec_facts()
        self.assertIn('Stage 5 bridge role boundary contract', self.document)
        self.assertIn(ip.KERNEL_STAGE5_BRIDGE_ROLE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_stage5_wire_serialization_contract_is_documented(self):
        spec = ip.stage5_wire_serialization_spec_facts()
        self.assertIn(
            'Stage 5 wire serialization boundary contract', self.document
        )
        self.assertIn(
            ip.KERNEL_STAGE5_WIRE_SERIALIZATION_CLAIM, self.document
        )
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_rational_witness_role_contract_is_documented(self):
        spec = ip.rational_witness_role_spec_facts()
        self.assertIn('WP-6 rational-witness role contract', self.document)
        self.assertIn(ip.KERNEL_RATIONAL_WITNESS_ROLE_CLAIM, self.document)
        self.assertIn(spec['theorem_name'], self.document)
        self.assertIn('"conclusion": "' + spec['conclusion'] + '"', self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn('"' + non_claim + '"', self.document)

    def test_pipeline_and_trusted_base_boundary_are_documented(self):
        pipeline = ip.end_to_end_pipeline_spec_facts()
        boundary = ip.trusted_base_boundary_facts()
        for claim in pipeline['stage_claims']:
            self.assertIn(claim, self.document)
        for hypothesis in boundary['external_hypotheses']:
            self.assertIn(hypothesis, self.document)
        self.assertNotIn(
            'cython_conformance_is_a_regression_bridge_not_a_kernel_proof',
            self.document,
        )
        for excluded in boundary['excluded_claims']:
            self.assertIn(excluded, self.document)
        self.assertIn(ip.CERTIFICATE_CHECKER_VERSION, self.document)

    def test_regression_baseline_contract_is_documented(self):
        spec = ip.regression_baseline_spec_facts()
        self.assertIn('Regression baseline audit contract', self.document)
        self.assertIn(ip.REGRESSION_BASELINE_CLAIM, self.document)
        for non_claim in spec['excluded_claims']:
            self.assertIn(non_claim, self.document)

    def test_generated_page_is_in_the_documentation_index(self):
        index = INDEX_PATH.read_text(encoding='utf-8')
        self.assertIn('proof_specs', index)


if __name__ == '__main__':
    unittest.main()
