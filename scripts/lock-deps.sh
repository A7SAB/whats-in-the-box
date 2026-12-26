#!/bin/sh
# Refresh requirements.txt from requirements.in, with hashes. Test before deploying.
set -eu
cd "$(dirname "$0")/.."
pip install --quiet pip-tools
pip-compile --upgrade --generate-hashes --strip-extras --output-file requirements.txt requirements.in
# The web server: the newest Caddy 2, Go and libraries. See docker/proxy.
docker run --rm --pull always --user "$(id -u):$(id -g)" -e HOME=/tmp -e GOPATH=/tmp/go -v "$PWD/docker/proxy:/src" -w /src \
    golang:1.27-alpine sh -c 'go get go@$(go env GOVERSION | cut -c3-) && go get -u . && go mod tidy'
