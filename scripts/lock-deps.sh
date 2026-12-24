#!/bin/sh
# Refresh requirements.txt from requirements.in, with hashes. Test before deploying.
set -eu
cd "$(dirname "$0")/.."
pip install --quiet pip-tools
pip-compile --upgrade --generate-hashes --strip-extras --output-file requirements.txt requirements.in
