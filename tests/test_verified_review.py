import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class InstalledReviewTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="ai-ceo fixtures ")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        fake = self.base / "fake-bin"
        fake.mkdir()
        for runtime in ("codex", "claude"):
            shutil.copyfile(ROOT / "tests/fake_runtime.py", fake / runtime)
            (fake / runtime).chmod(0o755)
        self.env = dict(os.environ, PATH=str(fake) + os.pathsep + os.environ["PATH"])

    def install(self, runtime):
        project = self.base / runtime
        project.mkdir()
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        subprocess.run([str(ROOT / "bin/setup"), "--runtime", runtime, "--yes"],
                       cwd=project, env=self.env, check=True, capture_output=True)
        self.assertTrue((project / "lib/ai-ceo/verified_review.py").is_file())
        (project / "state/reviews").mkdir()
        (project / "state/reviews" / (str(datetime.date.today()) + ".md")).write_text("Old review")
        (project / "state/decisions.jsonl").write_bytes(b'{"historical":true}\n')
        return project

    def launch(self, project, mode, quick=False):
        return subprocess.run([str(project / "bin/business-review")] + (["--quick"] if quick else []),
                              cwd=project, env=dict(self.env, FIXTURE=mode), capture_output=True, text=True)

    def test_negative_fixtures_both_fresh_installs(self):
        modes = ("missing", "stale", "empty_review", "wrong_header", "missing_decision",
                 "malformed", "duplicate", "duplicate_key", "mismatch", "invalid_label",
                 "missing_field", "empty_field", "wrong_type", "rewrite_history")
        for runtime in ("codex", "claude"):
            project = self.install(runtime)
            state = (project / "state/business_state.yml").read_bytes()
            for mode in modes:
                with self.subTest(runtime=runtime, mode=mode):
                    (project / "state/decisions.jsonl").write_bytes(b'{"historical":true}\n')
                    result = self.launch(project, mode)
                    self.assertEqual(1, result.returncode, result.stdout + result.stderr)
                    self.assertNotIn("Review complete.", result.stdout)
                    self.assertIn("Review verification failed:", result.stderr)
                    self.assertIn("retry creates a new review ID", result.stderr)
                    self.assertEqual(state, (project / "state/business_state.yml").read_bytes())

    def test_success_retry_quick_failure_and_reinstall(self):
        for runtime in ("codex", "claude"):
            with self.subTest(runtime=runtime):
                project = self.install(runtime)
                for _ in range(2):
                    result = self.launch(project, "success")
                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertIn("Review complete. Verified", result.stdout)
                journal = (project / "state/decisions.jsonl").read_bytes()
                decisions = [json.loads(line) for line in journal.splitlines()]
                self.assertEqual(3, len(decisions))
                self.assertNotEqual(decisions[1]["review_id"], decisions[2]["review_id"])
                self.assertEqual({"historical": True}, decisions[0])
                for mode, code, quick in (("runtime_failure", 23, False), ("success", 0, True)):
                    result = self.launch(project, mode, quick)
                    self.assertEqual(code, result.returncode)
                    self.assertNotIn("Review complete.", result.stdout)
                    self.assertEqual(journal, (project / "state/decisions.jsonl").read_bytes())
                paths = ("state/business_state.yml", "state/memory/ceo.md", "state/decisions.jsonl")
                before = {path: (project / path).read_bytes() for path in paths}
                subprocess.run([str(ROOT / "bin/setup"), "--runtime", runtime, "--yes"],
                               cwd=project, env=self.env, check=True, capture_output=True)
                self.assertEqual(before, {path: (project / path).read_bytes() for path in paths})


if __name__ == "__main__":
    unittest.main()
