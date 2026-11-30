#!/usr/bin/env python3
"""Synthetic runtime: never invokes a model or reads business data."""
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

mode = os.environ.get("FIXTURE", "success")
if mode == "runtime_failure":
    sys.exit(23)
prompt = sys.argv[-1]
if "Run a quick" in prompt or mode == "missing":
    sys.exit(0)
review_id = re.search(r"Invocation review_id: ([\w-]+)", prompt)[1]
if mode == "wait_before_write":
    Path("runtime-started-" + review_id).touch()
    while not Path("release-runtime").exists():
        time.sleep(0.02)
review = Path("state/reviews") / (review_id + ".md")
if mode == "stale":
    sys.exit(0)
header = "wrong" if mode == "wrong_header" else review_id
body = "" if mode == "empty_review" else "\nSynthetic full review evidence."
review.write_text(f"Review-ID: {header}{body}")
if mode == "missing_decision":
    sys.exit(0)
decision = dict(review_id=review_id, decision="CONTINUE", outcome="Measure demand",
                owner="Founder", time_horizon="Tomorrow", success_measure="One interview",
                stop_condition="Revisit tomorrow")
if mode == "mismatch":
    decision["review_id"] = "old-invocation"
if mode == "invalid_label":
    decision["decision"] = "MAYBE"
if mode == "missing_field":
    del decision["owner"]
if mode == "empty_field":
    decision["owner"] = "   "
if mode == "wrong_type":
    decision["owner"] = ["Founder"]
record = json.dumps(decision)
if mode == "malformed":
    record = "{invalid"
if mode == "duplicate_key":
    record = record[:-1] + ', "owner": "Another"}'
if mode == "duplicate":
    record += "\n" + record
with Path("state/decisions.jsonl").open("w" if mode == "rewrite_history" else "a") as stream:
    stream.write(record + "\n")
if mode == "hang_with_child":
    child = subprocess.Popen([sys.executable, "-c", (
        "import pathlib, signal, time; "
        "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
        "pathlib.Path('child-ready').touch(); "
        "time.sleep(5); pathlib.Path('orphan-wrote').touch(); time.sleep(60)"
    )])
    Path("runtime-pids").write_text(f"{os.getpid()} {child.pid}")
    # Exit on TERM, leaving the child alive unless cleanup targets the group.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    time.sleep(60)
