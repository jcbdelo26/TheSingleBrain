#!/usr/bin/env bash
# Registry Deduplication Guard — Layer-2 v1 Stage 2 Pre-Apply
# Built per claudex Round 2 HIGH 3 (BQ doesn't enforce uniqueness on domain_key/alias_key)
# Per /sb-closeout post-loop fix wave 2026-05-07
#
# Exits 0 on PASS (no duplicates; Stage 2 apply can proceed)
# Exits non-zero on FAIL (duplicates found; block apply + run dedup runbook)
#
# Usage: bash scripts/dedupe-registry.sh
#
# Required env vars:
#   SA_PEM_B64_1, SA_PEM_B64_2, SA_PEM_B64_3  — three-part base64-split PEM (avoids shell-length limits)
#   SA_CLIENT_EMAIL                            — service-account email (e.g. caio-meet-recordings-sa@high-bee-...)
#
# Optional env vars:
#   BQ_PROJECT       (default: high-bee-492616-f4)
#   BQ_DATASET       (default: single_brain_audit)

set -u

BQ_PROJECT="${BQ_PROJECT:-high-bee-492616-f4}"
BQ_DATASET="${BQ_DATASET:-single_brain_audit}"

# ---- Required env var sanity ----
missing=""
[[ -z "${SA_PEM_B64_1:-}" ]] && missing="${missing} SA_PEM_B64_1"
[[ -z "${SA_PEM_B64_2:-}" ]] && missing="${missing} SA_PEM_B64_2"
[[ -z "${SA_PEM_B64_3:-}" ]] && missing="${missing} SA_PEM_B64_3"
[[ -z "${SA_CLIENT_EMAIL:-}" ]] && missing="${missing} SA_CLIENT_EMAIL"
if [[ -n "${missing}" ]]; then
  echo "[FAIL] Missing required env var(s):${missing}"
  echo "       Set the SA PEM (split in 3 base64 chunks) + SA_CLIENT_EMAIL before running."
  exit 2
fi

# ---- Tooling sanity ----
for cmd in curl openssl python3; do
  if ! command -v "${cmd}" > /dev/null 2>&1; then
    if [[ "${cmd}" == "python3" ]] && command -v python > /dev/null 2>&1; then
      continue
    fi
    echo "[FAIL] Required tool '${cmd}' not on PATH."
    exit 2
  fi
done
PY="python3"
command -v python3 > /dev/null 2>&1 || PY="python"

TMPDIR_=$(mktemp -d 2>/dev/null || echo "/tmp/dedupe-$$")
mkdir -p "${TMPDIR_}"
PEM_FILE="${TMPDIR_}/sa.pem"

# ---- Reassemble PEM ----
{
  printf '%s' "${SA_PEM_B64_1}"
  printf '%s' "${SA_PEM_B64_2}"
  printf '%s' "${SA_PEM_B64_3}"
} | base64 -d > "${PEM_FILE}" 2>/dev/null || {
  echo "[FAIL] PEM base64 reassembly failed."
  exit 2
}

if ! grep -q "BEGIN PRIVATE KEY" "${PEM_FILE}" && ! grep -q "BEGIN RSA PRIVATE KEY" "${PEM_FILE}"; then
  echo "[FAIL] Reassembled PEM does not look like a private key."
  exit 2
fi

# ---- Mint JWT (RS256) ----
NOW=$(date +%s)
EXP=$((NOW + 3600))
SCOPE="https://www.googleapis.com/auth/bigquery.readonly"
AUD="https://oauth2.googleapis.com/token"

