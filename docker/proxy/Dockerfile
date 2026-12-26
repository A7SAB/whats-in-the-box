# Caddy, from its own source, with the newest Go and libraries. The official image only gets those with each
# release of Caddy, so it can have known problems for weeks. Versions are in go.mod; scripts/lock-deps.sh renews them.
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
# go.sum makes Go refuse anything that was tampered with. One thing at a time, for servers with little memory.
RUN go mod download
COPY main.go ./
RUN CGO_ENABLED=0 GOMEMLIMIT=700MiB go build -p 2 -trimpath -ldflags="-s -w" -o /caddy . \
 && mkdir -p /empty

# Nothing but the program: no shell and no packages to keep patched.
FROM scratch
COPY --from=build /caddy /usr/bin/caddy
COPY --from=build /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=build /empty /config/caddy
COPY --from=build /empty /data/caddy
ENV XDG_CONFIG_HOME=/config XDG_DATA_HOME=/data PATH=/usr/bin
EXPOSE 80 443
ENTRYPOINT ["/usr/bin/caddy"]
CMD ["run", "--config", "/etc/caddy/Caddyfile", "--adapter", "caddyfile"]
