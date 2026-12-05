#!/usr/bin/env bash
# Self-check for the mastery plugin. Run from anywhere; it cds to the repo root.
#
#   bash plugins/mastery/scripts/selfcheck.sh [--with-scaffold]
#
# Each step prints "ok   <step>" or "FAIL <step>" (or "skip <step>: <why>" when
# an optional tool is missing). Exit status is non-zero if any step failed.
# --with-scaffold also runs the new-project scaffold test (needs network).

set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)"
cd "$ROOT" || exit 1

WITH_SCAFFOLD=0
for arg in "$@"; do
  case "$arg" in
    --with-scaffold) WITH_SCAFFOLD=1 ;;
    -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
    *) echo "unknown flag: $arg" >&2; exit 2 ;;
  esac
done

FAILED=0
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# run <label> <command...>: capture output, print ok/FAIL, dump output on FAIL.
run() {
  local label="$1"; shift
  local out="$TMP/out.txt"
  if "$@" >"$out" 2>&1; then
    echo "ok   $label"
  else
    echo "FAIL $label"
    sed 's/^/     | /' "$out"
    FAILED=1
  fi
}

skip() { echo "skip $1: $2"; }

# 1. Unit tests
run "guard hook tests" python3 plugins/mastery/scripts/test_guard_bash.py
run "lint hook tests" python3 plugins/mastery/scripts/test_lint_after_edit.py
run "check_updates tests" python3 plugins/mastery/skills/claude-updates/scripts/test_check_updates.py
run "render_digest injection tests" python3 plugins/mastery/skills/claude-updates/scripts/test_render_digest.py

# 2. Python lint and format
if command -v ruff >/dev/null 2>&1; then
  run "ruff check plugins/mastery" ruff check plugins/mastery
  run "ruff format --check plugins/mastery" ruff format --check plugins/mastery
else
  skip "ruff" "ruff not installed (pip install ruff)"
fi

# 3. Plugin and marketplace manifests
if command -v claude >/dev/null 2>&1; then
  run "claude plugin validate plugins/mastery --strict" claude plugin validate plugins/mastery --strict
  run "claude plugin validate . --strict" claude plugin validate . --strict
else
  skip "claude plugin validate" "claude CLI not on PATH"
fi

# 4. Workflow syntax: wrap each body the way the runtime does, then node --check.
check_workflow() {
  local src="$1"
  local wrapped="$TMP/$(basename "$src" .js).mjs"
  {
    printf '%s\n' 'const args=undefined,budget={},log=()=>{},phase=()=>{},agent=async()=>({}),parallel=async()=>[],pipeline=async()=>[],workflow=async()=>({}); (async()=>{'
    # Drop the `export const meta = { ... }` block (up to its closing `}` at column 0).
    awk '
      skip && /^}/ { skip = 0; next }
      /^export const meta[[:space:]]*=[[:space:]]*\{/ { skip = 1; next }
      !skip
    ' "$src"
    printf '%s\n' '})'
  } >"$wrapped"
  node --check "$wrapped"
}
if command -v node >/dev/null 2>&1; then
  shopt -s nullglob
  for wf in plugins/mastery/workflows/*.js; do
    run "workflow syntax $(basename "$wf")" check_workflow "$wf"
  done
  shopt -u nullglob
else
  skip "workflow syntax" "node not on PATH"
fi

# 4b. Bootstrap script parses; workflow templates match the repo's live copies.
run "bootstrap.sh syntax" bash -n plugins/mastery/scripts/bootstrap.sh
for wf in claude.yml claude-code-review.yml; do
  run "template $wf matches .github/workflows" cmp -s "plugins/mastery/templates/github/$wf" ".github/workflows/$wf"
done

# 5. JSON files parse
for json in \
  .claude/settings.json \
  plugins/mastery/hooks/hooks.json \
  plugins/mastery/.claude-plugin/plugin.json \
  .claude-plugin/marketplace.json; do
  # .claude/settings.json is optional: the standalone plugin repo has none.
  if [ "$json" = .claude/settings.json ] && [ ! -f "$json" ]; then continue; fi
  run "json $json" python3 -c 'import json, sys; json.load(open(sys.argv[1]))' "$json"
done

# 6. Frontmatter sanity: starts with --- and has a name: line.
check_frontmatter() {
  local f="$1"
  [ "$(head -n 1 "$f")" = "---" ] || { echo "$f: first line is not ---"; return 1; }
  awk 'NR==1{next} /^---$/{exit} /^name:[[:space:]]*[^[:space:]]/{found=1} END{exit !found}' "$f" \
    || { echo "$f: no name: line in frontmatter"; return 1; }
}
for md in plugins/mastery/skills/*/SKILL.md plugins/mastery/agents/*.md; do
  run "frontmatter $md" check_frontmatter "$md"
done

# 7. Optional: scaffold end-to-end (needs network)
if [ "$WITH_SCAFFOLD" = 1 ]; then
  run "scaffold test" bash plugins/mastery/skills/new-project/scripts/test_scaffold.sh
fi

if [ "$FAILED" = 0 ]; then
  echo "selfcheck: all green"
else
  echo "selfcheck: FAILED" >&2
fi
exit "$FAILED"
