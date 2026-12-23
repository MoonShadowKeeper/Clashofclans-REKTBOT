# forge.py - the Clan Capital Forge in the home village (NEW, 23 Dec, GitHub issue 22). Seen live at 1600x900:
# the workshop next to the airship opens a window with a row of cards. The first card is the free daily
# Capital Gold, the others are crafting slots with a "Craft" button (the Gold Pass one is yellow, costs half
# and needs no builder; the rest take a builder for up to 2 days). "Craft" opens "Start Crafting?" with one
# tab per resource, the price and the builder; both turn red when there is not enough of them.
# Never pressed: any button that does not read "Craft" or "Collect" (nothing here may cost gems).
import os
import time

import cv2

from adb import swipe, tap

WINDOW_TITLE_REGION = (640, 90, 960, 160)
WINDOW_CLOSE = (1450, 125)
CARDS_REGION = (131, 480, 1474, 584)          # the buttons along the bottom of the cards
CARDS_NEXT = (1200, 400, 300, 400, 700)
CARDS_BACK = (300, 400, 1300, 400, 700)
CRAFT_TITLE_REGION = (600, 190, 990, 245)
CRAFT_CLOSE = (1160, 216)
CRAFT_TABS = {'gold': (482, 348), 'elixir': (637, 348), 'dark': (792, 348)}
CRAFT_PRICE_REGION = (515, 482, 676, 516)
CRAFT_BUILDER_REGION = (516, 528, 558, 560)
CRAFT_CONFIRM_REGION = (700, 600, 912, 692)
SAFE_TAP = (1544, 578)
BUILDING_KEYS = ('forge_building', 'forge_building_dark')
BUILDING_THRESHOLD = 0.7
AIRSHIP_TO_FORGE = (108, 39)                  # used when a scenery draws the workshop differently
WORD_THRESHOLD = 0.75                         # right words score 0.87 and more, other words up to 0.53
FULL_ENOUGH = 0.9                             # a storage this full may be turned into Capital Gold
COLLECT_SECONDS = 4 * 3600
CRAFT_SECONDS = 30 * 60
RETRY_SECONDS = 10 * 60
MAX_FAILS = 3

_state = {'collect': {}, 'craft': {}, 'fails': {}}


def _log(msg):
    print(f'[FORGE] {msg}')


def _village():
    from capital import _village as village
    return village()


def _due(cfg, key, kind):
    return bool((cfg or {}).get(key, False)) and time.time() >= _state[kind].get(_village(), 0.0)


def craft_due(cfg):
    return _due(cfg, 'FORGE_CRAFT', 'craft')


def due(cfg):
    return _due(cfg, 'FORGE_COLLECT', 'collect') or craft_due(cfg)


def _save(vision, tag):
    os.makedirs('logs', exist_ok=True)
    path = os.path.join('logs', f"forge_{tag}_{time.strftime('%H-%M-%S')}.png")
    cv2.imwrite(path, vision.grab())
    return path


def _white(img):
    return cv2.inRange(img, 225 if img.ndim == 2 else (225, 225, 225), 255 if img.ndim == 2 else (255, 255, 255))


