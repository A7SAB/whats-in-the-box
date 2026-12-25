# The site doesn't open, or gives a warning

[Wiki](../README.md) › Troubleshooting

The way from your phone to the inventory has several stations. What you see on the screen tells you at which one it stops.

| What you see | Where it stops | Go to |
| --- | --- | --- |
| “This site can't be reached”, “Server not found” | Your network, or the name | [The site can't be found](#the-site-cant-be-found) |
| “The connection was reset”, “didn't send any data” | The server doesn't allow your network | [The server hangs up](#the-server-hangs-up) |
| “Your connection isn't private”, a red padlock | The certificate | [A warning about the connection](#a-warning-about-the-connection) |
| “502 Bad Gateway”, or an empty white page | The application behind the proxy | [The server answers, but the application doesn't](#the-server-answers-but-the-application-doesnt) |

First ask a colleague: does it work for them? If yes, the cause is your device. If no, it is the server or the network, so tell your administrator.

## The site can't be found

The inventory lives in the network of your organisation, and can't be reached from anywhere else.

1. **Check the Wi-Fi.** You need the one of the organisation, not the one for guests.
2. **Turn off mobile data** for a moment. Some phones use it as soon as the Wi-Fi is weak, without telling you.
3. **Not in the office?** Turn on the VPN.
4. **On Android,** open Settings, Network, *Private DNS*, and choose Off or Automatic.
5. **On an iPhone,** open the details of this Wi-Fi, and turn off *Limit IP Address Tracking*.
6. **Check the address.** Type it by hand once, with `https://` in front.

Steps 4 and 5 help because these functions ask a server on the internet for the address, and that server doesn't know your inventory.

## The server hangs up

Your device reaches the server, but isn't in one of the networks that are allowed. This is typical for a new VPN, or a second office.

**For administrators:** add the network to `ALLOWED_NETWORKS` in `.env`, and run `docker compose up -d`. See [Limit who can connect](../server/security.md#limit-who-can-connect).

## A warning about the connection

The browser says that your connection isn't private. The server uses a certificate that your device doesn't know yet.

**Don't get used to clicking such a warning away.** Ask your administrator to install the certificate on your device. It is needed only once.

> [!CAUTION]
> If the warning appears on a device that worked until yesterday, don't type your password. Ask your administrator first. Either the server was built again, or somebody is between you and the server.

**For administrators:** [Get rid of the certificate warning](../server/address-and-certificate.md#get-rid-of-the-certificate-warning). If you use your own certificate, look whether it has expired.

## The server answers, but the application doesn't

**For administrators:** on the server, in the folder of the application:

```
docker compose ps
./inventoryctl health
docker compose logs web --tail 50
```

| What you find | What it means | What to do |
| --- | --- | --- |
| `docker compose ps` shows nothing | The application is stopped | `docker compose up -d` |
| `web` is “starting” | It started a moment ago | Wait a minute |
| `web` is “unhealthy”, or restarts again and again | The log says why. Often the database isn't there, or a secret file is missing | See the next lines |
| “Cannot read the secret file for …” | A file in `secrets/` is missing, or can't be read | Put it back from the [server files](../server/recovery.md#build-a-new-server) |
| “password authentication failed for user "inventory"” | `secrets/db_password` isn't the password that the database knows | Put the old file back, or [set a new password](../server/security.md#change-a-secret) |
| `db` restarts again and again | Often the disk is full | `df -h`, and [make space](../server/maintenance.md#when-the-disk-gets-full) |
| `migrate` ended with “Exited (1)” | The database couldn't be brought to this version | `docker compose logs migrate`, and [Update and go back](../server/update.md#if-the-update-fails) |
| Everything is healthy | It isn't the application. Look at the name, the network and the firewall | Below |

### Test the way to the server

From a computer in the network of the people who have the problem:

```
nslookup inventory.example.com
curl -vk https://inventory.example.com/healthz
```

- `nslookup` must show the address of your server. If it doesn't, the [DNS](../server/address-and-certificate.md#let-the-name-lead-to-the-server) is the cause.
- `curl` must end with `200`. “Connection refused” means that nothing listens there: look at `docker compose ps`. “Connection timed out” means that a firewall is in between. “Empty reply” or “reset” means that the network isn't allowed.
