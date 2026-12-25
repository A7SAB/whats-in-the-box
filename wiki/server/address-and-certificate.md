# Address and certificate

[Wiki](../README.md) › Run the server

People reach the inventory by a name, such as `inventory.example.com`. This page shows how to choose that name, how to make it work in your network, and how to get rid of the certificate warning on phones and computers.

## Choose a name

Each QR label contains the address of your server. If the address is a number such as `192.168.1.20`, all labels stop working on the day that the number changes. A name can be pointed at a new number in a minute.

| Name | Good to know |
| --- | --- |
| `inventory.example.com`, under a domain that you own | **The best choice.** You can also get a certificate that every phone trusts. The name only has to exist in your internal DNS |
| `inventory.lan`, `inventory.internal` or `inventory.home.arpa` | Fine without a domain. You have to install a certificate on each device |
| `inventory.local` | Don't. Phones look up names with this ending in a different way, and often don't find it |

## Let the name lead to the server

A phone asks the DNS server of your network where `inventory.example.com` is. So the name has to be there.

1. Give the server a fixed IP address, or a reservation in the DHCP server.
2. In your DNS server, add an **A record** from the name to this address.
    - **On a FortiGate:** Network, DNS Servers, DNS Database. If you don't see it, turn on *DNS Database* under System, Feature Visibility.
    - **On a small router:** look for “local DNS”, “static host” or “hostnames”.
3. Make sure that DHCP gives this DNS server to all devices, **also on the Wi-Fi that phones use**.
4. Test it from a phone or a laptop on that Wi-Fi, not only from the server.

Then tell the application, if it isn't the name from the installation: type it under **Administration**, **Settings**, **Address**. The server doesn't need a restart. The steps are in [Settings](../administration/settings.md#address).

### What happens when somebody uses the address

```mermaid
flowchart TD
  A["A phone opens<br/>https://inventory.example.com"] --> B{"Does the DNS<br/>know this name?"}
  B -- "No" --> B1["“This site can't be reached”"]
  B -- "Yes" --> C{"Is the phone in one of the<br/>ALLOWED_NETWORKS?"}
  C -- "No" --> C1["The server hangs up<br/>without an answer"]
  C -- "Yes" --> D{"Does the phone trust<br/>the certificate?"}
  D -- "No" --> D1["“Your connection<br/>isn't private”"]
  D -- "Yes" --> E{"Is it an address<br/>from the settings?"}
  E -- "No" --> E1["It is sent on to<br/>the proper address"]
  E -- "Yes" --> F["The page"]
```

If people see something else than the page, find it in this drawing, and you know where to look. [The site doesn't open](../problems/site-does-not-open.md) has the steps for each case.

### When something changes

| Change | What to do | Do the labels still work? |
| --- | --- | --- |
| The server gets another IP address | Change the A record in your DNS | Yes |
| You want another name | Add it in the DNS, then change it in the settings. Keep the old name in the DNS | Yes, all of them |
| You remove the old name from the DNS | | Only those that were printed after the change |

## Get rid of the certificate warning

The connection is always encrypted. A certificate proves that the server is really yours. The server makes one by itself, but a phone has no reason to believe it. You have two ways to change that.

| | Install a certificate on each device | Use a certificate that everybody trusts |
| --- | --- | --- |
| **Good for** | A few computers, or a network where you can install it from a central place | Many private phones, visitors |
| **You need** | A minute for each device | A domain, and a way to renew the certificate |
| **Works without internet** | Yes | Renewing needs internet |

> [!CAUTION]
> Don't tell people to click the warning away. They learn that such warnings don't matter, and will do the same when somebody really is between them and the server.

### Install the certificate on devices

Copy the certificate out of the server:

```
docker compose cp proxy:/data/caddy/pki/authorities/local/root.crt inventory-root.crt
```

This file isn't secret. Send it to the devices, by email or on a page of your intranet, and install it:

| Device | Steps |
| --- | --- |
| **Windows** | Open the file. Install Certificate, Local Machine, *Trusted Root Certification Authorities*. In an office, a Group Policy does this for all computers |
| **Mac** | Open the file. It appears in Keychain Access. Open it there, and under Trust choose *Always Trust* |
| **iPhone, iPad** | Open the file, then Settings, General, VPN & Device Management, and install it. **Then also** switch it on under General, About, Certificate Trust Settings |
| **Android** | Settings, Security, Encryption & credentials, Install a certificate, CA certificate. The names differ a little between makers |
| **Firefox on a computer** | It may use a list of its own: Settings, Privacy & Security, Certificates, View Certificates, Authorities, Import |

Close the browser completely, and open the site again. The warning is gone. The certificate is valid for about ten years.

> [!WARNING]
> Save the [server's own files](maintenance.md#save-the-servers-own-files) after this. The authority behind this certificate is in them. If you ever build the server again without them, you have to install a new certificate on every device.

### Use your own certificate

If your organisation has a certificate for the name, for example from Let's Encrypt or from an internal authority:

1. Save the certificate with its chain as `certs/site.crt`, and its key as `certs/site.key`.
2. In `.env`, set `TLS_MODE=files`.
3. Run `docker compose up -d`.
4. Open the site, and check that the browser shows no warning.

The certificate must contain the name that people type. If you use several names, it must contain all of them.

**When you renew it,** replace both files, and run `docker compose restart proxy`. Nothing reminds you, so put the date in your calendar.

## Phones that still can't find it

Some phones don't ask the DNS server of your network, even on your Wi-Fi:

- **Android:** Settings, Network, *Private DNS*. Set it to Off or Automatic.
- **iPhone:** in the details of the Wi-Fi network, turn off *Limit IP Address Tracking*. iCloud Private Relay has the same effect.
- **Mobile data:** some phones switch to it when Wi-Fi is weak. Turn it off for a moment to test.

## From outside the office

Use a VPN. Then the phone is in your network, and everything works as inside. Add the range of the VPN to `ALLOWED_NETWORKS` if it isn't a private one, and make sure that the VPN uses your DNS server. [Secure the server](security.md#access-from-outside) explains why you shouldn't open the site to the internet.
