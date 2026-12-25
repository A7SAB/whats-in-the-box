# The site doesn't open, or gives a warning

[Wiki](../README.md) › When something goes wrong

## It can't be found

The site only answers on the company's own network.

1. Is your phone or computer on the right Wi-Fi, and not on a guest network? Turn mobile data off for a moment to be sure.
2. Away from the office? Turn on the VPN.
3. **On Android:** set Private DNS to Off or Automatic.
4. **On iPhone:** turn off “Limit IP Address Tracking” for this Wi-Fi.
5. Does it work for a colleague? Then it is your device. If it works for nobody, tell your administrator.

## A warning about the certificate or the connection

Your device doesn't know the server yet. **Don't get used to clicking such warnings away.** Ask your administrator to install the certificate on your device. It is needed once.

Administrators: the steps for Windows, iPhone and Android are in the [README](../../README.md#certificate).

If the warning is new on a device that worked before, tell your administrator.

## For administrators

| Check | How |
| --- | --- |
| Is it running? | `docker compose ps`: everything should say healthy |
| What is wrong? | `./inventoryctl health`, and `docker compose logs web` |
| Does the name point to the server? | Look it up from a phone's network, not only from the server |
| Is that network allowed? | `ALLOWED_NETWORKS` in `.env`. A VPN often needs to be added |

More in [Names instead of IP addresses](../../docs/network.md#when-a-phone-says-it-cant-find-the-page).
