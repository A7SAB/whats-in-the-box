---
kind: topic
tags: [topic/people]
---

# Security in layers

Made for a private network or a VPN, not for the open internet. The table of risks is in [Security architecture](../../wiki/reference/security.md), the checklist in [Secure the server](../../wiki/server/security.md).

| Layer | What it does |
| --- | --- |
| Proxy | HTTPS, and only listed networks get an answer. See [Containers](../system/Containers.md) |
| Host names | Only our own names get a page. See [Address and host names](../system/Address%20and%20host%20names.md) |
| Pages | No inline code, no outside sources, form tokens. See [Nothing inline in the pages](../decisions/Nothing%20inline%20in%20the%20pages.md) |
| People | [Signing in](Signing%20in.md), [Roles and permissions](Roles%20and%20permissions.md) |
| Data | [Audit log](Audit%20log.md), database rules, locks |
| Files | [Photos and files](Photos%20and%20files.md) are made again |
| Containers | Read-only, ordinary user, no internet, no Linux capabilities |
| Libraries | Locked with hashes, scanned every week. See [Checks on GitHub](../how-to/Checks%20on%20GitHub.md) |

Accepted on purpose: shelf contents are visible without an account ([Scanning needs no account](../decisions/Scanning%20needs%20no%20account.md)), and daily backups aren't encrypted, so keep them on an encrypted disk.
