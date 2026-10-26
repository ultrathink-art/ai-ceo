#!/usr/bin/env bash

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEST_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/ai-ceo-v150.XXXXXX")"
FAKE_BIN="$TEST_ROOT/fake-bin"
PASS_COUNT=0

cleanup() {
  rm -rf "$TEST_ROOT"
}
trap cleanup EXIT

pass() {
  PASS_COUNT=$((PASS_COUNT + 1))
}

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

assert_file() {
  [ -f "$1" ] || fail "expected file: $1"
  pass
}

assert_no_file() {
  [ ! -e "$1" ] || fail "expected path to be absent: $1"
  pass
}

assert_contains() {
  local file="$1"
  local expected="$2"
  grep -Fq -- "$expected" "$file" || fail "$file missing: $expected"
  pass
}

assert_line() {
  local file="$1"
  local expected="$2"
  grep -Fxq -- "$expected" "$file" || fail "$file missing exact line: $expected"
  pass
}

assert_equals() {
  local expected="$1"
  local actual="$2"
  [ "$expected" = "$actual" ] || fail "expected '$expected', got '$actual'"
  pass
}

new_git_repo() {
  local path="$1"
  mkdir -p "$path"
  git -C "$path" init -q
}

mkdir -p "$FAKE_BIN"
cat > "$FAKE_BIN/codex" <<'CODEX'
#!/usr/bin/env bash
printf '%s\n' "$@" > "${AI_CEO_TEST_CAPTURE:?}"
CODEX
cat > "$FAKE_BIN/claude" <<'CLAUDE'
#!/usr/bin/env bash
printf '%s\n' "$@" > "${AI_CEO_TEST_CAPTURE:?}"
CLAUDE
chmod +x "$FAKE_BIN/codex" "$FAKE_BIN/claude"

# Syntax and canonical-copy drift.
bash -n "$REPO_ROOT/bin/setup"
bash -n "$REPO_ROOT/bin/business-review"
bash -n "$REPO_ROOT/tests/test_release.sh"
pass
cmp -s "$REPO_ROOT/claude-agents/business-advisor.md" \
  "$REPO_ROOT/.claude/agents/business-advisor.md" || fail "Claude agent copies drifted"
pass

# Content invariants shared by both runtimes and release docs.
for advisor in \
  "$REPO_ROOT/SKILL.md" \
  "$REPO_ROOT/claude-agents/business-advisor.md" \
  "$REPO_ROOT/.claude/agents/business-advisor.md"; do
  assert_contains "$advisor" "Evidence Status"
  assert_contains "$advisor" "CONTINUE"
  assert_contains "$advisor" "CHANGE"
  assert_contains "$advisor" "KILL"
  assert_contains "$advisor" "LAUNCH"
  assert_contains "$advisor" "Outcome:"
  assert_contains "$advisor" "Owner:"
  assert_contains "$advisor" "Time horizon:"
  assert_contains "$advisor" "Success measure:"
  assert_contains "$advisor" "Stop condition:"
done
assert_contains "$REPO_ROOT/references/review_checklist.md" "availability"
assert_contains "$REPO_ROOT/references/review_checklist.md" "freshness"
assert_contains "$REPO_ROOT/references/review_checklist.md" "exactly one"
assert_contains "$REPO_ROOT/references/decision_framework.md" "all six fields"
assert_contains "$REPO_ROOT/state/business_state.yml.template" "revenue_monthly: null"
assert_contains "$REPO_ROOT/state/business_state.yml.template" "availability:"
assert_contains "$REPO_ROOT/state/business_state.yml.template" "stop_condition:"
assert_contains "$REPO_ROOT/README.md" "Version 1.5.0"
assert_contains "$REPO_ROOT/CHANGELOG.md" "## [1.5.0] — 2026-10-26"
if grep -Eq '^(  )?(revenue_monthly|users_total|traffic_weekly): 0$' \
  "$REPO_ROOT/state/business_state.yml.template"; then
  fail "state template uses zero as an unavailable metric placeholder"
fi
pass

