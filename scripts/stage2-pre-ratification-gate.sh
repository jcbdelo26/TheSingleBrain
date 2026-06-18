#!/usr/bin/env bash
# Stage 2 Pre-Ratification Gate — Layer-2 v1 Drive Blueprint × SB Alignment
# Built per claudex Round 1 HIGH 2 + Round 2 HIGH 1 (programmatic enforcement of Stage 2 ratification gate)
# Per /sb-closeout post-loop fix wave 2026-05-07
#
# Exits 0 on PASS (Stage 2 ratification can proceed)
# Exits non-zero on FAIL (block ratification + diagnostic)
#
# Usage: bash scripts/stage2-pre-ratification-gate.sh

set -u

# ---- Resolve repo root (script may be invoked from anywhere) ----
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
REPO_ROOT="$( cd "${SCRIPT_DIR}/.." && pwd )"
cd "${REPO_ROOT}"

FILE_B="reports/here-s-a-thread-that-streamed-wreath.md"
HANDOFF_GLOB="docs/SingleBrain_Handoff_*.md"

# ---- Color / status helpers ----
PASS_TAG="[PASS]"
FAIL_TAG="[FAIL]"
WARN_TAG="[WARN]"

declare -a RESULTS=()
declare -a FAILURES=()
declare -a WARNINGS=()

record_pass() {
  RESULTS+=("${PASS_TAG} $1")
}

record_fail() {
  RESULTS+=("${FAIL_TAG} $1")
  FAILURES+=("$1 — $2")
}

record_warn() {
  RESULTS+=("${WARN_TAG} $1")
  WARNINGS+=("$1 — $2")
}

# ---------------------------------------------------------------
# Assertion class 1 — File B commit-hash + provenance
# ---------------------------------------------------------------
echo "==> [1/6] File B commit-hash check"

if [[ ! -f "${FILE_B}" ]]; then
  record_fail "File B exists" "${FILE_B} not found at expected path"
else
  BASE_COMMIT="fb598bf"
  # Walk the file's commit history; assert fb598bf is reachable AND there is at least one
  # commit on top of it that mentions claudex/R1/R2/Node 8 etc.
  HISTORY=$(git log --oneline "${FILE_B}" 2>/dev/null || true)
  if [[ -z "${HISTORY}" ]]; then
    record_fail "File B git history" "no git log entries for ${FILE_B}"
  else
    # Has fb598bf in history?
    if echo "${HISTORY}" | grep -q "${BASE_COMMIT}"; then
      record_pass "File B baseline commit ${BASE_COMMIT} reachable"
    else
      record_fail "File B baseline commit" "expected ${BASE_COMMIT} in history, not found"
    fi

    LATEST_LINE=$(echo "${HISTORY}" | head -1)
    LATEST_HASH=$(echo "${LATEST_LINE}" | awk '{print $1}')
    LATEST_MSG=$(echo "${LATEST_LINE}" | cut -d' ' -f2-)

    if [[ "${LATEST_HASH}" == "${BASE_COMMIT}"* ]]; then
      record_warn "File B latest = baseline" \
        "no post-baseline commit found; expected Subagent 1 re-amendment (claudex/R1+R2/Node 8) on top of ${BASE_COMMIT}"
    else
      # Check the latest commit message for Subagent-1-like signature
      if echo "${LATEST_MSG}" | grep -iE "claudex|R1\+R2|Node 8|topology|archive_action_audit|re-amend" > /dev/null; then
        record_pass "File B latest commit signature matches Subagent 1 re-amendment (${LATEST_HASH})"
      else
        record_warn "File B latest commit signature" \
          "latest commit (${LATEST_HASH}: ${LATEST_MSG}) does not match expected pattern (claudex|R1+R2|Node 8|topology|archive_action_audit|re-amend)"
      fi
    fi
  fi
fi

# ---------------------------------------------------------------
# Assertion class 2 — File B content grep checks
# ---------------------------------------------------------------
echo "==> [2/6] File B content grep checks"

assert_grep_min() {
  local pattern="$1"
  local min="$2"
  local label="$3"
  if [[ ! -f "${FILE_B}" ]]; then
    record_fail "grep: ${label}" "File B missing"
    return
  fi
  local cnt
  cnt=$(grep -cE "${pattern}" "${FILE_B}" 2>/dev/null || echo 0)
  # grep -c can output multiple lines on some platforms; collapse
  cnt=$(echo "${cnt}" | head -1)
  if (( cnt >= min )); then
    record_pass "grep: ${label} (${cnt} ≥ ${min})"
  else
    record_fail "grep: ${label}" "found ${cnt}, need ≥ ${min}"
  fi
}

