"""Local contract checks for the Stage 5 wiring in the Ubuntu CI job."""

import os
from pathlib import Path
import unittest

import intvalpy as ip


WORKSPACE = Path(
    os.environ.get(
        'INTVALPY_SOURCE_ROOT', str(Path(__file__).resolve().parents[1])
    )
)
TESTS_WORKFLOW = WORKSPACE / '.github' / 'workflows' / 'tests.yml'
BUILD_SCRIPT = WORKSPACE / 'proofs' / 'build_stage5_reference.sh'
LIBRARY_PATH = 'proofs/.lake/build/stage5/libstage5_reference.so'


class Stage5CIContractTests(unittest.TestCase):
    def test_workflow_builds_the_stage5_library(self):
        workflow = TESTS_WORKFLOW.read_text(encoding='utf-8')
        self.assertIn('Install pinned Lean toolchain', workflow)
        self.assertIn('proofs/build_stage5_reference.sh', workflow)
        self.assertIn('INTVALPY_STAGE5_REFERENCE_LIBRARY', workflow)
        self.assertIn(LIBRARY_PATH, workflow)

    def test_core_tests_receive_the_library_path(self):
        workflow = TESTS_WORKFLOW.read_text(encoding='utf-8')
        start = workflow.index('Run core tests')
        end = workflow.index('Run ITF1788 conformance tests')
        core_step = workflow[start:end]
        self.assertIn('INTVALPY_STAGE5_REFERENCE_LIBRARY', core_step)
        self.assertIn(LIBRARY_PATH, core_step)
        self.assertIn('python -m unittest discover', core_step)

    def test_build_script_uses_reproducible_paths(self):
        script = BUILD_SCRIPT.read_text(encoding='utf-8')
        self.assertIn('SCRIPT_DIR', script)
        self.assertIn('kernel/Stage5Mirror.lean', script)
        self.assertIn('libleanshared.so', script)
        self.assertNotIn('/tmp/', script)

    def test_build_script_asserts_the_pinned_compiler_and_flags(self):
        script = BUILD_SCRIPT.read_text(encoding='utf-8')
        pin = ip.STAGE5_NATIVE_BUILD_PIN
        self.assertIn('PINNED_CC=', script)
        self.assertIn('PINNED_FLAGS=', script)
        self.assertIn('cc --version', script)
        self.assertIn(pin.compiler_version, script)
        for flag in pin.cc_flags:
            self.assertIn(flag, script)
        for forbidden in ('-ffast-math', '-Ofast', '-ffp-contract=fast'):
            self.assertIn(forbidden, script)
        self.assertIn('generated-c-sha256', script)
        self.assertIn('library-sha256', script)


if __name__ == '__main__':
    unittest.main()