# Explicit Codex clean install and launcher branch.
CODEX_PROJECT="$TEST_ROOT/codex-project"
CODEX_CAPTURE="$TEST_ROOT/codex.args"
new_git_repo "$CODEX_PROJECT"
(
  cd "$CODEX_PROJECT"
  PATH="$FAKE_BIN:$PATH" "$REPO_ROOT/bin/setup" --runtime codex --yes >/dev/null
)
assert_equals "codex" "$(tr -d '\r\n' < "$CODEX_PROJECT/.ai-ceo/runtime")"
assert_file "$CODEX_PROJECT/.agents/skills/ai-ceo/SKILL.md"
for reference in "$REPO_ROOT"/references/*.md; do
  assert_file "$CODEX_PROJECT/.agents/skills/ai-ceo/references/$(basename "$reference")"
done
assert_file "$CODEX_PROJECT/.agents/skills/ai-ceo/assets/business_state.yml.template"
assert_file "$CODEX_PROJECT/.agents/skills/ai-ceo/assets/ceo.md.template"
assert_file "$CODEX_PROJECT/state/business_state.yml"
assert_file "$CODEX_PROJECT/state/memory/ceo.md"
assert_file "$CODEX_PROJECT/AGENTS.md"
assert_contains "$CODEX_PROJECT/AGENTS.md" "## Business Context"
assert_no_file "$CODEX_PROJECT/.claude/agents/business-advisor.md"
[ -x "$CODEX_PROJECT/bin/business-review" ] || fail "Codex launcher is not executable"
pass

(
  cd "$CODEX_PROJECT"
  AI_CEO_TEST_CAPTURE="$CODEX_CAPTURE" PATH="$FAKE_BIN:$PATH" \
    "$CODEX_PROJECT/bin/business-review" --quick >/dev/null
)
assert_line "$CODEX_CAPTURE" "exec"
assert_line "$CODEX_CAPTURE" "--sandbox"
assert_line "$CODEX_CAPTURE" "workspace-write"
assert_contains "$CODEX_CAPTURE" '$ai-ceo Run a quick business check-in.'

(
  cd "$CODEX_PROJECT"
  AI_CEO_TEST_CAPTURE="$CODEX_CAPTURE" PATH="$FAKE_BIN:$PATH" \
    "$CODEX_PROJECT/bin/business-review" >/dev/null 2>&1 && fail "accepted missing evidence"
  :
)
assert_contains "$CODEX_CAPTURE" '$ai-ceo Run a full business review.'
assert_contains "$CODEX_CAPTURE" "exactly one CONTINUE, CHANGE, KILL, or LAUNCH decision"
assert_contains "$CODEX_CAPTURE" "do not treat unavailable data as zero"

# Explicit Claude clean install and launcher branch.
CLAUDE_PROJECT="$TEST_ROOT/claude-project"
CLAUDE_CAPTURE="$TEST_ROOT/claude.args"
new_git_repo "$CLAUDE_PROJECT"
(
  cd "$CLAUDE_PROJECT"
  PATH="$FAKE_BIN:$PATH" "$REPO_ROOT/bin/setup" --runtime claude --yes >/dev/null
)
assert_equals "claude" "$(tr -d '\r\n' < "$CLAUDE_PROJECT/.ai-ceo/runtime")"
assert_file "$CLAUDE_PROJECT/.claude/agents/business-advisor.md"
cmp -s "$REPO_ROOT/claude-agents/business-advisor.md" \
  "$CLAUDE_PROJECT/.claude/agents/business-advisor.md" || fail "installed Claude agent differs"
pass
assert_file "$CLAUDE_PROJECT/CLAUDE.md"
assert_contains "$CLAUDE_PROJECT/CLAUDE.md" "## Business Context"
assert_no_file "$CLAUDE_PROJECT/.agents/skills/ai-ceo/SKILL.md"

(
  cd "$CLAUDE_PROJECT"
  AI_CEO_TEST_CAPTURE="$CLAUDE_CAPTURE" PATH="$FAKE_BIN:$PATH" \
    "$CLAUDE_PROJECT/bin/business-review" >/dev/null 2>&1 && fail "accepted missing evidence"
  :
)
assert_line "$CLAUDE_CAPTURE" "--agent"
assert_line "$CLAUDE_CAPTURE" "business-advisor"
assert_line "$CLAUDE_CAPTURE" "--print"
assert_contains "$CLAUDE_CAPTURE" "Run a full business review."
if grep -Fq '$ai-ceo' "$CLAUDE_CAPTURE"; then
  fail "Claude launcher received Codex skill syntax"
fi
pass

# Auto is deterministic: an existing config wins; otherwise Codex wins when both
# executables are available. Invalid runtime values fail before mutation.
AUTO_PROJECT="$TEST_ROOT/auto-project"
new_git_repo "$AUTO_PROJECT"
(
  cd "$AUTO_PROJECT"
  PATH="$FAKE_BIN:$PATH" "$REPO_ROOT/bin/setup" --runtime auto --yes >/dev/null
)
assert_equals "codex" "$(tr -d '\r\n' < "$AUTO_PROJECT/.ai-ceo/runtime")"
if (
  cd "$AUTO_PROJECT"
  PATH="$FAKE_BIN:$PATH" "$REPO_ROOT/bin/setup" --runtime invalid --yes >/dev/null 2>&1
); then
  fail "setup accepted an invalid runtime"
fi
pass

echo "PASS: $PASS_COUNT assertions"
