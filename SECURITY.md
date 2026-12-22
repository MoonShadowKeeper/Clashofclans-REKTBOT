# Security policy

## Supported versions

| Version | Supported |
|---|---|
| The [latest release](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/latest) | Yes |
| Older versions | No, please update first (from 2.1.0 on the app updates itself) |

## Reporting a vulnerability

Please **don't** open a public issue for security problems.

Report it privately through GitHub Security Advisories:
[Report a vulnerability](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/security/advisories/new)
(the **Security** tab → **Report a vulnerability**).
If that form is not available to you, open an issue that only asks for a private contact, without any details of the problem.

Include what you found, how to reproduce it, and which version and system you used. Leave real Telegram tokens, Discord
webhook addresses and account details out of the report.

## Scope

Clash Rekt Bot runs as your normal user, without admin rights, and works on your emulator through adb. The parts that
matter most for security are:

- **Downloads:** the first start fetches Python 3.12, the libraries and adb, and the in-app updater fetches update packages from
  this repository's releases and checks them before installing.
- **The web dashboard** (optional, off by default): it runs on `127.0.0.1`, and opening it to your network needs a password.
- **The Telegram remote and Discord messages** (optional, off by default): the Telegram remote only obeys your chat id.

Being detected or banned by the game is not a security issue; see [Fair play](README.md#fair-play).

The Windows installer is not code-signed. Only download Clash Rekt Bot from this repository's
[Releases page](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases).