assert_grep_min "archive_enforcement"               8 "archive_enforcement ≥ 8"
assert_grep_min "Archive-Set-Manual"                3 "Archive-Set-Manual ≥ 3"
assert_grep_min "8 ALTERs"                          2 "'8 ALTERs' ≥ 2"
assert_grep_min "path_archived_skip"                2 "path_archived_skip ≥ 2"
assert_grep_min "archive_action_audit"              3 "archive_action_audit ≥ 3"
assert_grep_min "Node 8"                            1 "Node 8 ≥ 1"
assert_grep_min "quiesce"                           2 "quiesce ≥ 2"
assert_grep_min "expected_old_drive_folder_id"      1 "expected_old_drive_folder_id ≥ 1"
assert_grep_min "run_id"                            3 "run_id ≥ 3"

# ---------------------------------------------------------------
# Assertion class 3 — Runtime topology (live WF-11 fetch)
# ---------------------------------------------------------------
echo "==> [3/6] Runtime WF-11 topology fetch"

WF11_ID="${WF11_ID:-}"   # caller may override
N8N_BASE="${N8N_BASE_URL:-https://chiefaiofficer.app.n8n.cloud}"

if [[ -z "${N8N_API_KEY:-}" ]]; then
  echo "    N8N_API_KEY env var not set."
  echo "    Set N8N_API_KEY env var for runtime topology check."
  echo "    Aborting gate (cannot verify runtime archive-skip branch upstream of Node 10)."
  exit 2
fi

if [[ -z "${WF11_ID}" ]]; then
  record_warn "WF-11 workflow ID" "WF11_ID env var not set; skipping runtime topology probe (set WF11_ID to enforce)"
else
  TMP_WF=$(mktemp 2>/dev/null || echo "/tmp/wf11-$$.json")
  HTTP_CODE=$(curl -sS -o "${TMP_WF}" -w "%{http_code}" \
      -H "X-N8N-API-KEY: ${N8N_API_KEY}" \
      -H "accept: application/json" \
      "${N8N_BASE}/api/v1/workflows/${WF11_ID}" || echo "000")

  if [[ "${HTTP_CODE}" != "200" ]]; then
    record_fail "WF-11 fetch" "HTTP ${HTTP_CODE} from ${N8N_BASE}/api/v1/workflows/${WF11_ID}"
  else
    # Minimal heuristic: parse positions of 'Files: Copy to Client Folder' (Node 10) vs any
    # node whose name suggests archive-skip. We use python if available; else python3; else fallback to grep.
    PY=""
    if command -v python3 > /dev/null 2>&1; then PY="python3"; fi
    if [[ -z "${PY}" ]] && command -v python > /dev/null 2>&1; then PY="python"; fi

    if [[ -n "${PY}" ]]; then
      RESULT=$("${PY}" - "${TMP_WF}" <<'PYEOF'
import json, sys
path = sys.argv[1]
try:
    wf = json.load(open(path, "r", encoding="utf-8"))
except Exception as e:
    print("PARSE_ERROR:" + str(e))
    sys.exit(0)

nodes = wf.get("nodes", [])
def x_of(name):
    for n in nodes:
        if n.get("name") == name:
            pos = n.get("position", [None, None])
            return pos[0] if pos else None
    return None

# Node 10 anchor
n10_x = None
n10_name = None
for cand in ("Files: Copy to Client Folder",
             "Drive: Copy to Client Folder",
             "Copy to Client Folder"):
    n10_x = x_of(cand)
    if n10_x is not None:
        n10_name = cand
        break

if n10_x is None:
    print("NO_NODE10_ANCHOR")
    sys.exit(0)

archive_candidates = []
for n in nodes:
    nm = (n.get("name") or "").lower()
    if any(tok in nm for tok in ("archive", "archived", "skip", "path_archived")):
        x = (n.get("position") or [None])[0]
        archive_candidates.append((n.get("name"), x))

upstream = [(nm, x) for (nm, x) in archive_candidates if x is not None and x < n10_x]

print("N10_NAME=" + str(n10_name))
print("N10_X=" + str(n10_x))
print("ARCHIVE_CANDIDATES=" + str(archive_candidates))
print("UPSTREAM_COUNT=" + str(len(upstream)))
PYEOF
)
      echo "${RESULT}"
      if echo "${RESULT}" | grep -q "PARSE_ERROR:"; then
        record_fail "WF-11 topology parse" "$(echo "${RESULT}" | grep PARSE_ERROR)"
      elif echo "${RESULT}" | grep -q "NO_NODE10_ANCHOR"; then
        record_fail "WF-11 topology" "could not locate 'Files: Copy to Client Folder' or known aliases"
      else
        UP=$(echo "${RESULT}" | grep "^UPSTREAM_COUNT=" | cut -d= -f2)
        if [[ -n "${UP}" ]] && (( UP >= 1 )); then
          record_pass "WF-11 archive-skip branch upstream of Node 10 (${UP} candidate node(s))"
        else
          record_fail "WF-11 archive-skip topology" "no archive/skip node found upstream (x < Node 10 x). Subagent 1's Node 8 short-circuit not yet wired."
        fi
      fi
    else
      record_warn "WF-11 topology check" "no python interpreter available; skipping structural parse (install python or python3)"
    fi
  fi
