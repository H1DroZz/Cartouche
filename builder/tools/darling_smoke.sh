#!/usr/bin/env bash
# Darling host smoke test (CI canaries). Every canary prints OK or FAIL;
# the script exits non-zero if any canary fails, never silently.
#
# Usage: darling_smoke.sh [--engine-root /path/to/nxnative] [--help]
#
#   --engine-root   nxnative checkout to canary-test: file(1) on the pinned
#                   dmsh_xlate / nx_extract binaries (universal x86_64+arm64
#                   expected), `darling shell dmsh_xlate --source-sha` against
#                   dm/gfx/tools/dmsh_chain.lock, `darling shell nx_extract --help`.
#                   Under Darling the Linux FS is visible at /Volumes/SystemRoot.
set -euo pipefail

ENGINE_ROOT=""
FAILURES=0

log() { printf '[darling_smoke] %s\n' "$*"; }

usage() {
    cat <<EOF
Usage: $(basename "$0") [--engine-root DIR] [--help]

  --engine-root DIR   nxnative checkout whose pinned native binaries to canary
  --help              this text
EOF
}

while [ $# -gt 0 ]; do
    case "$1" in
        --engine-root) [ $# -ge 2 ] || { printf '[darling_smoke] ERROR: --engine-root needs a value\n' >&2; exit 2; }; ENGINE_ROOT="$2"; shift 2 ;;
        --help|-h) usage; exit 0 ;;
        *) printf '[darling_smoke] ERROR: unknown argument: %s\n' "$1" >&2; usage >&2; exit 2 ;;
    esac
done

# ok <label> / fail <label> <detail>
ok()   { printf 'OK   %s\n' "$1"; }
fail() { printf 'FAIL %s: %s\n' "$1" "${2:-}"; FAILURES=$((FAILURES + 1)); }

# canary <label> <command...>: OK if the command exits 0.
canary() {
    local label="$1"; shift
    # timeout: on some kernels `darling shell` hangs on exit (dserver -111 noise); output is what counts
    if timeout 120 "$@" >/dev/null 2>&1; then ok "$label"; else fail "$label" "exit $?"; fi
}

# canary_eq <label> <expected> <command...>: OK if stdout equals expected.
canary_eq() {
    local label="$1" expected="$2"; shift 2
    local out
    if out="$(timeout 120 "$@" 2>/dev/null)" && [ "$out" = "$expected" ]; then
        ok "$label"
    else
        fail "$label" "expected '$expected', got '${out:-<none>}'"
    fi
}

log "host canaries"
canary "darling on PATH" command -v darling
canary "darling shell sw_vers" darling shell sw_vers
canary_eq "darling shell uname -m == x86_64" "x86_64" darling shell uname -m
canary "ldid present" command -v ldid
canary "ldid runs" ldid -h
canary "zstd present" command -v zstd
canary "zstd --version" zstd --version

if [ -n "$ENGINE_ROOT" ]; then
    [ -d "$ENGINE_ROOT" ] || { fail "--engine-root exists" "$ENGINE_ROOT is not a directory"; ENGINE_ROOT=""; }
fi

if [ -n "$ENGINE_ROOT" ]; then
    log "engine canaries (root: $ENGINE_ROOT)"
    XLATE="$ENGINE_ROOT/dm/gfx/tools/dmsh_xlate_bin/dmsh_xlate"
    NX="$ENGINE_ROOT/dm/tools/nx_extract_bin/nx_extract"
    LOCK="$ENGINE_ROOT/dm/gfx/tools/dmsh_chain.lock"
    # Darling sees the Linux filesystem under /Volumes/SystemRoot.
    DXLATE="/Volumes/SystemRoot$XLATE"
    DNX="/Volumes/SystemRoot$NX"

    for bin in "$XLATE" "$NX"; do
        if [ -f "$bin" ]; then
            if file "$bin" | grep -q 'x86_64' && file "$bin" | grep -q 'arm64'; then
                ok "file $bin: universal (x86_64 + arm64)"
            else
                fail "file $bin" "not universal x86_64+arm64: $(file "$bin")"
            fi
        else
            fail "file $bin" "missing"
        fi
    done

    if [ -f "$LOCK" ]; then
        expected_sha="$(awk -F'\t' '$1 == "xlate_source" {print $2}' "$LOCK")"
        if [ -n "$expected_sha" ] && [ -x "$XLATE" ]; then
            canary_eq "darling shell dmsh_xlate --source-sha == dmsh_chain.lock xlate_source" \
                "$expected_sha" darling shell "$DXLATE" --source-sha
        else
            fail "dmsh_xlate --source-sha" "lock has no xlate_source line or binary missing"
        fi
    else
        fail "dmsh_chain.lock" "missing: $LOCK"
    fi

    canary "darling shell nx_extract --help" darling shell "$DNX" --help
fi

if [ "$FAILURES" -gt 0 ]; then
    log "RESULT: FAIL ($FAILURES canary(ies) failed)"
    exit 1
fi
log "RESULT: OK (all canaries passed)"
