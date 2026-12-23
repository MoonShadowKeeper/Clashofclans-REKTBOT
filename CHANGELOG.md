# Changelog

The main changes in every Clash Rekt Bot release, newest first. Each version links to its full release notes.
Under *Fixed*, an entry usually names the problem that was fixed. The newest version may show up on the
[Releases page](https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases) before it is added here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.1.27] - 2026-12-23

### Added
- Town Hall 19 is recognised, in all four looks. Until now the bot had no picture of it and aimed at the middle of the base.

### Changed
- Troops and spells take turns while the army goes in, so the last troops no longer wait for the spells. Some later spells come a few seconds later than before.
- With a Town Hall near the edge of the base, spells such as Rage and Freeze go on towards the middle with the troops.

### Fixed
- The last troops could stay in the bar when a "Pick a Reward!" window opened while they were going in.
- A spell card that was selected, or the Clan Castle's copy of a spell, could be misread: a used spell was cast again, or a spell counted as gone.
- The bot swiped the troop bar again and again to look for more cards when there were none, and dropped nothing meanwhile.
- Custom Scripts tried a spell again on top of a "Pick a Reward!" window that had just opened.
- The zoom check did not work on a Town Hall 19 village.

## [2.1.26] - 2026-12-23

### Added
- **Only play for Clan Games** (Clan & Events → Clan Games, off by default): leaves out everything else and attacks only while a challenge is running.
- **Collect Capital Gold from the Forge** and **Make Capital Gold from full storages** (Clan & Events → Clan Capital, both off by default). The second one spends gold, elixir or dark elixir that your upgrades and walls do not use.

### Changed
- When the storages of every account are full, the bot rests for 30 minutes and looks again. It used to stop.
- Walls are upgraded before the bot switches accounts because the storages are full.
- Removing obstacles no longer waits for a free builder: the game does not need one any more.
- Log lines start with the time of day.

### Fixed
- Spells were still cast at the very end of a battle with the built-in E-Drag and Dragon strategies, and with every strategy on slower PCs. They are now planned before the first troop goes in and cast while the troops are being dropped.
- Reading the troop bar takes about a fifth of the time it did.
- A spell whose number could not be read was left in the bar.
- A Custom Script that does not fit your army threw its Rage on an empty field and dropped the troops after that.
- An open "Pick a Reward!" window held up spells and siege machines and took the taps meant for the hero abilities.
- Clan Games: challenges were often not recognised, so the bot started any of them, also Builder Base ones, just to throw it away. It now reads every tile and takes the home village challenge with the most points it can play; only when it knows none of them does it throw one away, a Builder Base one first.
- Clan Games: on slow PCs a challenge started only to be thrown away could stay and be played.
- "No walls left to upgrade" was remembered for all accounts instead of for that one.

## [2.1.25] - 2026-12-23

### Added
- Ten more languages: Persian, Chinese (Traditional), Dutch, Finnish, Hindi, Malay, Norwegian, Polish, Thai and Ukrainian (24 in all). Persian is shown right to left.
- Remove obstacles now works on trees, pines, bushes and trunks. Event obstacles such as Christmas trees are left alone.

