## What this changes

<!-- A sentence or two. Link an issue with "Fixes #123" if there is one. -->

## Why

<!-- What problem does it solve? If it works around something the game or an emulator does, please say so in a code comment too. -->

## How it was tested

Please tick what you actually ran, and say what you did not test.

- [ ] The app starts and **Test connection** shows ✓ on every line
- [ ] The changed feature was run on a real emulator with the game open
- [ ] START, Pause and STOP still work
- [ ] `python tools/i18n_strings.py check <code>`, if texts or translations changed

Environment:

- System:
- Emulator, resolution and DPI:
- Clash of Clans version and Town Hall level:

## Checklist

- [ ] Anything that spends resources is off by default
- [ ] `VERSION`, `source/updates/` and the release workflow are unchanged (or this is about them)
- [ ] No usernames, account names, tokens or personal paths in code, screenshots or logs
- [ ] `CHANGELOG.md` updated if users will notice the change
