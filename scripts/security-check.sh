#!/bin/sh
# Tests, static analysis and vulnerability scans. Needs internet access.
# Run it before each update and at least monthly; CI runs it weekly.
set -eu
cd "$(dirname "$0")/.."
python3 -m venv .venv
. .venv/bin/activate
pip install --quiet --require-hashes -r requirements.txt
pip install --quiet ruff bandit pip-audit
ruff check .
bandit --quiet --recursive src --exclude src/tests
# Reviewed exceptions. Remove each one as soon as a fixed release exists.
# CVE-2026-137940 (Pillow 13.0.0): a crash in ImageMath with TIFF input. This application
#   never calls ImageMath and only opens JPEG, PNG and WebP. No fix released on 2026-12-24.
pip-audit --require-hashes -r requirements.txt --ignore-vuln CVE-2026-137940
if command -v docker >/dev/null; then
    failed=""
    for image in branch-inventory:1.6.1 branch-inventory-db:17 branch-inventory-proxy:2; do
        docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:latest image \
            --severity HIGH,CRITICAL --ignore-unfixed --exit-code 1 "$image" || failed="$failed $image"
    done
    if [ -n "$failed" ]; then
        echo "Serious problems with a fix available in:$failed" >&2
        exit 1
    fi
fi
echo "All checks passed."