### Fixed
- Custom Script attacks: spells the script does not use (Freeze, the Clan Castle's spells, extra copies) were all cast in the middle at the very end. They are now cast while the troops fight.
- The same spell in two cards (your own and the Clan Castle's) was counted and used as one.
- A reward picked during a battle moves the cards; the rest of the script then used the wrong ones.
- Spells left over in Clan War and Ranked battles were never cast.
- Clan War: "No war attacks remaining" switched war attacks off for every account until the app was restarted, and the recommended target was only looked for at the top of the enemy map. Every reason for not attacking is now in the log.
- Clan Games "Unable to start": they are now opened from the Events window.
- Clan War attacks used are remembered when the bot is restarted, so the limit per war holds.
- Clan Games troop and spell challenges were skipped as "unsupported" with a Custom Script or BArch army.
- With several accounts, the army changed for a Clan Games challenge could be put back on the wrong account.

## [2.1.24] - 2026-12-22

### Added
- Give Capital Gold to the Capital Treasury (Clan & Events → Clan Capital, off by default), for clans that have finished every Capital upgrade.

### Fixed
- "Connection lost" and "Another device is connecting" popups not recognised on emulators that show a wide dialog.
- Battles without dark elixir loot counted as 0 / 0 / 0.
- A siege machine the game refused stayed in the bar for the whole battle.
- Super Dragons and other air troops went in last when the army has no Electro Dragons.

## [2.1.23] - 2026-12-22

### Fixed
- The game was closed for 30 minutes as soon as every storage was full (since 2.1.21, with "Do not farm what is already full" on), before the account switch or a Builder Base visit could happen.
- Faster taps in the donate window.

## [2.1.22] - 2026-12-21

### Added
- Appearance & Help → Language: English, Arabic, Chinese (Simplified), French, German, Indonesian, Italian, Japanese, Korean, Portuguese (Brazil), Russian, Spanish, Turkish and Vietnamese.
- Look for requests every (minutes) (Clan & Events → Donations, default 5).
- Donation stats on the dashboard: troops and spells donated, and requests answered.

### Fixed
- Stuck after a popup restart during a Builder Base battle.
- Third MuMu Player 12 instance not found.

## [2.1.21] - 2026-12-21

### Added
- Spells by kind and at the right moment.
- Troops by kind.
- The whole battle bar, all battle long.

### Fixed
- Town Hall misread on most bases.
- Account calibration found 0 accounts without Tesseract (macOS, BlueStacks Air).
- Attacked again and again with every storage full.
- Farm: second emulators could not switch accounts.

## [2.1.20] - 2026-12-20

### Fixed
- Builder Base walls checked only every 30 minutes.
- Elixir Cart skipped while the Builder Base is being attacked.
- Quick battles stuck placing the troop.
- Account calibration said "Captured 0/3" without saying why.

## [2.1.19] - 2026-12-18

### Fixed
- Troops, spells and heroes beyond the right edge of the battle bar were never used.
- Builder Base Elixir walls were never upgraded.
- Builder Base hero left in the bar.
- Builder Base battle waiting for its timer.
- "You need to wait before using the hero ability again!" The Builder Base hero ability is now tapped every 12 seconds instead of every 5.
- Builder Base Elixir Cart.

## [2.1.18] - 2026-12-16

### Fixed
- Builder Base Elixir Cart opened and closed right away.

## [2.1.17] - 2026-12-16

### Added
- Quick battles: drop one troop, then surrender (Builder Base → Battles, off by default).

### Fixed
- Bot stopped with "cv::cvtColor !_src.empty()" errors.
- Several MEmu instances.
- Builder Base Elixir Cart closed before collecting.
- Builder Base walls only used one resource.
- The same card dropped again and again.
- Electro Dragon strategy with no Electro Dragons.

## [2.1.16] - 2026-12-12

### Added
- Upgrade Builder Base walls (Builder Base → Upgrades, off by default, with "Builder Base walls start at").
- Only upgrade these (Auto Upgrades, under "Buildings and heroes", empty by default).
- Skip upgrades cheaper than (Auto Upgrades, 0 = off).
- The upgrade price reader was rewritten.

### Fixed
- Walls stopped upgrading (home village and Builder Base).
- Account switching stopped the bot.
- Screen recording on some emulators.
- Builder Base Elixir Cart.

## [2.1.15] - 2026-12-11

### Added
- Keep this many Builder Base builders free (Builder Base → Upgrades).

### Fixed
- Builder Base Elixir Cart was never collected.
- Builder Base cards left unused.
- Troops from "Pick a Reward!" left unused.
- Stuck on the Builder Base after an upgrade.
- Clan Capital airship on the classic scenery.

## [2.1.14] - 2026-12-09

### Fixed
- Builder Base upgrades were always read as unaffordable ("no affordable Confirm").
- Builder Base battles that start zoomed in.
- Stuck after a Builder Base battle.
- Clan Capital raids on the dark scenery.

## [2.1.13] - 2026-12-07

### Changed
- Discord webhook: saving the address now sends a test message to the channel, and the log says whether Discord accepted it.

### Fixed
- The village did not zoom out (log: *"Resource assets/u2.jar not found in uiautomator2 package"*).
- Multi-account crashed without Tesseract (`TesseractNotFoundError`, then the bot stopped after 6 errors).

## [2.1.12] - 2026-12-01

### Fixed
- Troop cards the bot has no picture for stayed in the bar (a new or event troop, Clan Castle troops).
- Heroes left in the bar.
- A card next to the heroes is never taken for a spell any more (the first version of this fix tapped a hero card).

## [2.1.11] - 2026-11-22

### Added
- `max` in "What to donate".

### Fixed
- Several of one requested troop.

## [2.1.10] - 2026-11-22

### Added
- Donations give what the request asks for.

### Fixed
- 50% Loot Maxxing threw its spells away from the troops.

## [2.1.9] - 2026-11-22

### Fixed
- 50% Loot Maxxing left a troop in the bar (for example 1 of 17 Dragons, in about half the attacks).
- An attack that dropped nothing.
- Troop taps stay off buttons.

## [2.1.8] - 2026-11-21

### Fixed
- The bot stopped attacking during the "Loot Available 2x" event.
- Cards beyond the end of a scrolling battle bar (13 or more cards).

## [2.1.7] - 2026-11-21

### Fixed
- The siege machine was not deployed.

## [2.1.6] - 2026-11-21

### Fixed
- Multiple accounts: the bot could not see the Supercell ID account list (seen on MEmu, Android 9).
- Learning the accounts needs no click when the account cards are already on screen.
- Switching waits long enough.

## [2.1.5] - 2026-11-20

### Fixed
- "Welcome Back Chief!" window at login.
- Spells left unused with a big army.
- Clan Capital raids did not start, or played only spells.

## [2.1.4] - 2026-11-20

### Fixed
- MuMu Player 12 with "Keep running in the background" on.

## [2.1.3] - 2026-11-20

### Removed
- Battle speed event handling.

## [2.1.2] - 2026-11-20

### Added
- Battle speed events (4x).

### Fixed
- Battle Bake / Snack Pack reward after a battle.
- "Gold below threshold" with full storages.

## [2.1.1] - 2026-11-17

### Fixed
- Troops left in the bar.
- "Shortest real path" entry side (Smart page) could misread a base and attack from a side the base covers.

## [2.1.0] - 2026-11-17

### Added
- Smart page (all optional, off by default, no AI needed): pick bases by loot per hour, check that every attack's loot adds up, skip bases when storages are full, rest when everything is full, upgrade planner, self-repairing button pictures after game updates, update check, safe "get home" before restarting, Telegram remote, Discord messages, session replay, web dashboard / headless mode, multi-emulator farm.
- Donation-only mode: keeps the clan chat open and donates the moment a request appears.
- Another device: when you open the game on your phone, the bot waits (2 minutes by default, set it on the Schedule page) and then reconnects.

### Fixed
- Loot totals: the result screen was read before the bonus finished appearing.
- Dark elixir "5" was read as "9" when scouting bases.
- The new two-line Edit Army button in Clash of Clans 19.32.4.
- A popup restart no longer kills the game in the middle of a battle.

## [2.0.1] - 2026-11-16

### Changed
- Village check no longer depends on the Magic Items button (now Inventory): it uses Battle, Build and Shop.
- Victory screen: Return Home is found on screen (the update adds emotes next to it).
- Star Bonus: the new Snack Pack screen is opened and closed with Continue; windows left over the village are closed with their red X only.
- Town Hall 19: attacks aim at the middle of the base until a TH19 picture is added; unknown Town Halls are saved to `runtime/logs/th_unknown/`.
- 50% Loot Maxxing: plays every card in the battle bar, including Squads, the Heroic Spell and other cards it has no picture for; Squads and event troops are now counted.
- Forced game update: the bot stops after 3 restarts and tells you to update the game, instead of restarting forever.
- Test connection shows whether the home village is recognised.

## [2.0.0] - 2026-11-11

### Added
- New app: dashboard with live loot and stars, simple switches for everything, 3 colour schemes (including High Contrast), adjustable text size, full keyboard control.
- 50% Loot Maxxing: fast 1-star loot attacks (~15 s each) that use every troop, spell, hero and siege machine, with every attack varied.
- Works with any scenery: measures the village and zooms to the right level by itself.
- Installers for Windows, macOS and Linux.
- More reliable: reconnects when the emulator drops, restarts a frozen emulator, Stop is instant and safe.

[2.1.27]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.27
[2.1.26]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.26
[2.1.25]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.25
[2.1.24]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.24
[2.1.23]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.23
[2.1.22]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.22
[2.1.21]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.21
[2.1.20]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.20
[2.1.19]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.19
[2.1.18]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.18
[2.1.17]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.17
[2.1.16]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.16
[2.1.15]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.15
[2.1.14]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.14
[2.1.13]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.13
[2.1.12]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.12
[2.1.11]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.11
[2.1.10]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.10
[2.1.9]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.9
[2.1.8]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.8
[2.1.7]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.7
[2.1.6]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.6
[2.1.5]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.5
[2.1.4]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.4
[2.1.3]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.3
[2.1.2]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.2
[2.1.1]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.1
[2.1.0]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.1.0
[2.0.1]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.0.1
[2.0.0]: https://github.com/PriyanshuGeTRekT/Clashofclans-REKTBOT/releases/tag/v2.0.0
