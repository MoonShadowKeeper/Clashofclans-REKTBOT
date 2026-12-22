# Contributing to Clash Rekt Bot

Thanks for helping out. Bug reports, ideas, translations and pull requests are all welcome.

Before you start, please read [Fair play](README.md#fair-play): bots are against Supercell's Terms of Service, and accounts
that use them can be banned. Test on an account you can afford to lose.

## Run it from source

```bash
git clone https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT.git
cd Clashofclans-REKTBOT
```

Then run `Start Clash Rekt Bot.bat` (Windows), `Start Clash Rekt Bot.command` (macOS) or `./start-clash-rekt-bot.sh` (Linux).
The first start downloads Python 3.12, the libraries in `requirements.txt` and adb into the folder; nothing is installed
system-wide. Add `-Repair` (Windows) or `--repair` (macOS/Linux) to rebuild that setup. A git clone is not updated by the
app: use `git pull`.

You also need an Android emulator set up as described in [Emulator setup](README.md#emulator-setup).

## Where things are

| Path | What it is |
|---|---|
| `source/` | The bot. `source/crb/` is the app window, `source/attack/` the attacks, `source/smart/` the optional Smart features, `source/updates/` the in-app updater |
| `runtime/run_bot.py` | Entry point (`--classic` opens the old window, `--headless` runs without one) |
| `runtime/templates/` | The button, troop and building pictures the bot looks for |
| `runtime/CSV/Attack/` | Attack scripts |
| `launcher/` | First-start setup for each system |
| `installer/`, `tools/`, `.github/workflows/` | Installers, the update package and the release workflow |

## Testing

There is no automated test suite for the bot itself, and pushes and pull requests don't run any checks. The one workflow,
*Build installers and the update package*, runs when a release is published. So please test by hand on an emulator, and say in the pull
request which emulator, screen size, Clash of Clans version and Town Hall level you used, and what you did not test.

## Translations

Corrections go in `source/crb/lang/<code>.json`. To add a language, copy `source/crb/lang/tr.json` to `<code>.json`, translate
the values and add the language to `LANGS` in `source/crb/i18n.py`. `python tools/i18n_strings.py check <code>` finds missing texts.

## Please don't change

`VERSION`, `source/updates/` and the release workflow decide what every installed copy downloads. Leave them out of a pull
request unless that is what it is about.

## Reporting bugs

Open an issue with the [bug report form](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/issues/new?template=bug_report.yml).
Include the bot version (in the sidebar), your system, the emulator and its screen size, the steps, and what you expected
versus what happened. The log (**Logs** page, filter **Problems only**) and the screenshots in `runtime/logs` help most.

**Privacy reminder:** issues are public. Paths such as `C:\Users\yourname\...` contain your username, and screenshots can show
your player name, clan or Supercell ID email. Replace your username with `USERNAME`, blank out what you don't want to share, and
never post a Telegram bot token or a Discord webhook address.

For security problems, don't open a public issue; see [SECURITY.md](SECURITY.md).
