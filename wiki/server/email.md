# Set up email

[Wiki](../README.md) › Run the server

With email, people can send a report as PDF directly from the inventory. This is optional. Without it, they save the PDF and attach it to an email themselves.

**Reports are the only thing that the application sends.** It doesn't email passwords, reminders or warnings about low stock.

**You need** access to the server, and an account on a mail server that may send for your organisation.

## Turn it on

1. In `.env`, fill in the lines that start with `MAIL_`:

    ```
    MAIL_HOST=mail.example.com
    MAIL_PORT=587
    MAIL_SECURITY=starttls
    MAIL_USER=inventory@example.com
    MAIL_FROM=inventory@example.com
    ```

    | Line | What to type |
    | --- | --- |
    | `MAIL_HOST` | The name of your mail server. As long as this is empty, email is off |
    | `MAIL_PORT` and `MAIL_SECURITY` | Usually `587` with `starttls`, or `465` with `ssl`. Use `none` only for a mail server in your own network that asks for no password |
    | `MAIL_USER` | The account that signs in. Empty, if none is needed |
    | `MAIL_FROM` | The address that people see as the sender. Many mail servers only accept the address of the account |

2. Put the password in its own file, and nothing else in that file. It doesn't belong in `.env`:

    ```
    sudo nano secrets/mail_password
    ```

3. Apply it:

    ```
    ./scripts/setup.sh
    docker compose up -d
    ```

    The first command turns on one more container, the *mailer*. It is the only part of the application that can reach the internet.

4. Test it. Make a report of one item, and send it to yourself.

> [!NOTE]
> Large providers such as Google and Microsoft often don't accept the normal password of an account here. Look for “app password” or “SMTP relay” in their help.

## Limit who can receive reports

A report can contain your whole inventory. Under **Settings**, **Reports can only be emailed to these domains**, type `example.com`. The application then refuses all other addresses.

Each person can send 20 emails in an hour, to at most 10 addresses at once. Every email is in the audit log, with its recipients.

## How sending works

```mermaid
sequenceDiagram
  actor Omar
  participant Web as web
  participant Q as Queue in the database
  participant M as mailer
  participant S as Your mail server
  Omar->>Web: Send with the PDF
  Web->>Q: Store the email
  Web-->>Omar: It will be sent
  loop Every few seconds
    M->>Q: Anything new?
  end
  M->>S: Deliver
  alt Accepted
    M->>Q: Sent
  else The server doesn't answer
    M->>Q: Try again after 1, 5, 15, 60 and 240 minutes
  else Refused: wrong password or address
    M->>Q: Failed
  end
```

So Omar doesn't have to wait for the mail server, and a short outage doesn't lose an email.

## If it doesn't work

| What you see | Cause | What to do |
| --- | --- | --- |
| “Email isn't set up on this server.” | `MAIL_HOST` is empty, or the containers weren't restarted after the change | Repeat step 3 |
| “Reports can only go to: example.com” | The domains in the settings | Use another address, or change the setting |
| Nothing arrives | Look in the log of the mailer | `docker compose logs mailer --tail 50` |
| The log says that authentication failed | A wrong user or password. This isn't tried again | Correct the file, then `docker compose up -d --force-recreate mailer`, and send the report again |
| The log says “connection refused” or “timed out” | A wrong name or port, or a firewall | Check from the server: `nc -vz mail.example.com 587` |
| It is in the spam folder | The mail server isn't allowed to send for this domain | Ask whoever manages the mail of your domain about SPF and DKIM |

## Turn it off

Empty `MAIL_HOST` in `.env`, and then:

```
./scripts/setup.sh
docker compose up -d --remove-orphans
```
