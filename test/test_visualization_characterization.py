"""Characterization tests for current solution-set geometry and plotting.

These tests intentionally describe the *current* behaviour before visualization
is separated from the computational core. They are the baseline for the
refactoring plan in VISUALIZATION_PLAN.md.
"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from importlib.metadata import metadata
from pathlib import Path

import matplotlib

matplotlib.use("Agg", force=True)

import matplotlib.pyplot as plt
import numpy as np

import intvalpy as ip
from intvalpy import viz
from intvalpy.kernel import visualization as kernel_visualization
from intvalpy.linear import boundary_intervals as bi
from intvalpy.linear import geometry


SQUARE_A = np.array([
    [1.0, 0.0],
    [0.0, 1.0],
    [-1.0, 0.0],
    [0.0, -1.0],
])
SQUARE_B = np.array([0.0, 0.0, -1.0, -1.0])

CUBE_A = np.array([
    [1.0, 0.0, 0.0],
    [0.0, 1.0, 0.0],
    [0.0, 0.0, 1.0],
    [-1.0, 0.0, 0.0],
    [0.0, -1.0, 0.0],
    [0.0, 0.0, -1.0],
])
CUBE_B = np.array([0.0, 0.0, 0.0, -1.0, -1.0, -1.0])

SQUARE_VERTICES = np.array([
    [0.0, 0.0],
    [0.0, 1.0],
    [1.0, 1.0],
    [1.0, 0.0],
])

SHARY_UNI_VERTICES = [
    np.array([[1.0, 1.0], [1.0, 0.0], [0.0, 0.0], [0.0, 1.0]]),
    np.array([[-1.0, 1.0], [0.0, 1.0], [0.0, 0.0], [-1.0, 0.0]]),
    np.array([[-1.0, -1.0], [-1.0, 0.0], [0.0, 0.0], [0.0, -1.0]]),
    np.array([[1.0, 0.0], [1.0, -1.0], [0.0, -1.0], [0.0, 0.0]]),
]

SHARY_TOL_VERTICES = [
    np.array([[0.5, 0.5], [0.5, 0.0], [0.0, 0.0], [0.0, 0.5]]),
    np.array([[-0.5, 0.0], [-0.5, 0.5], [0.0, 0.5], [0.0, 0.0]]),
    np.array([[-0.5, -0.5], [-0.5, 0.0], [0.0, 0.0], [0.0, -0.5]]),
    np.array([[0.5, -0.5], [0.0, -0.5], [0.0, 0.0], [0.5, 0.0]]),
]


class GeometryHelpersCharacterization(unittest.TestCase):
    def setUp(self):
        plt.close("all")
        self.addCleanup(plt.close, "all")

    def test_boundary_intervals_square(self):
        s = bi.BoundaryIntervals(SQUARE_A, SQUARE_B)

        self.assertEqual(s.shape, (4, 5))
        np.testing.assert_allclose(s[:, 4], [0.0, 1.0, 2.0, 3.0])
        np.testing.assert_allclose(
            s[:, :4],
            np.array([
                [0.0, 0.0, 1e-301, 1.0],
                [1.0, -1e-301, 0.0, 0.0],
                [1.0, 1.0, 1.0, 0.0],
                [0.0, 1.0, 1.0, 1.0],
            ]),
            atol=1e-12,
        )

    def test_intervals2path_closes_loop(self):
        s = bi.BoundaryIntervals(SQUARE_A, SQUARE_B)
        path = bi.Intervals2Path(s)

        self.assertEqual(path.shape, (5, 2))
        np.testing.assert_allclose(path[0], path[-1], atol=1e-12)
        np.testing.assert_allclose(path[:-1], SQUARE_VERTICES, atol=1e-12)

    def test_change_variable_cube(self):
        xi, at, bt, y1, y2 = bi.ChangeVariable(CUBE_A, CUBE_B, 0)

        np.testing.assert_allclose(xi, [0.0, 0.0, 0.0], atol=1e-12)
        np.testing.assert_allclose(
            at,
            np.array([
                [0.0, -1.0],
                [1.0, 0.0],
                [0.0, 0.0],
                [0.0, 1.0],
                [-1.0, 0.0],
            ]),
            atol=1e-12,
        )
        np.testing.assert_allclose(bt, [0.0, 0.0, -1.0, -1.0, -1.0], atol=1e-12)
        np.testing.assert_allclose(y1, [-0.0, 0.0, 1.0], atol=1e-12)
        np.testing.assert_allclose(y2, [0.0, -1.0, 0.0], atol=1e-12)


class GeometryApiCharacterization(unittest.TestCase):
    def setUp(self):
        plt.close("all")
        self.addCleanup(plt.close, "all")

    def test_lineqs_square_without_plotting(self):
        figure_numbers_before = set(plt.get_fignums())

        vertices = ip.lineqs(SQUARE_A, SQUARE_B, show=False)

        np.testing.assert_allclose(vertices, SQUARE_VERTICES, atol=1e-12)
        self.assertEqual(set(plt.get_fignums()), figure_numbers_before)

    def test_lineqs_square_with_plotting(self):
        figure_numbers_before = set(plt.get_fignums())

        vertices = ip.lineqs(
            SQUARE_A,
            SQUARE_B,
            show=True,
            title="Characterization square",
            save=False,
        )

        np.testing.assert_allclose(vertices, SQUARE_VERTICES, atol=1e-12)
        self.assertEqual(len(set(plt.get_fignums()) - figure_numbers_before), 1)

    def test_lineqs3d_cube_without_plotting(self):
        figure_numbers_before = set(plt.get_fignums())

        polygons = ip.lineqs3D(CUBE_A, CUBE_B, show=False)

        self.assertIsInstance(polygons, list)
        self.assertEqual(len(polygons), 6)
        for polygon in polygons:
            self.assertEqual(polygon.shape, (5, 3))
            np.testing.assert_allclose(polygon[0], polygon[-1], atol=1e-12)
            self.assertTrue(np.all(polygon >= -1e-12))
            self.assertTrue(np.all(polygon <= 1.0 + 1e-12))
        self.assertEqual(set(plt.get_fignums()), figure_numbers_before)

    def test_lineqs3d_cube_with_plotting(self):
        figure_numbers_before = set(plt.get_fignums())

        polygons = ip.lineqs3D(CUBE_A, CUBE_B, show=True)

        self.assertEqual(len(polygons), 6)
        self.assertEqual(len(set(plt.get_fignums()) - figure_numbers_before), 1)

    def test_intlinincr2_matches_lineqs_for_plain_input(self):
        np.testing.assert_allclose(
            ip.IntLinIncR2(SQUARE_A, SQUARE_B, show=False),
            ip.lineqs(SQUARE_A, SQUARE_B, show=False),
            atol=1e-12,
        )

    def test_intlinincr3_matches_lineqs3d_for_plain_input(self):
        plain_lineqs_result = ip.lineqs3D(CUBE_A, CUBE_B, show=False)
        delegated_result = ip.IntLinIncR3(CUBE_A, CUBE_B, show=False)

        self.assertEqual(len(delegated_result), len(plain_lineqs_result))
        for actual, expected in zip(delegated_result, plain_lineqs_result):
            np.testing.assert_allclose(actual, expected, atol=1e-12)


class IntervalGeometryApiCharacterization(unittest.TestCase):
    def setUp(self):
        plt.close("all")
        self.addCleanup(plt.close, "all")

    def test_intlinincr2_shary_united(self):
        a, b = ip.Shary_system(2)
        vertices = ip.IntLinIncR2(a, b, show=False, consistency="uni")

        self.assertEqual(len(vertices), 4)
        for actual, expected in zip(vertices, SHARY_UNI_VERTICES):
            np.testing.assert_allclose(actual, expected, atol=1e-12)

    def test_intlinincr2_shary_tolerable(self):
        a, b = ip.Shary_system(2)
        vertices = ip.IntLinIncR2(a, b, show=False, consistency="tol")

        self.assertEqual(len(vertices), 4)
        for actual, expected in zip(vertices, SHARY_TOL_VERTICES):
            np.testing.assert_allclose(actual, expected, atol=1e-12)

    def test_intlinincr3_shary_structure(self):
        a, b = ip.Shary_system(3)
        vertices = ip.IntLinIncR3(a, b, show=False, consistency="uni")

        self.assertEqual(len(vertices), 8)
        for orthant in vertices:
            self.assertEqual(len(orthant), 6)
            for polygon in orthant:
                self.assertEqual(polygon.shape, (5, 3))
                np.testing.assert_allclose(polygon[0], polygon[-1], atol=1e-12)
                self.assertTrue(np.all(polygon >= -1.0 - 1e-12))
                self.assertTrue(np.all(polygon <= 1.0 + 1e-12))


class GeometryLayerCharacterization(unittest.TestCase):
    def test_legacy_helpers_are_reexported_from_geometry(self):
        self.assertIs(bi.BoundaryIntervals, geometry.BoundaryIntervals)
        self.assertIs(bi.ParticularPoints, geometry.ParticularPoints)
        self.assertIs(bi.Intervals2Path, geometry.Intervals2Path)
        self.assertIs(bi.ChangeVariable, geometry.ChangeVariable)

    def test_geometry_module_has_no_plotting_imports(self):
        source = Path(geometry.__file__).read_text()

        self.assertNotIn('matplotlib', source)
        self.assertNotIn('Poly3DCollection', source)
        self.assertNotIn('plt.', source)

    def test_lineqs_geometry_matches_public_wrapper(self):
        raw = geometry.lineqs_geometry(SQUARE_A, SQUARE_B)
        public = ip.lineqs(SQUARE_A, SQUARE_B, show=False)

        self.assertEqual(raw.shape, (5, 2))
        np.testing.assert_allclose(raw[:-1], public, atol=1e-12)

    def test_lineqs3d_geometry_matches_public_wrapper(self):
        result = geometry.lineqs3d_geometry(CUBE_A, CUBE_B)
        public = ip.lineqs3D(CUBE_A, CUBE_B, show=False)

        self.assertEqual(result.n, len(CUBE_A))
        self.assertEqual(len(result.vertices), len(public))
        for actual, expected in zip(result.vertices, public):
            np.testing.assert_allclose(actual, expected, atol=1e-12)

    def test_interval_geometry_matches_public_wrapper(self):
        a, b = ip.Shary_system(2)

        built = geometry.intlinincr2_geometry(a, b, consistency='uni')
        public = ip.IntLinIncR2(a, b, show=False, consistency='uni')

        self.assertEqual(len(built), len(public))
        for actual, expected in zip(built, public):
            np.testing.assert_allclose(actual, expected, atol=1e-12)


class VizLayerCharacterization(unittest.TestCase):
    def setUp(self):
        plt.close("all")
        self.addCleanup(plt.close, "all")

    def _run_fresh(self, code):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [sys.executable, "-c", code],
                cwd=cwd,
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_iplot_implementation_lives_in_viz(self):
        self.assertIs(viz.IPlot, ip.IPlot)
        self.assertIs(viz.IPlot, kernel_visualization.IPlot)

    def test_viz_exposes_public_plotters(self):
        for name in (
            "plot_lineqs",
            "plot_intlinincr2",
            "plot_lineqs3d",
            "plot_intlinincr3",
        ):
            self.assertTrue(callable(getattr(viz, name)))

    def test_boundary_intervals_has_no_plotting_code(self):
        source = Path(bi.__file__).read_text()

        self.assertNotIn('matplotlib', source)
        self.assertNotIn('plt.', source)
        self.assertNotIn('Poly3DCollection', source)
        self.assertIn('_legacy_plotter("plot_lineqs"', source)
        self.assertIn('_legacy_plotter("plot_intlinincr2"', source)
        self.assertIn('_legacy_plotter("plot_lineqs3d"', source)
        self.assertIn('_legacy_plotter("plot_intlinincr3"', source)

    def test_plot_lineqs_creates_one_figure(self):
        raw = geometry.lineqs_geometry(SQUARE_A, SQUARE_B)
        before = set(plt.get_fignums())

        figure = viz.plot_lineqs(raw)

        self.assertIsInstance(figure, matplotlib.figure.Figure)
        self.assertEqual(len(set(plt.get_fignums()) - before), 1)

    def test_plot_lineqs3d_creates_one_figure(self):
        result = geometry.lineqs3d_geometry(CUBE_A, CUBE_B)
        before = set(plt.get_fignums())

        figure = viz.plot_lineqs3d(result.vertices, n=result.n)

        self.assertIsInstance(figure, matplotlib.figure.Figure)
        self.assertEqual(len(set(plt.get_fignums()) - before), 1)

    def test_plot_intlinincr3_creates_one_figure(self):
        a, b = ip.Shary_system(3)
        result = geometry.intlinincr3_geometry(a, b)
        before = set(plt.get_fignums())

        figure = viz.plot_intlinincr3(
            result.vertices, n=a.shape[0], extrema=result.extrema)

        self.assertIsInstance(figure, matplotlib.figure.Figure)
        self.assertEqual(len(set(plt.get_fignums()) - before), 1)

    def test_import_intvalpy_does_not_import_matplotlib(self):
        self._run_fresh(
            "import sys, intvalpy; assert 'matplotlib' not in sys.modules")

    def test_geometry_only_call_does_not_import_matplotlib(self):
        code = (
            "import sys, intvalpy as ip\n"
            "ip.lineqs([[1.0, 0.0], [0.0, 1.0]], [0.0, 0.0], show=False)\n"
            "assert 'matplotlib' not in sys.modules"
        )
        self._run_fresh(code)

    def test_explicit_viz_import_loads_matplotlib(self):
        self._run_fresh(
            "import sys, intvalpy.viz; assert 'matplotlib' in sys.modules")

    def test_top_level_iplot_loads_matplotlib_lazily(self):
        code = (
            "import sys, intvalpy as ip\n"
            "assert 'matplotlib' not in sys.modules\n"
            "_ = ip.IPlot\n"
            "assert 'matplotlib' in sys.modules"
        )
        self._run_fresh(code)

    def test_core_import_survives_missing_matplotlib(self):
        code = (
            "import sys\n"
            "class BlockMatplotlib:\n"
            "    def find_spec(self, fullname, path=None, target=None):\n"
            "        if fullname == 'matplotlib' or "
            "fullname.startswith('matplotlib.'):\n"
            "            raise ImportError('matplotlib blocked')\n"
            "sys.meta_path.insert(0, BlockMatplotlib())\n"
            "import intvalpy\n"
            "assert 'matplotlib' not in sys.modules"
        )
        self._run_fresh(code)

    def test_matplotlib_is_optional_in_metadata(self):
        requires = metadata("intvalpy").get_all("Requires-Dist") or []

        self.assertFalse(any(
            req.startswith("matplotlib") and "extra ==" not in req
            for req in requires
        ))
        self.assertTrue(any(
            req.startswith("matplotlib") and "extra ==" in req
            for req in requires
        ))


class IPlotCharacterization(unittest.TestCase):
    def setUp(self):
        plt.close("all")
        self.addCleanup(plt.close, "all")

    def test_iplot_is_lazy_top_level_alias(self):
        self.assertIs(ip.IPlot, viz.IPlot)
        self.assertFalse(hasattr(ip.kernel, "IPlot"))

    def test_iplot_default_figsize(self):
        plot = ip.IPlot()

        self.assertEqual(plot.figsize, (8, 8))

    def test_iplot_subplots(self):
        figure, axes = ip.IPlot(figsize=(4, 3)).subplots(nrows=2, ncols=1)

        self.assertIsInstance(figure, matplotlib.figure.Figure)
        self.assertEqual(len(axes), 2)
        np.testing.assert_allclose(figure.get_size_inches(), [4.0, 3.0])


class DocumentationExamplesCharacterization(unittest.TestCase):
    ROOT = Path(__file__).resolve().parents[1]
    LEGACY_PLOT_CALL = re.compile(
        r"ip\.(lineqs|lineqs3D|IntLinIncR2|IntLinIncR3)\(([^\n]*)\)")

    def read(self, relative_path):
        return (self.ROOT / relative_path).read_text(encoding="utf-8")

    def notebook_code(self, relative_path):
        notebook = json.loads(self.read(relative_path))
        return "\n".join(
            "".join(cell["source"])
            for cell in notebook["cells"]
            if cell["cell_type"] == "code"
        )

    def assert_no_legacy_plotting(self, text):
        for match in self.LEGACY_PLOT_CALL.finditer(text):
            self.assertIn("show=False", match.group(2), match.group(0))

    def test_install_docs_describe_viz_extra(self):
        readme = self.read("README.md")
        install = self.read("doc/src/install.rst")

        self.assertIn('pip install "intvalpy[viz]"', readme)
        self.assertIn('pip install "intvalpy[viz]"', install)

    def test_docs_use_viz_entry_points(self):
        general = self.read("doc/src/general.rst")
        linear = self.read("doc/src/linear.rst")

        self.assertIn("import intvalpy.viz as viz", general)
        self.assertIn("plot.scatter(x, y)", general)
        self.assertNotIn("scatter_plot(", general)

        self.assertIn("import intvalpy.viz as viz", linear)
        for call in (
            "viz.IPlot(",
            "viz.plot_lineqs(",
            "viz.plot_lineqs3d(",
            "viz.plot_intlinincr3(",
        ):
            self.assertIn(call, linear)
        self.assertNotIn("ip.IPlot(", linear)
        self.assert_no_legacy_plotting(linear)

    def test_readme_uses_viz_iplot(self):
        readme = self.read("README.md")

        self.assertIn("import intvalpy.viz as viz", readme)
        self.assertIn("iplt = viz.IPlot(", readme)
        self.assertNotIn("ip.IPlot(", readme)
        self.assert_no_legacy_plotting(readme)

    def test_notebooks_use_viz_plotters(self):
        for name in ("example.ipynb", "visualization.ipynb"):
            code = self.notebook_code(f"examples/{name}")

            self.assertIn("import intvalpy.viz as viz", code, name)
            self.assertIn("viz.plot_", code, name)
            self.assertNotIn("ip.IPlot(", code, name)
            self.assert_no_legacy_plotting(code)


if __name__ == "__main__":
    unittest.main()