HEADER_JSON='{"alg":"RS256","typ":"JWT"}'
CLAIM_JSON=$(${PY} -c "
import json,sys
print(json.dumps({
  'iss': '${SA_CLIENT_EMAIL}',
  'scope': '${SCOPE}',
  'aud': '${AUD}',
  'iat': ${NOW},
  'exp': ${EXP}
}, separators=(',',':')))
")

b64url() { ${PY} -c "
import sys, base64
data = sys.stdin.buffer.read()
print(base64.urlsafe_b64encode(data).rstrip(b'=').decode())
"; }

H_B64=$(printf '%s' "${HEADER_JSON}" | b64url)
C_B64=$(printf '%s' "${CLAIM_JSON}" | b64url)
SIGNING_INPUT="${H_B64}.${C_B64}"

SIG=$(printf '%s' "${SIGNING_INPUT}" \
        | openssl dgst -sha256 -sign "${PEM_FILE}" -binary \
        | b64url)

JWT="${SIGNING_INPUT}.${SIG}"

# ---- Exchange JWT → access token ----
TOKEN_RESP=$(curl -sS -X POST "${AUD}" \
  --data-urlencode "grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer" \
  --data-urlencode "assertion=${JWT}")

ACCESS_TOKEN=$(echo "${TOKEN_RESP}" | ${PY} -c "
import sys, json
try:
  print(json.loads(sys.stdin.read()).get('access_token',''))
except Exception:
  print('')
")

if [[ -z "${ACCESS_TOKEN}" ]]; then
  echo "[FAIL] Token exchange failed. Response:"
  echo "${TOKEN_RESP}"
  exit 2
fi

# ---- Run BQ jobs.query ----
run_bq_query() {
  local sql="$1"
  local body
  body=$(${PY} -c "
import json
print(json.dumps({'query': '''${sql}''', 'useLegacySql': False, 'timeoutMs': 30000}))
")
  curl -sS -X POST \
    "https://bigquery.googleapis.com/bigquery/v2/projects/${BQ_PROJECT}/queries" \
    -H "Authorization: Bearer ${ACCESS_TOKEN}" \
    -H "Content-Type: application/json" \
    --data "${body}"
}

Q1="SELECT domain_key, COUNT(*) as cnt FROM \`${BQ_PROJECT}.${BQ_DATASET}.client_folder_registry\` GROUP BY domain_key HAVING cnt > 1"
Q2="SELECT alias_key, COUNT(*) as cnt FROM \`${BQ_PROJECT}.${BQ_DATASET}.domain_alias\` GROUP BY alias_key HAVING cnt > 1"

echo "==> Query 1: client_folder_registry domain_key duplicates"
R1_JSON=$(run_bq_query "${Q1}")
echo "==> Query 2: domain_alias alias_key duplicates"
R2_JSON=$(run_bq_query "${Q2}")

# ---- Parse + render ----
parse_dups() {
  local label="$1"
  local json="$2"
  ${PY} - "${label}" <<PYEOF
import sys, json
label = sys.argv[1]
raw = """${json}"""
try:
    j = json.loads(raw)
except Exception as e:
    print(f"PARSE_ERROR::{label}::{e}")
    sys.exit(0)
if 'error' in j:
    print(f"BQ_ERROR::{label}::{json.dumps(j['error'])}")
    sys.exit(0)
rows = j.get('rows', []) or []
print(f"COUNT::{label}::{len(rows)}")
for r in rows:
    cells = [c.get('v','') for c in r.get('f', [])]
    print(f"DUP::{label}::" + " | ".join(str(c) for c in cells))
PYEOF
}

OUT1=$(parse_dups "client_folder_registry.domain_key" "${R1_JSON}")
OUT2=$(parse_dups "domain_alias.alias_key" "${R2_JSON}")

echo ""
echo "================================================================"
echo "Registry Dedup Guard — Results"
echo "================================================================"
echo "${OUT1}"
echo "${OUT2}"
echo "----------------------------------------------------------------"

# Aggregate failure detection
fail=0
for line in "${OUT1}" "${OUT2}"; do
  if echo "${line}" | grep -qE "PARSE_ERROR|BQ_ERROR"; then
    fail=1
  fi
done

C1=$(echo "${OUT1}" | grep "^COUNT::" | head -1 | cut -d: -f5)
C2=$(echo "${OUT2}" | grep "^COUNT::" | head -1 | cut -d: -f5)
C1=${C1:-0}
C2=${C2:-0}

if (( fail == 1 )); then
  echo "[FAIL] BQ query error — see PARSE_ERROR / BQ_ERROR lines above."
  exit 1
fi

if (( C1 == 0 && C2 == 0 )); then
  echo ""
  echo "✅ No duplicates found in client_folder_registry (domain_key) or domain_alias (alias_key)."
  echo "Stage 2 apply can proceed."
  exit 0
fi

echo ""
echo "[FAIL] Duplicates detected:"
echo "  client_folder_registry.domain_key duplicate-groups: ${C1}"
echo "  domain_alias.alias_key duplicate-groups:           ${C2}"
echo ""
echo "Dedup runbook:"
echo "  1. Pull duplicate rows + their authoritative_at, status, drive_folder_id, run_id."
echo "  2. For each duplicate domain_key: keep the row with the LATEST authoritative_at + status='active';"
echo "     soft-delete others by setting status='superseded' (DML UPDATE — needs bigquery.dataEditor)."
echo "  3. For domain_alias dupes: keep the canonical mapping; remove others."
echo "  4. Re-run this script; gate must pass before Stage 2 apply."
echo "  5. If volume is large, escalate to Josh — manual triage required."
echo ""
echo "Stage 2 apply BLOCKED."
exit 1
