"""Portable full-review launcher and evidence verifier (Python 3 standard library)."""

import datetime
import fcntl
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import time
import uuid


class ReviewInterrupted(Exception):
    pass


def interrupt_review(signum, _frame):
    raise ReviewInterrupted(signum)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate decision field")
        result[key] = value
    return result


def stop_runtime(process):
    """Stop the entire runtime group, including children that ignore SIGTERM."""
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        process.wait()
        return
    # Do not stop cleanup when the group leader exits: its children may survive.
    time.sleep(2)
    # Reap an exited leader before signaling again. A zombie-only group can
    # reject KILL with EPERM on macOS; surviving children still need group KILL.
    process.poll()
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def run(runtime, prompt, timeout="1800"):
    if (not timeout.isascii() or not timeout.isdecimal() or len(timeout) > 5
            or not 1 <= int(timeout) <= 86400):
        print("Error: --timeout requires an integer from 1 to 86400 seconds.", file=sys.stderr)
        return 2
    timeout = int(timeout)
    lock_path = Path(".ai-ceo/full-review.lock")
    lock_path.parent.mkdir(exist_ok=True)
    # Keep the inode: deleting a lock file lets later callers lock a different
    # inode while an existing caller still holds this one.
    descriptor = os.open(lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "rb") as lock:
        if not stat.S_ISREG(os.fstat(lock.fileno()).st_mode):
            raise ValueError("full-review lock must be a regular file")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("A full review is already running for this project. No runtime started. "
                  "Wait for it to finish, inspect its result, then retry explicitly. "
                  "Do not delete .ai-ceo/full-review.lock.", file=sys.stderr)
            return 75
        return run_locked(runtime, prompt, timeout)


def run_locked(runtime, prompt, timeout):
    """Snapshot, run and verify under one project-scoped advisory lock."""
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
    process = subprocess.Popen(command, start_new_session=True)
    previous_term = signal.signal(signal.SIGTERM, interrupt_review)
    try:
        status = process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        stop_runtime(process)
        print(f"Review runtime timed out after {timeout} seconds. No completion recorded. "
              f"Inspect retained artifacts for {review_id} before retrying; "
              "retry creates a new review ID. Use --timeout SECONDS to change the deadline.",
              file=sys.stderr)
        return 124
    except (KeyboardInterrupt, ReviewInterrupted) as error:
        stop_runtime(process)
        print("Review interrupted. Inspect retained artifacts before retrying.", file=sys.stderr)
        return 128 + (error.args[0] if isinstance(error, ReviewInterrupted) else signal.SIGINT)
    finally:
        signal.signal(signal.SIGTERM, previous_term)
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