fi

# ---------------------------------------------------------------
# Assertion class 4 — Archive-skip branch reachability (separate from class 3 raw-position check)
# Already covered by class 3's UPSTREAM_COUNT; kept in summary for clarity.
# ---------------------------------------------------------------

# ---------------------------------------------------------------
# Assertion class 5 — Synthetic archived-fixture canary fire
# ---------------------------------------------------------------
echo "==> [5/6] Synthetic archived-fixture canary (MANUAL CHECK)"
record_warn "Synthetic canary fire" \
  "MANUAL: fire 1 archived-fixture in dry-run mode via n8n UI; assert zero files.copy invocations in resulting exec. Script-side automation deferred (Manual Trigger fire from API not enabled in MCP scope)."

# ---------------------------------------------------------------
# Assertion class 6 — R3 / R7 acceptance markers in handoff
# ---------------------------------------------------------------
echo "==> [6/6] Handoff R3/R7 acceptance markers"

LATEST_HANDOFF=$(ls -1t ${HANDOFF_GLOB} 2>/dev/null | head -1 || true)
if [[ -z "${LATEST_HANDOFF}" ]] || [[ ! -f "${LATEST_HANDOFF}" ]]; then
  record_fail "Handoff file" "no docs/SingleBrain_Handoff_YYYY_MM_DD.md found"
else
  has_r3=0
  has_r7=0
  if grep -iE "R3[[:space:]]*(acceptance|review|sign[- ]?off)?[^A-Za-z]*PASS" "${LATEST_HANDOFF}" > /dev/null 2>&1; then
    has_r3=1
  fi
  if grep -iE "R7[[:space:]]*(acceptance|review|sign[- ]?off)?[^A-Za-z]*PASS" "${LATEST_HANDOFF}" > /dev/null 2>&1; then
    has_r7=1
  fi

  if (( has_r3 == 1 && has_r7 == 1 )); then
    record_pass "Handoff R3 PASS + R7 PASS markers found in ${LATEST_HANDOFF}"
  else
    record_fail "R3/R7 review acceptance markers" \
      "missing in ${LATEST_HANDOFF} (R3=${has_r3}, R7=${has_r7}). Stage 2 sign-off must include both."
  fi
fi

# ---------------------------------------------------------------
# Summary
# ---------------------------------------------------------------
echo ""
echo "================================================================"
echo "Stage 2 Pre-Ratification Gate — Summary"
echo "================================================================"
for line in "${RESULTS[@]}"; do
  echo "  ${line}"
done
echo "----------------------------------------------------------------"

if (( ${#WARNINGS[@]} > 0 )); then
  echo "Warnings:"
  for w in "${WARNINGS[@]}"; do
    echo "  - ${w}"
  done
fi

if (( ${#FAILURES[@]} > 0 )); then
  echo ""
  echo "[GATE FAIL] Stage 2 ratification BLOCKED — ${#FAILURES[@]} failure(s):"
  for f in "${FAILURES[@]}"; do
    echo "  - ${f}"
  done
  exit 1
fi

echo ""
echo "[GATE PASS] Stage 2 ratification can proceed."
if (( ${#WARNINGS[@]} > 0 )); then
  echo "  (${#WARNINGS[@]} warning(s) above — review before signing off.)"
fi
exit 0
