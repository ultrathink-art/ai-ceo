import datetime
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import time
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

    def launch(self, project, mode, quick=False, args=()):
        return subprocess.run([str(project / "bin/business-review")] + (["--quick"] if quick else []) + list(args),
                              cwd=project, env=dict(self.env, FIXTURE=mode), capture_output=True,
                              text=True, timeout=15)

    def test_concurrent_full_review_refused_before_runtime_starts(self):
        for runtime in ("codex", "claude"):
            with self.subTest(runtime=runtime):
                project = self.install(runtime)
                before = (project / "state/decisions.jsonl").read_bytes()
                first = subprocess.Popen([str(project / "bin/business-review")], cwd=project,
                    env=dict(self.env, FIXTURE="wait_before_write"),
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                try:
                    deadline = time.monotonic() + 5
                    while not list(project.glob("runtime-started-*")) and time.monotonic() < deadline:
                        time.sleep(0.02)
                    self.assertEqual(1, len(list(project.glob("runtime-started-*"))))
                    lock_inode = (project / ".ai-ceo/full-review.lock").stat().st_ino
                    second = self.launch(project, "success")
                    self.assertEqual(75, second.returncode, second.stdout + second.stderr)
                    self.assertIn("already running", second.stderr)
                    self.assertNotIn("Review invocation:", second.stdout)
                    self.assertEqual(before, (project / "state/decisions.jsonl").read_bytes())
                finally:
                    (project / "release-runtime").touch()
                    stdout, stderr = first.communicate(timeout=5)
                self.assertEqual(0, first.returncode, stdout + stderr)
                self.assertEqual(0, self.launch(project, "success").returncode)
                self.assertEqual(3, len((project / "state/decisions.jsonl").read_text().splitlines()))
                self.assertEqual(lock_inode, (project / ".ai-ceo/full-review.lock").stat().st_ino)

    def test_separate_projects_and_interrupt_retry(self):
        first_project = self.install("codex")
        other_project = self.install("claude")
        first = subprocess.Popen([str(first_project / "bin/business-review")], cwd=first_project,
            env=dict(self.env, FIXTURE="wait_before_write"),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 5
            while not list(first_project.glob("runtime-started-*")) and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertEqual(1, len(list(first_project.glob("runtime-started-*"))))
            self.assertEqual(0, self.launch(other_project, "success").returncode)
        finally:
            first.send_signal(signal.SIGINT)
            stdout, stderr = first.communicate(timeout=5)
        self.assertEqual(130, first.returncode, stdout + stderr)
        self.assertEqual(0, self.launch(first_project, "success").returncode)

    def test_lock_symlink_refused_without_touching_target(self):
        project = self.install("codex")
        target = project / "do-not-change"
        target.write_text("preserve")
        (project / ".ai-ceo/full-review.lock").symlink_to(target)
        result = self.launch(project, "success")
        self.assertEqual(1, result.returncode, result.stdout + result.stderr)
        self.assertNotIn("Review invocation:", result.stdout)
        self.assertEqual("preserve", target.read_text())

    def test_timeout_without_descendants_releases_lock(self):
        for runtime in ("codex", "claude"):
            project = self.install(runtime)
            result = self.launch(project, "wait_before_write", args=("--timeout", "1"))
            self.assertEqual(124, result.returncode, result.stdout + result.stderr)
            self.assertEqual(b'{"historical":true}\n', (project / "state/decisions.jsonl").read_bytes())
            self.assertEqual(0, self.launch(project, "success").returncode)

    def test_deadline_kills_descendant_and_preserves_evidence(self):
        for runtime in ("codex", "claude"):
            with self.subTest(runtime=runtime):
                project = self.install(runtime)
                started = time.monotonic()
                result = self.launch(project, "hang_with_child", args=("--timeout", "1"))
                self.assertEqual(124, result.returncode, result.stdout + result.stderr)
                self.assertLess(time.monotonic() - started, 8)
                self.assertNotIn("Review complete.", result.stdout)
                self.assertIn("timed out after 1 seconds", result.stderr)
                self.assertIn("retry creates a new review ID", result.stderr)
                self.assertTrue((project / "child-ready").exists())
                journal = (project / "state/decisions.jsonl").read_bytes()
                self.assertTrue(journal.startswith(b'{"historical":true}\n'))
                decisions = [json.loads(line) for line in journal.splitlines()]
                self.assertEqual(2, len(decisions))
                review_id = decisions[-1]["review_id"]
                self.assertTrue((project / "state/reviews" / (review_id + ".md")).exists())
                # The descendant ignores TERM and would write after five seconds.
                time.sleep(max(0, 6 - (time.monotonic() - started)))
                self.assertFalse((project / "orphan-wrote").exists())
                self.assertEqual(journal, (project / "state/decisions.jsonl").read_bytes())
                retry = self.launch(project, "success", args=("--timeout", "10"))
                self.assertEqual(0, retry.returncode, retry.stderr)
                self.assertNotEqual(review_id, json.loads((project / "state/decisions.jsonl").read_text().splitlines()[-1])["review_id"])

    def test_invalid_deadlines_never_start_runtime(self):
        for runtime in ("codex", "claude"):
            project = self.install(runtime)
            journal = (project / "state/decisions.jsonl").read_bytes()
            for value in ("0", "-1", "1.5", "nan", "inf", "86401", "9" * 100, ""):
                with self.subTest(runtime=runtime, timeout=value):
                    result = self.launch(project, "success", args=("--timeout", value))
                    self.assertEqual(2, result.returncode, result.stderr)
                    self.assertNotIn("Review invocation:", result.stdout)
                    self.assertEqual(journal, (project / "state/decisions.jsonl").read_bytes())
            for args, quick in ((("--timeout",), False), (("--timeout", "1"), True)):
                result = self.launch(project, "success", quick=quick, args=args)
                self.assertEqual(2, result.returncode, result.stderr)

    def test_termination_cleans_up_new_runtime_group(self):
        for runtime in ("codex", "claude"):
            with self.subTest(runtime=runtime):
                project = self.install(runtime)
                process = subprocess.Popen([str(project / "bin/business-review")],
                                           cwd=project, env=dict(self.env, FIXTURE="hang_with_child"),
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                deadline = time.monotonic() + 5
                while not (project / "child-ready").exists() and time.monotonic() < deadline:
                    time.sleep(0.02)
                self.assertTrue((project / "child-ready").exists())
                process.send_signal(signal.SIGTERM)
                stdout, stderr = process.communicate(timeout=5)
                self.assertEqual(143, process.returncode, stdout + stderr)
                self.assertNotIn("Review complete.", stdout)
                self.assertIn("Review interrupted", stderr)
                time.sleep(4)
                self.assertFalse((project / "orphan-wrote").exists())
                self.assertEqual(0, self.launch(project, "success").returncode)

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
            (project / "state/decisions.jsonl").write_bytes(b'{"historical":true}\n')
            self.assertEqual(0, self.launch(project, "success").returncode)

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
                self.assertEqual(0, self.launch(project, "success").returncode)
                paths = ("state/business_state.yml", "state/memory/ceo.md", "state/decisions.jsonl")
                before = {path: (project / path).read_bytes() for path in paths}
                subprocess.run([str(ROOT / "bin/setup"), "--runtime", runtime, "--yes"],
                               cwd=project, env=self.env, check=True, capture_output=True)
                self.assertEqual(before, {path: (project / path).read_bytes() for path in paths})


if __name__ == "__main__":
    unittest.main()