def _words(vision, frame, region, key, limit=1):
    """Centres of the word `key` in `region`. Only bright white letters count, so a window lying under
    another one (dimmed) is not seen."""
    tpl = vision.templates.get(key)
    if not tpl:
        return []
    x1, y1, x2, y2 = region
    area, word = _white(frame[y1:y2, x1:x2]), _white(tpl['img'])
    best = (0.0, None, None)
    for scale in (1.0, 0.95, 1.05, 0.9, 1.1, 0.8, 0.85):
        img = word if scale == 1.0 else cv2.resize(word, None, fx=scale, fy=scale)
        res = cv2.matchTemplate(area, img, cv2.TM_CCOEFF_NORMED)
        score = float(cv2.minMaxLoc(res)[1])
        if score > best[0]:
            best = (score, res, img.shape[:2])
    if best[0] < WORD_THRESHOLD:
        return []
    out, (_score, res, (h, w)) = [], best
    while len(out) < limit:
        _mn, score, _ml, (x, y) = cv2.minMaxLoc(res)
        if score < WORD_THRESHOLD:
            break
        out.append((x1 + x + w // 2, y1 + y + h // 2))
        res[max(0, y - h):y + h, max(0, x - w):x + w] = -1
    return sorted(out)


def _wait_word(vision, region, key, seconds):
    end = time.time() + seconds
    while True:
        found = _words(vision, vision.grab(), region, key)
        if found or time.time() >= end:
            return found[0] if found else None
        time.sleep(0.4)


def _red(frame, region):
    """Is the text in `region` red (not enough of it)?"""
    x1, y1, x2, y2 = region
    hsv = cv2.cvtColor(frame[y1:y2, x1:x2], cv2.COLOR_BGR2HSV)
    red = ((hsv[..., 0] < 9) | (hsv[..., 0] > 171)) & (hsv[..., 1] > 90) & (hsv[..., 2] > 200)
    return int(red.sum()) > 40


def _hue(frame, x, y):
    """Median hue of a small spot, None when it has no colour."""
    hsv = cv2.cvtColor(frame[y - 4:y + 5, x - 4:x + 5], cv2.COLOR_BGR2HSV).reshape(-1, 3)
    h, s, _v = sorted(hsv[:, 0].tolist())[40], sorted(hsv[:, 1].tolist())[40], 0
    return h if s > 90 else None


def _open(vision):
    """Find the workshop on the shore and open its window. Returns the map drags made, None on failure."""
    import capital
    pans = []
    for pan in (None,) + capital.AIRSHIP_PANS:
        if pan:
            swipe(*pan, duration=500)
            pans.append(pan)
            time.sleep(1.5)
        spot, _score = capital._find_airship(vision, 1, BUILDING_KEYS, BUILDING_THRESHOLD)
        if not spot:
            ship, _score = capital._find_airship(vision, 1)
            if ship and ship[0] + AIRSHIP_TO_FORGE[0] < 1200 and ship[1] + AIRSHIP_TO_FORGE[1] < 780:
                spot = (ship[0] + AIRSHIP_TO_FORGE[0], ship[1] + AIRSHIP_TO_FORGE[1])
        if not spot:
            continue
        tap(*spot)
        tapped = time.time()
        while True:
            if _wait_word(vision, WINDOW_TITLE_REGION, 'forge_title', 1):
                time.sleep(0.6)
                return pans
            waited = time.time() - tapped
            if waited >= 4 and vision.is_home_village():
                break                         # nothing opened
            if capital._on_capital(vision) or waited >= 20:
                capital.go_home(vision)       # the airship was hit instead: fly home, try another time
                return None
        tap(*SAFE_TAP)
        time.sleep(0.8)
    _log(f'The Forge was not found, saved {_save(vision, "not_found")}')
    _pan_back(pans)
    return None


def _pan_back(pans):
    for x1, y1, x2, y2 in reversed(pans):
        swipe(x2, y2, x1, y1, duration=500)
        time.sleep(1.0)


def _collect(vision, look_only=False):
    """Press every "Collect" on both pages of cards. Returns how many were pressed."""
    done = 0
    for page in range(2):
        if page:
            swipe(*CARDS_NEXT)
            time.sleep(1.2)
        for _ in range(8):
            found = _words(vision, vision.grab(), CARDS_REGION, 'forge_collect', 8)
            if not found:
                break
            done += 1
            if look_only:
                break
            tap(*found[0])
            time.sleep(2.0)
            left = _words(vision, vision.grab(), CARDS_REGION, 'forge_collect', 8)
            if len(left) >= len(found):       # it did not go away (no room for more Capital Gold)
                _log(f'"Collect" did nothing, saved {_save(vision, "collect")}')
                done -= 1
                break
    swipe(*CARDS_BACK)
    time.sleep(1.2)
    return done


def _start(vision, button, resource, needs_builder, look_only=False):
    """Start one craft. True started, False this resource cannot be used, 'slot' try another slot, None
    stop trying."""
    tap(*button)
    if not _wait_word(vision, CRAFT_TITLE_REGION, 'forge_start_title', 4):
        _log(f'"Start Crafting?" did not open, saved {_save(vision, "no_craft")}')
        return 'slot' if _words(vision, vision.grab(), WINDOW_TITLE_REGION, 'forge_title') else None
    time.sleep(0.4)
    x, y = CRAFT_TABS[resource]
    tap(x, y)
    time.sleep(1.0)
    frame = vision.grab()
    hue = _hue(frame, x - 45, y - 45)
    why = None
    if hue is None or not 32 <= hue <= 60:
        why = f'the {resource} tab did not open'
    elif _red(frame, CRAFT_PRICE_REGION):
        why = f'not enough {resource}'
    elif needs_builder and _red(frame, CRAFT_BUILDER_REGION):
        why = 'no free builder'
    confirm = _words(vision, frame, CRAFT_CONFIRM_REGION, 'forge_craft')
    if not why and not confirm:
        why = 'the Craft button was not recognised'
    if why or look_only:
        _log(why or f'would craft Capital Gold with {resource} (look only)')
        tap(*CRAFT_CLOSE)
        time.sleep(1.2)
        return False if why else True
    tap(*confirm[0])
    if _wait_word(vision, WINDOW_TITLE_REGION, 'forge_title', 4):     # bright again: the question is gone
        _log(f'Crafting Capital Gold with {resource}' + ('' if needs_builder else ' (Gold Pass slot, no builder)'))
        time.sleep(0.8)
        return True
    # never guess at a window that was not seen yet (it may offer gems): keep a picture and leave
    _log(f'Craft was not accepted, saved {_save(vision, "stuck")}')
    return None


def _craft(vision, resources, builders, look_only=False):
    """One craft per resource in `resources`, fullest first. Returns how many were started."""
    started, resources = 0, list(resources)
    for page in range(2):
        if page:
            if not resources or builders <= 0:
                break                          # the Gold Pass slot is on the first page
            swipe(*CARDS_NEXT)
            time.sleep(1.2)
        skipped = set()
        while resources:
            frame = vision.grab()
            slots = []
            for x, y in _words(vision, frame, CARDS_REGION, 'forge_craft', 6):
                hue = _hue(frame, max(4, x - 80), y)
                if hue is None or (x // 100) in skipped:
                    continue
                slots.append((not 15 <= hue <= 31, x, y))       # yellow (Gold Pass) first
            slots = [s for s in sorted(slots) if not s[0] or builders > 0]
            if not slots:
                break
            needs_builder, x, y = slots[0]
            result = _start(vision, (x, y), resources[0], needs_builder, look_only)
            if result is None:
                return started
            if result == 'slot':
                skipped.add(x // 100)
                continue
            resources.pop(0)
            if result:
                started += 1
                builders -= bool(needs_builder)
                skipped.add(x // 100)
    return started


def _spendable(vision, cfg):
    """(resources that are nearly full, builders the Forge may take)."""
    import walls
    fill = vision.get_loot_bar_fill_ratios()
    rich = [k for k in sorted(fill, key=fill.get, reverse=True) if k in CRAFT_TABS and fill[k] >= FULL_ENOUGH]
    free = vision.read_builders_free() or 0
    if cfg.get('UPGRADE_WALLS', False) and free > 0 and walls.any_left():
        rich = [k for k in rich if k == 'dark']     # walls use the gold and elixir first
    return rich, max(0, free - int(cfg.get('AUTO_UPGRADE_KEEP_BUILDERS', 0) or 0))


def run(vision, cfg, look_only=False):
    """Collect finished Capital Gold and, when allowed, craft more from nearly full storages."""
    try:
        return _run(vision, cfg, look_only)
    except Exception as e:                    # never the end of the bot: the timers are already set
        _log(f'Stopped by an error: {e.__class__.__name__}: {e}')
        return 'skipped'


def _run(vision, cfg, look_only):
    village, now = _village(), time.time()
    collect = _due(cfg, 'FORGE_COLLECT', 'collect')
    if collect:
        _state['collect'][village] = now + RETRY_SECONDS
    rich, builders = _spendable(vision, cfg) if craft_due(cfg) else ([], 0)
    _state['craft'][village] = now + CRAFT_SECONDS
    if not collect and not rich:
        return 'skipped'
    pans = _open(vision)
    if pans is None:
        fails = _state['fails'][village] = _state['fails'].get(village, 0) + 1
        wait = RETRY_SECONDS if fails < MAX_FAILS else COLLECT_SECONDS
        _state['collect'][village] = now + wait
        _state['craft'][village] = now + wait
        return 'skipped'
    _state['fails'][village] = 0
    if cfg.get('FORGE_COLLECT', False):
        got = _collect(vision, look_only)
        _state['collect'][village] = now + COLLECT_SECONDS
        _log(f'Collected Capital Gold {got} time(s)' if got else 'No Capital Gold to collect now')
    if rich:
        _craft(vision, rich, builders, look_only)
    for _ in range(3):
        if vision.is_home_village() and not _words(vision, vision.grab(), WINDOW_TITLE_REGION, 'forge_title'):
            break
        if _words(vision, vision.grab(), CRAFT_TITLE_REGION, 'forge_start_title'):
            tap(*CRAFT_CLOSE)
            time.sleep(1.0)
        tap(*WINDOW_CLOSE)
        time.sleep(1.2)
    _pan_back(pans)
    return 'done'
