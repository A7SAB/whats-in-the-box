// The web server in front of the application: Caddy with its usual modules, built here so that it always has
// the newest Go and libraries. See the Dockerfile.
package main

import (
	caddycmd "github.com/caddyserver/caddy/v2/cmd"

	_ "github.com/caddyserver/caddy/v2/modules/standard"
)

func main() {
	caddycmd.Main()
}
