"""Tests that legacy module paths are gone and optional modules stay importable."""

import json
import unittest
from pathlib import Path

import intvalpy as ip


class ModuleImports(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]

    STALE_TOKENS = (
        "intvalpy.RealInterval",
        "intvalpy.ralgb5",
        "intvalpy.utils import zeros",
        "intvalpy.linear.overdetermined",
        "increasedPrecisionQ",
        "ip.Shary(",
        "ip.Neumeier(",
        "ip.IPlot(",
    )

    def test_optional_nonlinear_modules_import(self):
        from intvalpy.nonlinear import recognizing_functional, solution_existence

        self.assertTrue(callable(recognizing_functional.Tol.value))
        self.assertTrue(callable(solution_existence.miranda))

    def test_recognizing_functionals_expose_explicit_api(self):
        self.assertTrue(callable(ip.linear.Uni.value))
        self.assertTrue(callable(ip.linear.Tol.maximize))
        with self.assertRaises(TypeError):
            ip.linear.Uni(ip.Interval(1, 2), ip.Interval(1, 2), 0)

    def test_sources_and_examples_have_no_stale_module_paths(self):
        paths = [self.ROOT / "examples" / "linear_system.py",
                 self.ROOT / "test" / "optimization" / "IntvalPy.py"]
        paths.extend((self.ROOT / "intvalpy").rglob("*.py"))
        paths.extend((self.ROOT / "examples").glob("*.ipynb"))

        for path in paths:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for token in self.STALE_TOKENS:
                self.assertNotIn(token, text, f"{token} in {path.name}")

    def test_example_notebook_uses_explicit_functional_calls(self):
        notebook = json.loads(
            (self.ROOT / "examples" / "example.ipynb").read_text(encoding="utf-8")
        )
        code = "\n".join(
            "".join(cell["source"])
            for cell in notebook["cells"]
            if cell["cell_type"] == "code"
        )
        self.assertIn("ip.linear.Uni.value(A, b, x)", code)
        self.assertIn("ip.linear.Tol.maximize(A, b)", code)


if __name__ == "__main__":
    unittest.main()
