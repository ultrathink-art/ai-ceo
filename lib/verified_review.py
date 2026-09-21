"""Portable full-review launcher and evidence verifier (Python 3 standard library)."""

import datetime
import json
from pathlib import Path
import subprocess
import sys
import uuid


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate decision field")
        result[key] = value
    return result


def run(runtime, prompt):
    review_id = datetime.date.today().isoformat() + "-" + uuid.uuid4().hex
    review = Path("state/reviews") / (review_id + ".md")
    journal = Path("state/decisions.jsonl")
    if review.exists() or review.is_symlink() or journal.is_symlink():
        raise ValueError("evidence paths must be new review / regular journal files")
    before = journal.read_bytes() if journal.exists() else b""
    if before and not before.endswith(b"\n"):
        raise ValueError("existing state/decisions.jsonl must end with a newline; preserve and inspect it")
    prompt += (
        f" Invocation review_id: {review_id}. Save the new review to {review.as_posix()},"
        f" starting with the exact line 'Review-ID: {review_id}' followed by the full review."
        " Append exactly one JSON object on one line to state/decisions.jsonl;"
        " preserve every existing byte. Required nonempty string fields: review_id,"
        " decision (CONTINUE, CHANGE, KILL, or LAUNCH), outcome, owner, time_horizon,"
        " success_measure, stop_condition. Set review_id to this invocation ID."
        " This JSONL record is the canonical decision for launcher runs; do not append"
        " a second decision to the legacy YAML log. Preserve historical decisions."
        " Read existing state/decisions.jsonl when present before making the next decision."
    )
    print(f"Review invocation: {review_id}", flush=True)
    command = (["codex", "exec", "--sandbox", "workspace-write", "$ai-ceo " + prompt]
               if runtime == "codex" else ["claude", "--agent", "business-advisor", "--print", prompt])
    status = subprocess.run(command, check=False).returncode
    if status:
        return status if status > 0 else 128 - status
    if not review.is_file() or review.is_symlink():
        raise ValueError(f"missing fresh review: {review}")
    lines = review.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != f"Review-ID: {review_id}" or not "\n".join(lines[1:]).strip():
        raise ValueError("review must contain its exact Review-ID header and nonempty body")
    if not journal.is_file() or journal.is_symlink():
        raise ValueError("missing state/decisions.jsonl decision")
    after = journal.read_bytes()
    if not after.startswith(before):
        raise ValueError("historical decision bytes changed; inspect and preserve history")
    if not after.endswith(b"\n"):
        raise ValueError("new JSONL decision must end with a newline")
    added = after[len(before):].decode("utf-8").splitlines()
    if len(added) != 1:
        raise ValueError("expected exactly one newly appended JSONL decision")
    decision = json.loads(added[0], object_pairs_hook=unique_object)
    fields = ("review_id", "decision", "outcome", "owner", "time_horizon", "success_measure", "stop_condition")
    if not isinstance(decision, dict) or any(
        not isinstance(decision.get(field), str) or not decision[field].strip() for field in fields
    ):
        raise ValueError("decision requires nonempty strings: " + ", ".join(fields))
    if decision["review_id"] != review_id:
        raise ValueError("decision review_id does not match this invocation")
    if decision["decision"] not in ("CONTINUE", "CHANGE", "KILL", "LAUNCH"):
        raise ValueError("decision must be CONTINUE, CHANGE, KILL, or LAUNCH")
    print(f"Review complete. Verified review and decision: {review}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run(*sys.argv[1:]))
    except (OSError, ValueError) as error:
        print(f"Review verification failed: {error}. No completion recorded. "
              "Inspect retained artifacts; retry creates a new review ID.", file=sys.stderr)
        sys.exit(1)
