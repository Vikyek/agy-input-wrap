#!/usr/bin/env bash
set -euo pipefail

usage() {
    cat <<'EOF'
Usage: run-tests.sh [--trigger quick|preflight|ci|all]

Unified test runner for agy-input-wrap.
EOF
}

TRIGGER="all"
while [[ $# -gt 0 ]]; do
    case "$1" in
        --trigger)
            [[ $# -ge 2 && -n "${2:-}" ]] || { echo "ERROR: --trigger requires a value." >&2; exit 2; }
            TRIGGER="$2"
            shift 2
            ;;
        --trigger=*)
            TRIGGER="${1#*=}"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "ERROR: Unknown argument '$1'." >&2
            usage >&2
            exit 2
            ;;
    esac
done

case "$TRIGGER" in
    quick|preflight|ci|all) ;;
    *) echo "ERROR: Invalid trigger '$TRIGGER'." >&2; exit 2 ;;
esac

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

echo "==> [run-tests] agy-input-wrap ($TRIGGER)"
bash -n install.sh

if [[ "$TRIGGER" == "quick" ]]; then
    pytest -q tests/test_cli.py tests/test_sequencer.py
else
    pytest -q
fi

echo "==> [run-tests] PASSED ($TRIGGER)"
