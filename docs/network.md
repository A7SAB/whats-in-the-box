# Names instead of IP addresses

Give the server a name in your local DNS, and put that name in `.env`. People then type `inventory.lan` instead of `192.168.1.20`, and the QR labels contain the name too.

## Set it up

1. Give the server a fixed address, or a DHCP reservation.
2. In your DNS server, add an A record: `inventory.lan` to that address. On a FortiGate: Network, DNS Servers, DNS Database. If you can't see it, turn on DNS Database under System, Feature Visibility.
3. Make sure DHCP gives out that DNS server, also on the Wi-Fi that phones use.
4. In `.env`: `SITE_HOST=inventory.lan`. Then `docker compose up -d`.
5. Print the labels. The page shows which address they contain, and warns if it is an IP address.

Good endings are `.lan`, `.internal` or `.home.arpa`, or a name under a domain you own. Avoid `.local`: phones look those up in another way.

## How the labels behave

| Situation | What happens |
| --- | --- |
| Phone on the branch network | The name is looked up in your DNS, and the shelf opens |
| The server gets a new IP address | Change the DNS record. **Printed labels keep working** |
| Phone on mobile data, or a guest network without your DNS | The page can't be found. Nothing is visible from outside |
| Phone on the VPN | Works, if the VPN uses your DNS and its range is in `ALLOWED_NETWORKS` |
| You change the *name* | Old labels stop working. Print new ones |
| Someone types the IP address, without https:// | They are sent on to the name |

## When a phone says it can't find the page

- **Private DNS (Android)** and **iCloud Private Relay (iPhone)** can skip your DNS server. Set Private DNS to Off or Automatic, and turn off “Limit IP Address Tracking” for that Wi-Fi.
- Check that the phone is on the right Wi-Fi and that mobile data hasn't taken over.
- A certificate warning means that the phone doesn't trust the server yet. See the README. For visitors who only scan, a certificate from a public authority is easier: use a name under your own domain, such as `inventory.company.com`, that only exists in your local DNS, and set `TLS_MODE=files`.
