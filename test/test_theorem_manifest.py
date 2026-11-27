"""Contracts for the formal theorem manifest skeleton."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

WORKSPACE = os.environ.get('GITHUB_WORKSPACE')
ROOT = Path(WORKSPACE) if WORKSPACE else Path(__file__).resolve().parents[1]
PROOFS_DIR = ROOT / 'proofs'
GENERATOR_PATH = PROOFS_DIR / 'manage_theorem_manifest.py'
MANIFEST_PATH = PROOFS_DIR / 'theorem_manifest.json'
REGISTRY_PATH = PROOFS_DIR / 'theorem_registry.json'

PINNED_FILES = (
    'lean-toolchain',
    'lakefile.toml',
    'lake-manifest.json',
    'toolchain.json',
    'theorem_registry.json',
    'theorem_manifest.json',
)


def load_generator():
    """Load the manifest generator from its repository location."""
    specification = importlib.util.spec_from_file_location(
        'intvalpy_theorem_manifest_generator', GENERATOR_PATH
    )
    if specification is None or specification.loader is None:
        raise RuntimeError('cannot load the theorem manifest generator')
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def copy_proofs_into(destination):
    """Copy tracked proof inputs into a temporary root without build cache."""
    for name in PINNED_FILES:
        shutil.copy2(PROOFS_DIR / name, destination / name)
    shutil.copytree(PROOFS_DIR / 'kernel', destination / 'kernel')


def valid_theorem():
    """Return a structurally valid theorem declaration for negative tests."""
    return {
        'theorem_id': 'kernel.fake_theorem.v1',
        'bound_claim': 'kernel.operation_endpoint.v1',
        'formal_statement': 'finite interval multiplication endpoints agree',
        'proof_file': 'kernel/Stage1Scope.lean',
        'trusted_axioms': ['propext', 'quot.sound', 'Classical.choice'],
        'external_hypotheses': [],
        'excluded_claims': ['verified_compiled_kernel'],
    }


class TheoremManifestSkeleton(unittest.TestCase):
    """Keep the Level 3 manifest skeleton honest and machine-checkable."""

    @classmethod
    def setUpClass(cls):
        cls.generator = load_generator()
        cls.manifest_text = MANIFEST_PATH.read_text(encoding='utf-8')
        cls.manifest = json.loads(cls.manifest_text)
        cls.registry = json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))

    def _temporary_root(self):
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        copy_proofs_into(root)
        return temporary, root

    def _write_registry(self, root, registry):
        (root / 'theorem_registry.json').write_text(
            json.dumps(registry, indent=2, sort_keys=True) + '\n',
            encoding='utf-8',
        )

    def test_generator_and_pinned_inputs_are_present(self):
        self.assertTrue(GENERATOR_PATH.is_file())
        for name in PINNED_FILES:
            self.assertTrue((PROOFS_DIR / name).is_file(), name)

    def test_lean_toolchain_is_pinned(self):
        pinned = (PROOFS_DIR / 'lean-toolchain').read_text(encoding='utf-8').strip()
        self.assertEqual(pinned, 'leanprover/lean4:v4.36.0')

    def test_skeleton_declares_no_stage_one_theorems(self):
        self.assertEqual(self.registry['stage'], 'skeleton')
        self.assertEqual(self.registry['theorems'], [])
        self.assertEqual(self.manifest['status'], 'skeleton_no_theorems')
        self.assertEqual(self.manifest['theorems'], [])

    def test_skeleton_lean_file_credits_no_stage_one_theorem(self):
        source = (PROOFS_DIR / 'kernel' / 'Stage1Scope.lean').read_text(
            encoding='utf-8'
        )
        self.assertIn('not a Stage 1 theorem', source)
        self.assertIn('contained_refl_skeleton', source)

    def test_manifest_is_current(self):
        self.assertTrue(self.generator.check_manifest(PROOFS_DIR))
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            status = self.generator.main(['--check', '--root', str(PROOFS_DIR)])
        self.assertEqual(status, 0)
        self.assertIn('theorem manifest is current', stdout.getvalue())

    def test_check_rejects_tampered_manifest(self):
        temporary, root = self._temporary_root()
        with temporary:
            target = root / 'theorem_manifest.json'
            target.write_text(
                self.manifest_text.replace('"stage": "skeleton"', '"stage": "tampered"'),
                encoding='utf-8',
            )
            self.assertFalse(self.generator.check_manifest(root))

    def test_check_rejects_tampered_proof_file(self):
        temporary, root = self._temporary_root()
        with temporary:
            proof = root / 'kernel' / 'Stage1Scope.lean'
            proof.write_text(proof.read_text(encoding='utf-8') + '\n', encoding='utf-8')
            self.assertFalse(self.generator.check_manifest(root))

    def test_generator_rejects_verified_in_bound_claim(self):
        temporary, root = self._temporary_root()
        with temporary:
            theorem = valid_theorem()
            theorem['bound_claim'] = 'kernel.verified_fake.v1'
            self._write_registry(
                root, {'manifest_version': '1.0.0', 'stage': 'stage1', 'theorems': [theorem]}
            )
            with self.assertRaisesRegex(ValueError, "must not contain 'verified'"):
                self.generator.build_manifest(root)

    def test_generator_rejects_external_hypotheses(self):
        temporary, root = self._temporary_root()
        with temporary:
            theorem = valid_theorem()
            theorem['external_hypotheses'] = ['unproved amide']
            self._write_registry(
                root, {'manifest_version': '1.0.0', 'stage': 'stage1', 'theorems': [theorem]}
            )
            with self.assertRaisesRegex(ValueError, 'external hypotheses'):
                self.generator.build_manifest(root)

    def test_generator_rejects_nonstandard_axiom(self):
        temporary, root = self._temporary_root()
        with temporary:
            theorem = valid_theorem()
            theorem['trusted_axioms'] = ['custom.unproved_axiom']
            self._write_registry(
                root, {'manifest_version': '1.0.0', 'stage': 'stage1', 'theorems': [theorem]}
            )
            with self.assertRaisesRegex(ValueError, 'non-standard entries'):
                self.generator.build_manifest(root)


if __name__ == '__main__':
    unittest.main()
