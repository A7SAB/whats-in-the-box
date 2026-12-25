---
kind: system
tags: [system]
---

# Address and host names

People type a name, and it is printed in QR labels, so it is a setting that can change without breaking labels.

- `SITE_HOST` always works, as the way back in.
- When the address changes, the old one is added to “Other addresses that also work”.
- `ALLOWED_HOSTS` is `*` on purpose: names are in the database, so `HostMiddleware` in [core.middleware](../code/core.middleware.md) decides. An unknown name is sent on to the proper one.
- Caddy asks `/address-ok` before it makes a certificate for a name. From outside, that address answers 404.
- Use `.lan`, `.internal` or `.home.arpa`, not `.local`. More in [the network guide](../../wiki/server/address-and-certificate.md).

Code: [core.address](../code/core.address.md). Tests: [tests.test_places_and_address](../code/tests.test_places_and_address.md). New in 1.5.0.
