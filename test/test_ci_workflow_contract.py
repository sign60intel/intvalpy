"""Contract tests for the CI workflow that runs both required test suites."""

import os
import unittest
from pathlib import Path


class CIWorkflowContractTests(unittest.TestCase):
    """Keep the ITF1788 job from being silently dropped from CI."""

    @classmethod
    def setUpClass(cls):
        workspace = os.environ.get('GITHUB_WORKSPACE')
        candidates = []
        if workspace:
            candidates.append(Path(workspace) / '.github' / 'workflows' / 'tests.yml')
        candidates.append(
            Path(__file__).resolve().parents[1] / '.github' / 'workflows' / 'tests.yml'
        )
        cls.workflow_path = next((path for path in candidates if path.is_file()), None)
        if cls.workflow_path is None:
            raise unittest.SkipTest('CI workflow file is not available in this checkout')
        cls.workflow_text = cls.workflow_path.read_text(encoding='utf-8')

    def test_workflow_file_is_not_empty(self):
        self.assertTrue(self.workflow_text.strip())

    def test_workflow_runs_on_push_pull_request_and_dispatch(self):
        for trigger in ('push:', 'pull_request:', 'workflow_dispatch:'):
            with self.subTest(trigger=trigger):
                self.assertIn(trigger, self.workflow_text)
        self.assertIn('branches: [main, master]', self.workflow_text)

    def test_package_is_installed_before_discovery(self):
        self.assertIn('python -m pip install ".[viz]"', self.workflow_text)
        self.assertLess(
            self.workflow_text.index('python -m pip install'),
            self.workflow_text.index('python -m unittest discover'),
        )

    def test_core_suite_is_discovered_from_the_workspace(self):
        self.assertIn('-s "$GITHUB_WORKSPACE/test"', self.workflow_text)
        self.assertIn('-t "$GITHUB_WORKSPACE/test"', self.workflow_text)

    def test_itf1788_suite_is_discovered_from_the_workspace(self):
        self.assertIn('-s "$GITHUB_WORKSPACE/test/unittests_ITF1788"', self.workflow_text)
        self.assertIn('-t "$GITHUB_WORKSPACE/test/unittests_ITF1788"', self.workflow_text)

    def test_both_discoveries_use_the_installed_package_directory(self):
        self.assertGreaterEqual(
            self.workflow_text.count('python -m unittest discover'), 2
        )
        self.assertIn('working-directory: ${{ runner.temp }}/intvalpy-tests', self.workflow_text)
        self.assertLess(
            self.workflow_text.index('name: Run core tests'),
            self.workflow_text.index('name: Run ITF1788 conformance tests'),
        )

    def test_no_suite_step_can_be_skipped(self):
        self.assertNotIn('continue-on-error:', self.workflow_text)


if __name__ == '__main__':
    unittest.main()
