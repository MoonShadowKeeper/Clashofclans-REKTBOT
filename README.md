<div align="center">

<img src="docs/logo.png" width="96" alt="Clash Rekt Bot logo">

# Clash Rekt Bot

**Free Clash of Clans bot that farms, upgrades and plays for you on any Android emulator, on Windows, macOS and Linux.**<br>
The only Clash of Clans bot you will ever need! One click to start, no setup knowledge needed.

**[Download](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/latest)** · [Video guide](https://youtu.be/NoyzI1imq4M) · [FAQ](#faq) · [Report a bug](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/issues/new?template=bug_report.yml)

[![Latest release](https://img.shields.io/github/v/release/PriyanshuGeTRekT/Clashofclans-REKTBOT?style=flat-square&color=FF3B5C)](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/PriyanshuGeTRekT/Clashofclans-REKTBOT/total?style=flat-square&color=FF3B5C)](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases)
[![Stars](https://img.shields.io/github/stars/PriyanshuGeTRekT/Clashofclans-REKTBOT?style=flat-square&color=FF3B5C)](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT)
[![Forks](https://img.shields.io/github/forks/PriyanshuGeTRekT/Clashofclans-REKTBOT?style=flat-square&color=FF3B5C)](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/forks)
[![Installers](https://img.shields.io/github/actions/workflow/status/PriyanshuGeTRekT/Clashofclans-REKTBOT/build-installers.yml?event=release&style=flat-square&label=installers)](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/actions/workflows/build-installers.yml)
[![Last commit](https://img.shields.io/github/last-commit/PriyanshuGeTRekT/Clashofclans-REKTBOT?style=flat-square&color=FF3B5C)](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/commits/main)
<br>
![Windows, macOS, Linux](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-FF3B5C?style=flat-square)
![Python 3.12](https://img.shields.io/badge/python-3.12-FF3B5C?style=flat-square&logo=python&logoColor=white)
![Tested on MEmu 9.5.8.0](https://img.shields.io/badge/tested%20on-MEmu%209.5.8.0-FF3B5C?style=flat-square)
![Clash of Clans 19.32.21](https://img.shields.io/badge/Clash%20of%20Clans-19.32.21-FF3B5C?style=flat-square)
![Views](https://komarev.com/ghpvc/?username=PriyanshuGeTRekT-Clashofclans-REKTBOT&label=views&color=ff3b5c&style=flat-square)

<a href="https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/latest"><img src="docs/banner.png" width="100%" alt="Clash Rekt Bot: free Clash of Clans bot for farming, upgrades and Builder Base"></a>

</div>

## Fair play
Automating Clash of Clans is against Supercell's Terms of Service, and accounts that use bots can be banned. Use Clash Rekt Bot at your own risk, ideally on an account you can afford to lose. The bot plays at human speed and takes breaks if you enable them, but no bot is undetectable.

<p align="center"><sub>Clash Rekt Bot is not affiliated with, endorsed by or connected to Supercell. Clash of Clans is a trademark of Supercell Oy.</sub></p>

## Why

Farming loot, emptying collectors, keeping builders and the lab busy and answering clan requests is the same handful of taps, hour after hour. Clash Rekt Bot does that routine for you in an Android emulator: it searches for bases with the loot you want, attacks them, looks after the village and the Builder Base, and shows you what it earned. Everything that **spends resources** is **off** until you turn it on.

## What you get

- **50% Loot Maxxing.** One switch for fast 1-star loot attacks that end in about 15 seconds instead of 3 minutes. [How it works.](#50-loot-maxxing)
- **Farming attacks with your army.** Electro Dragons, Dragons + Riders, Valkyrie Quake, Super Minions, Super Barbarians and more, or any MyBot/PHMOD-style CSV script.
- **Village chores.** Collects resources and the loot cart, and runs building, hero, lab, pet, equipment and wall upgrades.
- **Builder Base.** Battles on a timer or a Builder Base only mode, plus upgrades and walls.
- **Clan help.** Requests and donates troops, plays Clan Games and handles Clan Capital raids, with a donation-only mode.
- **Many accounts.** Rotates between your Supercell ID accounts, each with its own settings if you like.
- **Works with your setup.** Measures the zoom of any scenery by itself, reconnects when the emulator drops, and the app comes in 14 languages.
- **Updates itself.** New versions show up in the app with their release notes, and it goes back by itself if one doesn't start.

The full list is under [Features in detail](#features-in-detail).

## Install

Every file is on the **[latest release](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/latest)**. In the names below, `<version>` is the number shown on that page.

| System | Download | Install |
|---|---|---|
| **Windows** 10/11 | `ClashRektBot-Setup-<version>.exe` | Run it and click through the wizard. It installs for your user only (no admin password), adds a Start menu entry and an optional desktop shortcut, and offers to start the app at the end. Uninstall from **Settings → Apps**. |
| **macOS** 11+ (Apple Silicon or Intel) | `ClashRektBot-<version>-macOS.dmg` | Open the .dmg and drag **Clash Rekt Bot** into **Applications**. The first time, **right-click the app → Open → Open**, because macOS asks before opening apps from outside the App Store. |
| **Linux** (Ubuntu/Debian) | `clash-rekt-bot_<version>_all.deb` | `sudo apt install ./clash-rekt-bot_*_all.deb` in the download folder, then start **Clash Rekt Bot** from your app menu or run `clash-rekt-bot`. |
| **Linux** (any distro) | `ClashRektBot-<version>-linux.tar.gz` | Unpack it anywhere and run `./start-clash-rekt-bot.sh`. |
| **No installer** (any system) | `ClashRektBot-<version>.zip` | Unzip anywhere, then run **`Start Clash Rekt Bot.bat`** (Windows), **`Start Clash Rekt Bot.command`** (macOS) or `./start-clash-rekt-bot.sh` (Linux). |
| **From source** | `git clone` | See [Build from source](#build-from-source). |

The other files on a release (`-update.zip`, its `.sha256` and `latest.json`) are for the in-app updater; you don't need them. The Windows installer (`.exe`) is built separately and may appear on a release a little later than the other files; the `.zip` works on Windows right away.

> **Windows SmartScreen:** the installer isn't code-signed, so Windows may show *"Windows protected your PC"*.
> Click **More info → Run anyway**.

### First start
The first start takes a few minutes. A window shows the progress while it downloads its own copy of **Python 3.12**, the libraries it needs and Google's **adb**. Nothing else on your system is changed and no admin rights are needed. After that, every start takes a couple of seconds.

Where the app keeps its files (settings, logs and the downloaded Python):
- **Windows:** inside its install folder.
- **macOS:** `~/Library/Application Support/Clash Rekt Bot`.
- **Linux:** `~/.local/share/clash-rekt-bot`.

Updating keeps your settings. From 2.1.0 on the app updates itself: see [Updating Clash Rekt Bot](#updating-clash-rekt-bot).

## Watch the guide

<a href="https://youtu.be/NoyzI1imq4M"><img src="https://img.youtube.com/vi/NoyzI1imq4M/maxresdefault.jpg" width="560" alt="Watch the video guide"></a>

Prefer it short? Watch the Shorts: [Short #1](https://youtube.com/shorts/fMxdUoK-pdo) · [Short #2](https://youtube.com/shorts/fYnjWuSyvME) · [Short #3](https://youtube.com/shorts/Ho0c8YAcxaE) · [Short #4](https://youtube.com/shorts/1_Vr3hIZC6o). There is also an [older clip](https://youtu.be/JKr4R79sanw).

## Screenshots

The dashboard picture was taken after two real **50% Loot Maxxing** attacks: 2.39M gold and 2.22M elixir in 3 minutes. The pictures show version 2.0.0; newer versions have more pages and options.

<table>
  <tr>
    <td align="center"><img src="docs/screenshots/dashboard.png" width="400" alt="Dashboard"><br><b>Dashboard</b></td>
    <td align="center"><img src="docs/screenshots/attack.png" width="400" alt="Attack"><br><b>Attack</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/village.png" width="400" alt="Village"><br><b>Village</b></td>
    <td align="center"><img src="docs/screenshots/builder.png" width="400" alt="Builder Base"><br><b>Builder Base</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/clan.png" width="400" alt="Clan and Events"><br><b>Clan &amp; Events</b></td>
    <td align="center"><img src="docs/screenshots/schedule.png" width="400" alt="Schedule"><br><b>Schedule</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/accounts.png" width="400" alt="Accounts"><br><b>Accounts</b></td>
    <td align="center"><img src="docs/screenshots/emulator.png" width="400" alt="Emulator"><br><b>Emulator</b> (after a real connection test)</td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/logs.png" width="400" alt="Logs"><br><b>Logs</b> (two real Loot Maxxing attacks)</td>
    <td align="center"><img src="docs/screenshots/appearance.png" width="400" alt="Appearance and Help"><br><b>Appearance &amp; Help</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/screenshots/day_attack.png" width="400" alt="Rekt Day scheme"><br><b>Rekt Day</b> colour scheme</td>
    <td align="center"><img src="docs/screenshots/contrast_village.png" width="400" alt="High Contrast scheme"><br><b>High Contrast</b> scheme at 120% text</td>
  </tr>
</table>

## Quick start

1. **Get an emulator with Clash of Clans.** Any Android emulator set to **1600 x 900, 300 DPI**, with **ADB on**, Clash of Clans installed and your account logged in. See [Emulator setup](#emulator-setup).
2. **Install Clash Rekt Bot** as shown [above](#install), and open your emulator.
3. **Connect.** In Clash Rekt Bot, go to **Emulator** → **Find running emulators**, double-click yours, then press **Test connection**. Every line should show ✓.
4. **Choose what it does.** Pick your strategy on the **Attack** page and switch on what you want on the other pages.
5. Press **START**.

## Tested setup

Everything in this README was built and tested on exactly this setup. Matching it is the surest way to get the same results.

| | Version / setting |
|---|---|
| **Emulator** | **MEmu 9.5.8.0** (Microvirt), Android **9** (64-bit, x86_64) |
| **Emulator screen** | **1600 x 900**, **300 DPI**, ADB port **21503** |
| **Clash of Clans** | **19.32.21** (December 2026) |
| **Also tested (2.1.0)** | macOS 27 on Apple Silicon (M2 Pro) with **BlueStacks Air 5.21** (1600 x 900, 300 DPI, ADB 5555) and Clash of Clans **19.32.4** |
| **Computer** | Windows 11 Pro (build 26300) |
| **Python** | 3.12 (installed by the launcher; you don't need your own) |

**BlueStacks 5.21.660.2003** was tried too: the bot runs on it, but BlueStacks' virtual machine shut itself down every few minutes. Use MEmu for long runs.

## Emulator setup

The bot sees the game through screenshots, so the emulator screen must be **1600 x 900 (landscape) at 300 DPI**. The connection test in the app tells you if something is off. If the emulator runs at another size (a new MEmu instance starts at 1280 x 720, 240 DPI), the bot switches Android's display to 1600 x 900 at 300 DPI when you press Start and restarts the game once. Setting it in the emulator as below is still the cleanest.

| Emulator | Systems | Resolution / DPI | ADB | Bot preset & port |
|---|---|---|---|---|
| **MEmu** *(recommended)* | Windows | Settings → Display → Custom **1600 x 900**, **300 DPI** | On by default | MEmu · 21503 |
| **BlueStacks 5** | Windows | Settings → Display → **1600 x 900**, Pixel density **300** | Settings → Advanced → **Android Debug Bridge** on | BlueStacks · port shown under ADB (often 5555/5556) |
| **LDPlayer 9** | Windows | Settings → Advanced → Custom **1600 x 900**, **300 DPI** | Settings → Other → ADB debugging → **Open local connection** | LDPlayer · 5555 |
| **Nox** | Windows | Settings → Performance → Custom **1600 x 900**, **300 DPI** | On by default | Nox · 62001 |
| **MuMu Player 12** | Windows | Settings → Display → Custom **1600 x 900**, **300 DPI**. Leave Settings → Other → **Keep running in the background** off | On by default | MuMu Player · 16384 |
| **BlueStacks Air** | macOS (Apple Silicon) | Settings → Display → **1600 x 900**, **300 DPI** | Settings → Advanced → ADB on | BlueStacks · use **Find running emulators** |
| **MuMu Player Pro** | macOS | Settings → Display → **1600 x 900**, **300 DPI** | On by default | MuMu Player · use **Find running emulators** |
| **Anything else** (Android Studio emulator, Genymotion, a real phone over USB/Wi-Fi) | Any | 1600 x 900, 300 DPI | Developer options → USB debugging | **Other** · its ADB port |

Emulator menus move around between versions. If a setting isn't where the table says, look for "Display", "Resolution", "DPI" and "ADB" in its settings.

After changing the resolution or DPI, **restart the emulator**.

### Clash of Clans
1. Open the **Play Store** in the emulator, sign in with a Google account and install **Clash of Clans**.
2. Log into your village: Settings (gear) → **Supercell ID**.
3. Set the game language to **English**, because the bot reads English text on buttons.
4. Close any open windows so you are looking at your village, then start the bot.

## Features in detail

| | |
|---|---|
| **50% Loot Maxxing** | One switch for fast 1-star loot attacks: 50% damage gives the star, the star gives the loot bonus, and the battle ends in about 15 seconds instead of 3 minutes. Every troop, spell, hero and siege machine goes in, and every attack is varied. [More below.](#50-loot-maxxing) |
| **Farming attacks** | Searches for bases with the loot you want and attacks them with your chosen strategy: Electro Dragons, Dragons + Riders, Valkyrie Quake, Super Minions, Super Barbarians, BArch/Goblins, Thrower Smash or any MyBot/PHMOD-style CSV script. It uses the strategy that matches the army you actually trained. |
| **Every card used** | Whatever the strategy didn't place itself is used for what it is. Troops go in by role (tanks first, then wall breakers, air and melee troops, swarms, ranged troops, healers last), the siege machine from the side nearest the Town Hall, and every spell at its own moment: Rage, Haste and Heal on the troops as they move in, Freeze, Poison and the like just ahead of them, Earthquake and Lightning on the core, Clone on the troops right after they go in, Revive late. The whole battle bar, every page of a scrolling bar, is checked again about every 20 seconds, so troops and spells a reward or an event adds during the battle are used too. (50% Loot Maxxing places its own cards.) |
| **Village chores** | Collects resources and the loot cart, claims free event rewards, removes obstacles (trees, bushes and trunks, no builder needed), and runs building, hero, lab, pet, equipment and wall upgrades. It also handles the Helper Hut and keeps Super Troops boosted. |
| **Builder Base** | Builder Base battles on a timer, or a **Builder Base only** mode, plus Builder Base upgrades and walls. An optional quick-battle mode drops one troop and surrenders, for fast visits. |
| **Donation-only mode** | No attacks: the bot keeps the clan chat open and donates the moment a request appears (Clan & Events → Donations). |
| **Donate what is asked for** | When a clan request names the troops and spells it wants, the bot gives exactly those; other requests get your own "What to donate" list (Clan & Events → Donations). In that list a count of `max` (for example `troop_valkyrie:max`) gives as many as the request takes, whatever the castle size. Between attacks the bot looks for requests every 5 minutes, or as often as you set (**Look for requests every**); the dashboard counts what was donated. |
| **Clan & events** | Requests and donates troops, plays Clan Games, and handles Clan Capital raids. It can also put your Capital Gold into the Capital Treasury once your clan has finished every Capital upgrade (**Give Capital Gold to the Capital Treasury**, off unless you turn it on), collect Capital Gold from the Forge, and turn resources from full storages into Capital Gold (both off unless you turn them on). With **Only play for Clan Games** it leaves everything else out. Ranked tournaments and Clan War attacks are both **off unless you turn them on**. |
| **Plays like a person** | Set play hours, take random breaks and stop automatically after N attacks, hours or loot gained. |
| **Many accounts** | Rotates between your Supercell ID accounts. Each account can have its own settings. |
| **Any scenery** | Some sceneries zoom out much further than others. The bot measures your village and zooms to the right level by itself, once per scenery. |
| **Smart extras** | Optional and off by default, no AI needed: loot-per-hour base picking, a check that every attack's loot adds up, skipping bases when storages are full, self-repairing button pictures after game updates, a Telegram remote, Discord messages, a web dashboard and more. [More below.](#smart-features-all-optional) |
| **Updates itself** | A new version shows up as a popup with its release notes; **Update now** installs it and reopens the app, and goes back by itself if the new version doesn't start. [More below.](#updating-clash-rekt-bot) |
| **Keeps going** | Reconnects when the emulator drops, restarts a frozen emulator, recovers from the game hanging, and stops cleanly the moment you press Stop. |

## 50% Loot Maxxing

The idea: **50% damage gives 1 star, and the star unlocks the attack's star bonus**. So instead of playing a full 3-minute attack, the bot sends everything in at once, gets past 50% with the star as fast as possible, takes the loot and leaves. That's about 15 seconds of battle and many more attacks per hour.

**How it attacks** (taken from a real replay that scored 55%, 1 star, 451k gold, 863k elixir and 11.6k dark):

| Step | What happens |
|---|---|
| 1 | **All the dragons in about 1 second**, spread round **three sides** of the base (left corner, both bottom edges, right corner), just outside the outer ring where the collectors and storages are. Any other troops follow on the same path. |
| 2 | **Heroes on the fourth side** (the two top edges), about 0.6 s apart, with the **siege machine** among them and pets with their heroes. |
| 3 | **Rage** (and Haste/Heal/Jump/Invisibility) on the heroes' path as they walk in. |
| 4 | **All Earthquakes (or Lightning) stacked on the Town Hall** / core. |
| 5 | **Freeze and Totem** on the core as the heroes close in, then the hero abilities. |
| 6 | **Revive** over the heroes, and any other spell on the core, so nothing is left unused. |
| 7 | **End Battle** as soon as the damage target is reached **and** the star is in. It never leaves without the star, and leaves early if the damage stops rising for ~20 s. |

**Replay army:** 11 Electro Dragons; Archer Queen, Barbarian King, Grand Warden, Minion Prince (with pets); 11 Earthquake, 2 Freeze, 1 Totem; any siege machine. **Other armies work too:** the biggest troop group circles the base, and every spell and siege machine gets used.

**Every attack is different.** Tap spots, spacing, sweep direction, which top edge each hero takes, hero order, every pause (centred on the replay's own rhythm), where the spells land, when the abilities fire, and the exit point (a random 50–56%) all change from attack to attack. This makes the bot look much less mechanical, but no bot is undetectable (see [Fair play](#fair-play)).

**To use it:**
1. In the game, save the replay army in a free army slot.
2. In the app, open **Attack → 50% Loot Maxxing** and switch it on.
3. Pick that slot under **Army slot for this strategy**. Leave it on **Current Army** to use whatever is trained.

<p align="center">
  <img src="docs/screenshots/attack.png" width="820" alt="Attack page with the 50% Loot Maxxing card">
</p>

## Using the app

| Page | What's there |
|---|---|
| **Dashboard** | The big **START / STOP** button, live loot and stars, quick switches and recent activity. |
| **Attack** | Strategy and army, minimum loot, ending battles early, ranked tournaments and Clan War. |
| **Village** | Collecting, upgrades, Helper Hut and Super Troops. |
| **Builder Base** | Battles, Builder Base only mode and upgrades. |
| **Clan & Events** | Donations, Clan Games and Clan Capital. |
| **Schedule** | Play hours, random breaks and stopping automatically. |
| **Accounts** | Several Supercell ID accounts: order, on/off, per-account settings. |
| **Emulator** | Pick your emulator, find it, test the connection, and the scenery zoom calibration. |
| **Logs** | Everything the bot does, live, with filters and search. |
| **Appearance & Help** | Colour scheme (Rekt Night, Rekt Day, **High Contrast**), text size, reduce motion and the app's **language** (14 languages). |
| **Smart** | Optional extras: self-healing after game updates, spend-aware targeting, upgrade planner, plain-word goals, Telegram remote, Discord messages, session replay, web dashboard and multi-emulator farm. |

Settings are locked while the bot runs. Stop it to change them.

**Language:** the app can be shown in English, Arabic, Chinese (Simplified or Traditional), Dutch, Finnish, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Norwegian, Persian, Polish, Portuguese (Brazil), Russian, Spanish, Thai, Turkish, Ukrainian or Vietnamese (**Appearance & Help → Language**, then **Restart now**). Arabic and Persian show the window right to left. The translations were made with care but not by native speakers of every language: corrections are welcome as a pull request to `source/crb/lang/<code>.json`. Only the app is translated: Clash of Clans itself must stay in English, because the bot reads the game's English buttons, and the log stays in English. To add a language, copy `source/crb/lang/tr.json` to `<code>.json`, translate the values and add the language to `LANGS` in `source/crb/i18n.py`; `python tools/i18n_strings.py check <code>` finds missing texts.

**Keyboard:** everything works without a mouse.
- **Tab** moves between controls.
- **Space** or **Enter** flips a switch or presses a button.
- **F5** starts, **F6** pauses and **F7** stops the bot.
- **Ctrl+1 … Ctrl+0** jump to a page.
- **Ctrl + / Ctrl −** change the text size.

### Multiple accounts
1. Turn on **Accounts → Switch between accounts** and set the number of accounts.
2. Press **START**. The bot opens the Supercell ID switch screen once and learns your accounts. Follow the pop-up.
3. Tick, untick or reorder accounts on the Accounts page. Select one and press **Edit its settings** to give it its own settings.

Account names are read with Tesseract OCR. Without it the accounts are still found and switched, and are named `account1`, `account2`... (rename them on the Accounts page). To get the real names:
- **Windows:** included in the installer (not in the zip).
- **macOS:** `brew install tesseract`.
- **Linux:** `sudo apt install tesseract-ocr`.

### Sceneries
Nothing to do. The first time the bot needs your village at the right size (for collecting, the Helper Hut and so on), it calibrates the zoom for your scenery, which takes about a minute. The result is remembered. If you change scenery, it recalibrates by itself. **Emulator → Forget zoom calibration** starts over.

## Smart features (all optional)

The **Smart** page adds extra brains. Every switch is **off** until you turn it on, and with all of them off the bot behaves exactly as before. None of it uses AI or an online service, except the Telegram and Discord options, which talk to Telegram and Discord.

| Feature | What it does |
|---|---|
| **Repair button pictures by itself** | When a game update redraws a button and the bot stops finding it, the bot reads the button's text from the screen (Tesseract), saves a new picture and carries on. Old pictures go to `runtime/logs/selfheal_backup/`. Covers buttons with text on them: Edit Army, Battle, Build, Shop, Return Home, End Battle, Surrender, Next, Okay. |
| **Check the screens after a game update** | When the game's version number changes, the bot walks Battle menu → army screen → saved armies once without attacking and reports which pictures still match (`runtime/logs/canary_report_<version>.txt`). **Run update check** on the Smart page does it on demand. |
| **Pick bases by loot per hour** | A Next costs seconds, an attack costs minutes. The bot remembers what bases offer in your league, times its own attacks and Nexts, learns the league bonus, and works out the break-even: the loot below which searching on earns more per hour than attacking. It watches 20 bases before it starts skipping, never skips more than a set number in a row, and counts a full storage's resource as nothing. **Economy and ledger report** on the Smart page shows the current rule. |
| **Rest when every storage is full** | With gold, elixir and dark elixir all full, more attacks earn nothing: the game is closed for a while instead. (To spend the overflow instead, turn on **Upgrade walls** on the Village page or **Make Capital Gold from full storages** under Clan Capital.) |
| **Check every attack's numbers** | After each attack the bot checks that loot won = loot offered + league bonus, and that the village counters moved by that much. A failed check is logged, the result screen and the "Available Loot" picture are saved to `runtime/logs/ledger/`, and loot lost to full storages is counted (`runtime/logs/ledger.jsonl`). |
| **Do not farm what is already full** | Loot that does not fit in a full storage is lost. A full resource stops counting: with gold or elixir full a base must offer enough of the other one, and with both full only dark elixir counts. With all three full, every base is skipped. |
| **Attack log / Skip bases this army keeps failing on** | Every attack is written to `runtime/logs/attacks.jsonl`. With the skip switch on, the bot checks the enemy Town Hall level before attacking and presses Next when the chosen strategy has averaged too few stars against it. |
| **Upgrade planner** | Never-idle (look for a free builder or lab every 5 minutes instead of 30), upgrade order (list order, cheapest or priciest first) and no hero upgrades while a clan war countdown is showing. Works with the upgrade switches on the Village page. |
| **Try to get home before restarting** | On a screen the bot does not know, it tries up to 5 safe moves before restarting the game: tap Return Home / Continue / Reload / Close / Cancel when the screen shows one, tap a red X, or press Back. It never taps Okay, Confirm, Use or anything with a price. |
| **Entry side: shortest real path** | Dragon strategies normally start from the outer edge whose middle is nearest the Town Hall. This measures from where troops can actually be dropped (the red line) and takes the edge with the shortest flight to the Town Hall. |
| **Goals in plain words** | Type what you want ("at least 5k dark, stop after 3 hours, only play at night, don't upgrade walls"), press **Turn goal into settings**, and confirm the changes. Keyword rules understand stopping points, wanted loot, play hours and the on/off switches; parts they don't understand are listed back. |
| **Phone remote (Telegram)** | `/status`, `/screenshot`, `/start`, `/pause`, `/resume`, `/stop`, `/backoff 20` (leave the village alone for 20 minutes), `/summary`, plus optional messages after each attack and a daily summary. Only your chat id is obeyed. |
| **Discord messages** | Paste a channel webhook address to get the attack messages in Discord. A webhook only receives messages, so commands stay in Telegram. |
| **Session replay** | A timeline of every attack and recovery with a thumbnail, the result and what the bot was doing: `runtime/logs/replay/<session>/index.html`. |
| **Web dashboard / headless** | Status, the emulator screen, the log and Start / Pause / Stop as a web page (`http://127.0.0.1:8765/`). Opening it to your network needs a password. `runtime/run_bot.py --headless` runs the bot with no window. |
| **Farm** | One extra bot per emulator instance (`name=port, name=port`; a name may contain spaces, for example `MuMu Player 12=16416`), each with its own settings, accounts and logs in `runtime/instances/<name>/` (spaces become `_` in the folder name). |

The Telegram remote sends status and screenshots to Telegram, and the Discord option sends attack results to your webhook. Nothing else leaves your computer.

## Updating Clash Rekt Bot

From version **2.1.0** on, the app updates itself. (2.0.1 and older can't: install 2.1.0 once with the installer, and every later version arrives by itself.)

1. When the app starts, and every 6 hours, it looks at the [Releases page](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/latest) for a newer version.
2. If there is one, a window shows what's new, with **Update now**, **Later** and **Skip this version**. An **Update to …** button also appears under the version number in the sidebar.
3. **Update now** downloads the update (about 20 MB), checks it, closes the app, installs it and opens the app again, usually in under a minute. If the bot was running, it is stopped first and started again afterwards.

What an update keeps:
- **Your data:** settings, accounts, logs and your own attack scripts.
- **Re-learned pictures:** button pictures the bot re-learned by itself, unless the update brings a new picture for that button.

If something goes wrong:
- **The new version doesn't start:** the previous one is put back and opened by itself, and that version isn't offered again automatically.
- **A failed or damaged download:** nothing is changed.
- **You don't like the new version:** **Appearance & Help → Updates → Go back to …** undoes the last update.

Settings, in **Appearance & Help → Updates**:
- **Look for new versions:** turn the checks off.
- **Install updates by themselves:** download and install without asking, after a 20-second notice and never while the bot is running.
- **Check now:** look right away.

The check only downloads the release information from GitHub; nothing about you or your computer is sent. Developer copies made with `git clone` are not updated by the app: use `git pull`.

## Game updates

### Clash of Titans update (November 2026, Town Hall 19)
Clash Rekt Bot has been prepared for this update from the official patch notes and from creators' videos of the update (new screens checked frame by frame). **Town Hall 19 is recognised since 2.1.27.** Here is what changed and how the bot handles it:

| Game change | What the bot does |
|---|---|
| **Magic Items** button became **Inventory**, and the **Battle** button looks slightly different | The bot no longer relies on one button to know it is in the village. It checks three: Battle, Build and Shop. Two of them are enough. Dimmed buttons behind an open window don't count. |
| **Emotes** on the victory screen | The bot looks for **Return Home** on the screen before tapping it. If it can't find it, it taps the usual spot. |
| **Star Bonus** reworked (Snack Packs at 2 and 5 stars, Clan Castle Treasury) and new pop-ups | Windows left open over the village are closed with their red **X**. The bot never taps an unknown **Okay** or **Use**, so it can't confirm a purchase or an upgrade by accident. |
| **Snack Pack** screen (a wooden table with the pack on it, then a green **Continue**) | Seen in the game (Battle Bake after a battle, Star Bonus pack): the bot taps the pack open and presses **Continue**, again if another reward follows. It starts 1.5 seconds after the battle, and does the same at start-up, so a reward waiting at login doesn't block the bot. Magic Snacks are never activated by the bot; the game activates them by itself when their timer runs out. |
| **Town Hall 19** (four looks: standard, Barbarian Hall, Archer Hall, Wizard Hall) | All four are recognised, and the attack is aimed at the Town Hall. If a Town Hall isn't recognised (hidden behind something, a new look, or a weak match), the bot aims at the middle of the base. The screen is then saved to `runtime/logs/th_unknown/` (at most one every 10 minutes) so a picture can be added. |
| **Heroic Spell**, **Squads** and any other new card | **50% Loot Maxxing** plays every card in the battle bar that still has a count, even ones it has no picture for: troop and Squad cards go round the three sides, spell cards go on the heroes' path. With a picture in `runtime/templates/tabs/` (see the README in that folder) the Heroic Spell is placed like Rage. The other strategies play such cards after their own moves: troop cards with the other troops, spell cards on the troops' path. |
| **Welcome Back Chief!** window at login (*"While you were away… Your Village was Attacked"*, only an **Okay** button) | Seen in the game: the bot recognises the window by its title and taps **Okay**. Before, it waited 90 seconds and relaunched the game. |
| **Battle bar that scrolls** (an army with 13 or more cards: the last ones sit beyond the right edge behind a small arrow) | Seen in the game: the bot scrolls through every page of the bar and plays every card on it, troops, heroes, siege machines and spells, then scrolls back. Outside 50% Loot Maxxing it looks again about every 20 seconds while the battle runs. |
| **Pick a Reward!** during a battle (an event offers extra troops or spells once part of the base is destroyed) | Seen in the game: between two steps of the strategy, the bot picks the reward and plays the new cards right away, troops by role and spells at their moment. 50% Loot Maxxing doesn't play reward cards: it plays its own cards and leaves at about 50%. |
| **Clan Capital raids**: the **Attack Now?** window, the **Next Raid** window, and the raid battle bar | Seen in the game: the bot looks for the airship several times, skips districts that are already destroyed, confirms **Attack Now?**, and plays every lit card on a grid of spots from the middle of the map outwards (troops only land inside the area the game highlights). On a district at 0 % that area is a narrow strip and the grid is not yet proven there. |
| **Forge** next to the Capital airship (collect and make Capital Gold) | Seen in the game: the bot finds the Forge on two different sceneries and reads its slots, prices and free builders. Pressing **Collect** and **Craft** is only tested on saved screens so far. |
| **Loot Available 2x** event (the enemy loot numbers turn yellow, with a cupcake and **2x** after each) | Seen in the game: the bot reads the yellow numbers and stops before the **2x**. Before, it read 0 for every base and skipped them all. |
| **Forced game update** | If Clash of Clans doesn't reach the village after 3 restarts, the bot stops and tells you to update the game from the Play Store. The screen is saved as `runtime/logs/startup_stuck_<time>.png`. |

**After your game updates:**
1. Update Clash of Clans in the emulator's Play Store.
2. Open the game on your village and press **Emulator → Test connection**. It should show **Home village: ✓ recognised**.
3. If it shows ✗, or the bot saves screens to `logs/th_unknown/` or `logs/startup_stuck_*.png`, those screens are what's needed to add the new pictures.

## FAQ

**Can I get banned for using it?**
Yes, that can happen. Bots are against Supercell's Terms of Service and no bot is undetectable. Read [Fair play](#fair-play) before you start, and ideally use an account you can afford to lose.

**Which emulator should I use?**
MEmu on Windows is the recommended and most tested one. BlueStacks 5, LDPlayer 9, Nox and MuMu Player 12 have presets too, and on a Mac there are BlueStacks Air and MuMu Player Pro. See [Emulator setup](#emulator-setup) and [Tested setup](#tested-setup) for what was really tested.

**Will it spend my resources?**
Everything that spends resources is off until you turn it on. The bot never taps an unknown **Okay** or **Use**, so it can't confirm a purchase or an upgrade by accident.

**Does it work with Town Hall 19?**
Yes. All four looks of Town Hall 19 are recognised since 2.1.27, both in attacks and in your own village. See [Game updates](#game-updates).

**Does the game have to be in English?**
Yes. The bot reads English text on the game's buttons. The app itself can be shown in 14 languages.

**Do I need to install Python?**
No. The first start downloads its own copy of Python 3.12 into the app's folder.

**Does it use AI or an online service?**
No. After the first-start download, only the update check and the optional Telegram and Discord features go online. See [Privacy and files](#privacy-and-files).

## Troubleshooting

| Problem | Fix |
|---|---|
| *"No emulator answered at 127.0.0.1:…"* | Start the emulator first and check ADB is on. Use **Emulator → Find running emulators** to get the right port. |
| Connection test shows ✗ next to the screen size or DPI | Set **1600 x 900** and **300 DPI** in the emulator and restart it. |
| Taps land in the wrong place | Same as above. Also check the game language is **English**. |
| **MuMu Player 12**: the bot never finds the village, or stops with *"Clash of Clans is running on Android display …"* | MuMu's keep-alive option gives every app its own display, and the bot can only see the main one. In MuMu open **Settings → Other**, turn off **Keep running in the background**, restart MuMu and press Start again. |
| First start fails ("Setup failed") | Check your internet connection and start again. To rebuild the setup from scratch, run `Start Clash Rekt Bot.bat -Repair` (Windows) or `./start-clash-rekt-bot.sh --repair` (macOS/Linux). |
| macOS says the script "can't be opened" | Right-click **Start Clash Rekt Bot.command** → **Open** → **Open**. |
| Linux: window doesn't open | Install the Qt runtime libraries: `sudo apt install libxcb-cursor0 libxkbcommon-x11-0 libegl1`. |
| **Accounts**: the bot opens the Supercell ID screen but finds no accounts (seen on MEmu) | On some emulators the account list is missing from normal screenshots. Since 2.1.6 the bot reads it from a short screen recording instead and says so in the log. Each account must already be in the game's **Switch ID** list (Settings → Supercell ID). |
| A troop stays in the battle bar after the attack (for example 1 of 17 Dragons) | Since 2.1.21, with every strategy except 50% Loot Maxxing, the bot reads the whole bar, every page of a scrolling bar, again about every 20 seconds during the battle and plays what is left, including cards it has no picture for (new or event troops, Clan Castle troops) and heroes. Fixed in 2.1.9 for **50% Loot Maxxing**: the bot reads the bar again after dropping and plays whatever the game refused, on another spot. If a card still stays, the log says *"Still not deployed after every try"*; send that log and the screenshot. |
| Spells land away from the troops, or all at once on the Town Hall | Fixed in 2.1.10 for **50% Loot Maxxing**, and in 2.1.21 for spells the other strategies (or a CSV script) don't place themselves: each is cast when it is useful, Rage, Haste and Heal on the troops, Freeze and the like just ahead of them, Clone on the troops right after they go in, Revive late. Earthquake and Lightning still go on the Town Hall. If a spell can't be cast, the first failed try is saved as `runtime/logs/spell_not_cast_*.png`, and after 3 tries the log says it was left. |
| Account names show as `account1`, `account2`... | Tesseract (the text reader) is not installed: the Windows installer brings it, the zip does not. The names are only labels, switching works the same; rename the accounts on the Accounts page, or install Tesseract and learn them again. |
| *"Resource assets/u2.jar not found"* in the log, and the village does not zoom out | Fixed in 2.1.13: the zoom helper files were missing from the packages since 2.1.0. Update from inside the app. |
| The bot does something odd | Open **Logs**, set the filter to **Problems only**, and look at the screenshots saved in `runtime/logs`. |
| Want the old window back | Start `runtime/run_bot.py --classic`. |

## Privacy and files
All paths are inside the app's folder (see [First start](#first-start) for where that is on each system):
- **Settings:** `runtime/profiles/` (main settings, plus one folder per account).
- **App preferences:** `runtime/bot.config` (theme, text size, window position).
- **Logs and screenshots:** `runtime/logs/`. Each session's log is kept for 7 days.
- **Updates:** `.crb/updates/` (the previous version for **Go back**, and `updater.log`).

Nothing is sent anywhere unless you switch on a [Smart feature](#smart-features-all-optional) that says so (Telegram, Discord): by default the bot only talks to your emulator, plus the update check, which downloads release information from GitHub (turn it off in Appearance & Help → Updates).

**Uninstall:**
- **Windows:** **Settings → Apps → Clash Rekt Bot → Uninstall**. Your settings and logs stay in the install folder until you delete it.
- **macOS:** drag the app to the Bin, and delete `~/Library/Application Support/Clash Rekt Bot`.
- **Linux:** `sudo apt remove clash-rekt-bot`, and delete `~/.local/share/clash-rekt-bot`.
- **Zip version:** delete the folder (and the desktop shortcut).

## Build from source

There is nothing to compile: a clone runs with the same start scripts as the zip, and the first start downloads Python 3.12, the libraries and adb into the folder.

```bash
git clone https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT.git
cd Clashofclans-REKTBOT
```

Then run **`Start Clash Rekt Bot.bat`** (Windows), **`Start Clash Rekt Bot.command`** (macOS) or `./start-clash-rekt-bot.sh` (Linux). Update a clone with `git pull`; the app doesn't update developer copies.

### Shipping an update (maintainers)

1. Put the new version number in `VERSION` (for example `2.1.1`), commit and push.
2. Publish a GitHub release with the tag `v2.1.1` and the release notes, for example `gh release create v2.1.1 --title "Clash Rekt Bot 2.1.1" --notes "Fixed …"`.
3. The **Build installers and the update package** workflow runs by itself. It builds the update package, `latest.json` and the macOS/Linux installers and attaches them to the release. Within a few hours every running copy shows the update window.

The Windows installer is still built by hand with Inno Setup (`installer/ClashRektBot.iss`, which reads `VERSION`). Run `python tools\build_update.py --manifest-only dist\ClashRektBot` before compiling it. Windows copies don't need it to update: they use the same update package as everyone else.

## More free tools by PriyanshuGeTRekT

| Tool | What it does | Platform |
|---|---|---|
| [SoundFlip](https://github.com/PriyanshuGeTRekT/SoundFlip) | Switch audio output (headset ↔ speakers) with one hotkey | Windows |
| [PingPulse](https://github.com/PriyanshuGeTRekT/PingPulse) | Live ping, jitter & packet-loss monitor: is it your Wi-Fi or your ISP? | Windows |
| [ShortsCut](https://github.com/PriyanshuGeTRekT/ShortsCut) | Turn horizontal videos into 9:16 Shorts, TikToks & Reels | Windows |
| [MonitorPin](https://github.com/PriyanshuGeTRekT/open-app-on-specific-monitor-windows) | Make any app always open on the monitor you choose | Windows |
| [DingDetective](https://github.com/PriyanshuGeTRekT/find-usb-device-disconnect-sound-windows) | Find the device behind the random USB disconnect sound | Windows |
| [SleepWhenDone](https://github.com/PriyanshuGeTRekT/shutdown-pc-when-download-finishes) | Shut down or sleep when a download or program finishes | Windows |
| [MicLock](https://github.com/PriyanshuGeTRekT/lock-microphone-volume-windows) | Lock your microphone volume so apps can't change it | Windows |
| [EarGuard](https://github.com/PriyanshuGeTRekT/windows-max-volume-limiter-headphones) | Set a max volume limit per headphone or speaker | Windows |
| [CursorCage](https://github.com/PriyanshuGeTRekT/lock-mouse-to-monitor-while-gaming) | Lock your mouse to one monitor while gaming | Windows |
| [SleepSleuth](https://github.com/PriyanshuGeTRekT/why-wont-my-pc-sleep-windows) | Find out why your PC won't sleep and what woke it | Windows |
| [WinClicker](https://github.com/PriyanshuGeTRekT/WinClicker) | Auto clicker that clicks in the background | Windows |
| [Brightness Tray](https://github.com/PriyanshuGeTRekT/Universal-Monitor-Brightness-control) | Brightness slider for every monitor | Windows |
| [Solstice](https://github.com/PriyanshuGeTRekT/solstice-pc-game-streaming-sunshine-moonlight) | One-click PC game streaming to a ROG Ally / handheld | Windows |
| [Claude Profile Switcher](https://github.com/PriyanshuGeTRekT/Claude-Code-Desktop-Switcher) | Several Claude desktop accounts at once (unofficial) | Win · Mac · Linux |
| [AgentDeck](https://github.com/PriyanshuGeTRekT/AI-harness-Character-creator) | One GUI to configure your AI coding agents | Win · Mac · Linux |
| [Warden](https://github.com/PriyanshuGeTRekT/warden-mac-safety-check-scam-shield) | Safety check + tech-support scam shield | macOS |
| [Hearth](https://github.com/PriyanshuGeTRekT/hearth-simple-mac-for-seniors) | Simple big-button Mac for seniors | macOS |
| [Mulligan](https://github.com/PriyanshuGeTRekT/mulligan-undo-deleted-files-mac) | Undo deleted files on Mac | macOS |
| [MacMate](https://github.com/PriyanshuGeTRekT/macmate-macos-all-in-one-tool) | All-in-one menu bar app | macOS |

More videos on the [GET REKT YouTube channel](https://www.youtube.com/channel/UCMAALSgiUMjkYTxhzrQhMsg).

## Star history

<a href="https://star-history.com/#PriyanshuGeTRekT/Clashofclans-REKTBOT&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=PriyanshuGeTRekT/Clashofclans-REKTBOT&type=Date&theme=dark">
    <img alt="Star history chart" src="https://api.star-history.com/svg?repos=PriyanshuGeTRekT/Clashofclans-REKTBOT&type=Date">
  </picture>
</a>

## Contributing

Bug reports, ideas, translations and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for how to run and test it, [SECURITY.md](SECURITY.md) for reporting a vulnerability privately, and [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

---

<p align="center"><sub>Clash Rekt Bot is not affiliated with, endorsed by or connected to Supercell. Clash of Clans is a trademark of Supercell Oy.</sub></p>
