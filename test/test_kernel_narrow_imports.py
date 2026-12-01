"""Tripwire for WP-L4-1 slice 32: no umbrella Mathlib imports in the kernel.

`import Mathlib` forces the Lake build to require the complete Mathlib olean
closure, including tactic/linter corners whose prebuilt oleans are absent
from the Windows cache. Kernel modules must import the curated
`kernel.KernelMathlib` working set instead.
"""

import os
import unittest
from pathlib import Path


WORKSPACE = os.environ.get(
    'GITHUB_WORKSPACE', os.environ.get('INTVALPY_SOURCE_ROOT')
)
ROOT = Path(WORKSPACE) if WORKSPACE else Path(__file__).resolve().parents[1]
PROOFS_DIR = ROOT / 'proofs'
KERNEL_DIR = PROOFS_DIR / 'kernel'


class NarrowMathlibImportsTest(unittest.TestCase):
    def test_no_umbrella_mathlib_import_in_kernel(self):
        offenders = sorted(
            path.name
            for path in KERNEL_DIR.glob('*.lean')
            if any(
                line.strip() == 'import Mathlib'
                for line in path.read_text(encoding='utf-8').splitlines()
            )
        )
        self.assertEqual(offenders, [])

    def test_shared_working_set_is_wired(self):
        shared = KERNEL_DIR / 'KernelMathlib.lean'
        self.assertTrue(shared.is_file())
        lakefile = (PROOFS_DIR / 'lakefile.toml').read_text(encoding='utf-8')
        self.assertIn('"kernel.KernelMathlib"', lakefile)
        import json

        manifest = json.loads(
            (PROOFS_DIR / 'theorem_manifest.json').read_text(encoding='utf-8')
        )
        self.assertIn('kernel/KernelMathlib.lean', manifest['proof_files'])


if __name__ == '__main__':
    unittest.main()
