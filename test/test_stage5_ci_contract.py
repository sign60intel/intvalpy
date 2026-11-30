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
        self.assertIn('Archive Stage 5 build for diagnosis', workflow)
        self.assertIn('actions/upload-artifact@v4', workflow)
        self.assertIn('INTVALPY_STAGE5_REFERENCE_LIBRARY', workflow)
        self.assertIn(LIBRARY_PATH, workflow)

    def test_workflow_pins_the_reproducible_compiler_image(self):
        workflow = TESTS_WORKFLOW.read_text(encoding='utf-8')
        install_step = 'name: Install pinned clang 22'
        self.assertIn('runs-on: ubuntu-22.04', workflow)
        self.assertIn(install_step, workflow)
        self.assertLess(
            workflow.index(install_step),
            workflow.index('Build Stage 5 reference library'),
        )
        start = workflow.index(install_step)
        end = workflow.index('Install pinned Lean toolchain')
        step = workflow[start:end]
        self.assertIn('apt.llvm.org/llvm.sh', step)
        self.assertIn(
            'clang-22=1:22.1.8~++20260613092327+e80beda6e255-'
            '1~exp1~20260613092437.81',
            step,
        )
        self.assertIn('update-alternatives --set cc /usr/bin/clang-22', step)
        self.assertIn('binutils=2.38-4ubuntu2.14', step)
        self.assertIn('gcc-14=14.3.0-12ubuntu1~22~ppa2', step)
        self.assertIn('libgcc-14-dev=14.3.0-12ubuntu1~22~ppa2', step)
        self.assertIn('add-apt-repository -y ppa:ubuntu-toolchain-r/test', step)
        self.assertIn('ld --version | head -n 1', step)
        self.assertIn('cc --print-file-name=crtbeginS.o', step)
        self.assertIn("dpkg-query -W -f='${Package} ${Version}\\n'", step)

    def test_pin_preserving_home_is_used_for_every_lake_step(self):
        workflow = TESTS_WORKFLOW.read_text(encoding='utf-8')
        self.assertGreaterEqual(workflow.count('HOME: /home/serg'), 4)
        self.assertIn('sudo mkdir -p "$HOME"', workflow)
        self.assertIn('sudo chown -R "$(id -u):$(id -g)" "$HOME"', workflow)
        for step_name, next_step in (
            ('Install pinned Lean toolchain', 'Build Stage 5 reference library'),
            ('Build Stage 5 reference library', 'Run core tests'),
            ('Run core tests', 'Run ITF1788 conformance tests'),
            ('Run ITF1788 conformance tests', None),
        ):
            start = workflow.index(step_name)
            end = workflow.index(next_step) if next_step else len(workflow)
            with self.subTest(step=step_name):
                self.assertIn('HOME: /home/serg', workflow[start:end])

    def test_core_tests_receive_the_library_path(self):
        workflow = TESTS_WORKFLOW.read_text(encoding='utf-8')
        start = workflow.index('Run core tests')
        end = workflow.index('Run ITF1788 conformance tests')
        core_step = workflow[start:end]
        self.assertIn('INTVALPY_STAGE5_REFERENCE_LIBRARY', core_step)
        self.assertIn(LIBRARY_PATH, core_step)
        self.assertIn("INTVALPY_STAGE5_NATIVE_BUILD: '1'", core_step)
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
        self.assertIn('PINNED_BINUTILS=', script)
        self.assertIn('PINNED_GCC=', script)
        self.assertIn('PINNED_FLAGS=', script)
        self.assertIn('cc --version', script)
        self.assertIn('dpkg-query -W -f=', script)
        self.assertIn('cc --print-file-name=crtbeginS.o', script)
        self.assertIn(pin.compiler_version, script)
        self.assertIn('2.38-4ubuntu2.14', script)
        self.assertIn('14.3.0-12ubuntu1~22~ppa2', script)
        for flag in pin.cc_flags:
            self.assertIn(flag, script)
        for forbidden in ('-ffast-math', '-Ofast', '-ffp-contract=fast'):
            self.assertIn(forbidden, script)
        self.assertIn('generated-c-sha256', script)
        self.assertIn('library-sha256', script)


if __name__ == '__main__':
    unittest.main()
