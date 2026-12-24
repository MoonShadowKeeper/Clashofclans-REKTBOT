# upgrades.py - auto upgrades through the in-game Build menu (new module, Pro feature).
#
# Same approach as MyBot PHMOD's AutoUpgrade / AutoLabUpgrade: let the game's own list decide.
# The Build menu (hammer button, bottom right) has four tabs, captured live at 1600x900:
#   Builders   "Buildings & Heroes"  buildings and heroes          counter "free/total" (builders)
#   Lab        "Army Upgrades"       troops, spells, sieges        counter "free/1"
#   Blacksmith "Hero Equipment"      equipment (ores, no counter)
#   Pets       "Hero Pets"           pets                          counter "free/1"
# Each tab lists in-progress items first (green rows), then "Suggested upgrades", then the rest.
# A row's cost is white when affordable and red when not. Tapping a row opens "Upgrade X to Level
# N?" with a green Confirm button showing the cost. Lab / pet windows also offer "Confirm Hammer of
# ..." (spends a magic item) - only the GREEN resource Confirm is ever pressed.
import difflib
import json
import os
import re
import time

import cv2
import numpy as np

from adb import swipe, tap
from smart import planner

BUILD_BUTTON = (1495, 800)
MENU_CLOSE = (1572, 28)
TABS = {'builders': (1222, 850), 'lab': (1330, 850), 'equipment': (1440, 850), 'pets': (1547, 850),
        # Builder Base menu: two tabs only (Buildings & Heroes incl. walls, Star Laboratory)
        'bb_builders': (1275, 850), 'bb_lab': (1493, 850)}
COUNTER_BOX = 45                     # half width of the "free/total" counter under each tab icon
COUNTER_Y = (846, 880)
LIST_X = (1175, 1598)
LIST_Y = (60, 800)
CARD_PROBE_X = 1183                  # left edge inside the cards: brown = upgradable, green = running
MIN_CARD_HEIGHT = 40
COST_X = (1400, 1570)
SAFE_TAP = (1544, 578)              # empty ground: deselects a building
RED_PIXELS_UNAFFORDABLE = 25
WINDOW_CLOSE_REGION = (1240, 0, 1480, 130)   # home windows: X ~(1413,70); Builder Base windows: ~(1300,35)
CONFIRM_REGION = (950, 700, 1460, 860)
SCROLL = (1385, 700, 1385, 380)
MAX_SCROLLS = 6
MAX_PER_RUN = 3
INTERVAL_SECONDS = 1800

_state = {'next_run': {}, 'skip_rows': set()}


def _log(msg):
    print(f'[UPGRADE] {msg}')


def due(cfg, kind):
    key = {'builders': 'AUTO_UPGRADE_BUILDINGS', 'lab': 'AUTO_UPGRADE_LAB',
           'equipment': 'AUTO_UPGRADE_EQUIPMENT', 'pets': 'AUTO_UPGRADE_PETS',
           'bb_builders': 'BB_AUTO_UPGRADE', 'bb_lab': 'BB_AUTO_LAB', 'bb_walls': 'BB_UPGRADE_WALLS'}[kind]
    return bool(cfg.get(key, False)) and time.time() >= _state['next_run'].get(kind, 0.0)


def _menu_open(vision):
    return vision.match_template_region((1540, 5, 1600, 55), 'upgrade_menu_close', 0.8) is not None


def open_menu(vision):
    if not _menu_open(vision):
        tap(*BUILD_BUTTON)
        # FIX: a fixed 1.5 s wait was too short on MEmu ("Build menu did not open" with the menu
        # opening a moment later). Poll for up to 4.5 s.
        for _ in range(6):
            time.sleep(0.75)
            if _menu_open(vision):
                return True
    return _menu_open(vision)


def close_menu(vision):
    for _ in range(3):
        if not _menu_open(vision):
            return
        tap(*MENU_CLOSE)
        time.sleep(0.8)


def tab_free_count(vision, screen, kind):
    """0 / 1 for the lab and pet counters ("0/1"): the first glyph is narrow for 1, wide for 0."""
    cx = TABS[kind][0]
    y1, y2 = COUNTER_Y
    hsv = cv2.cvtColor(screen[y1:y2, cx - COUNTER_BOX:cx + COUNTER_BOX], cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([0, 0, 200]), np.array([180, 60, 255]))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = sorted((cv2.boundingRect(c) for c in contours), key=lambda b: b[0])
    boxes = [b for b in boxes if b[3] >= 7]
    if not boxes:
        return None
    return 1 if boxes[0][2] <= 6 else 0


def find_cards(screen):
    """[(y1, y2), ...] of upgradable rows (brown cards, not the green in-progress rows)."""
    y1, y2 = LIST_Y
    col = screen[y1:y2, CARD_PROBE_X].astype(int)
    cards, start = [], None
    for i, (b, g, r) in enumerate(col):
        is_card = r > 100 and r > b + 25 and not (g > r + 30 and g > b + 30)
        if is_card and start is None:
            start = i
        elif not is_card and start is not None:
            if i - start >= MIN_CARD_HEIGHT:
                cards.append((y1 + start, y1 + i))
            start = None
    if start is not None and y2 - y1 - start >= MIN_CARD_HEIGHT:
        cards.append((y1 + start, y2))
    return cards


def card_affordable(screen, card):
    y1, y2 = card
    roi = screen[y1 + (y2 - y1) // 3:y2, COST_X[0]:COST_X[1]].astype(int)
    b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
    red = (r > 200) & (g < 140) & (b < 140)
    return int(red.sum()) < RED_PIXELS_UNAFFORDABLE


def _signature(screen, card):
    y1, y2 = card
    small = cv2.resize(cv2.cvtColor(screen[y1:y2, 1240:1460], cv2.COLOR_BGR2GRAY), (32, 8))
    return small.tobytes()


GREEN_BUTTON_REGION = (100, 330, 1500, 900)


def _green_button(screen):
    """Purchase button of an upgrade window without a "Confirm" label (Builder Base windows): a
    solid green button holding white digits and a gold or elixir icon. Grass, "Select" and
    "Defense Overview" buttons have no resource icon and are ignored. Returns (x, y) or None."""
    x1, y1, x2, y2 = GREEN_BUTTON_REGION
    hsv_all = cv2.cvtColor(screen, cv2.COLOR_BGR2HSV)
    hsv = hsv_all[y1:y2, x1:x2]
    mask = cv2.inRange(hsv, np.array([35, 110, 110]), np.array([85, 255, 255]))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    n, _labels, stats, _c = cv2.connectedComponentsWithStats(mask)
    best = None
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if not (120 <= w <= 520 and 45 <= h <= 140 and area >= 0.45 * w * h):
            continue
        box = hsv_all[y1 + y:y1 + y + h, x1 + x:x1 + x + w]
        H, S, V = box[..., 0], box[..., 1], box[..., 2]
        white = float(((S < 50) & (V > 215)).mean())
        icon = float((((H >= 125) & (H <= 165) & (S > 80) & (V > 80)) |
                      ((H >= 18) & (H <= 32) & (S > 150) & (V > 170))).mean())
        if white < 0.03 or icon < 0.015:
            continue
        if best is None or area > best[0]:
            best = (area, x1 + x + w // 2, y1 + y + h // 2, w, h)
    if not best:
        return None
    _area, cx, cy, w, h = best
    # FIX (GitHub issue 4, 8 Dec): the gold bar icon at the right end of the button has orange-red
    # edges (34 "red" pixels on a 1,000,000 Builder Base button, the limit is 25), so every Builder
    # Base upgrade read as unaffordable. Only the digits (the left 68 % of the button) are checked.
    left = cx - w // 2
    cost = screen[cy - h // 2:cy + h // 2, left + 6:left + int(w * 0.68)].astype(int)
    red = ((cost[..., 2] > 200) & (cost[..., 1] < 140) & (cost[..., 0] < 140)).sum()
    return None if red >= RED_PIXELS_UNAFFORDABLE else (cx, cy)


def _green_confirm(vision, screen):
    """Centre of the green resource Confirm button, or None (never the grey hammer button)."""
    tpl = vision.templates.get('upgrade_confirm_label')
    if not tpl:
        return _green_button(screen)
    x1, y1, x2, y2 = CONFIRM_REGION
    gray = cv2.cvtColor(screen[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
    res = cv2.matchTemplate(gray, tpl['img'], cv2.TM_CCOEFF_NORMED)
    for _ in range(3):
        _mn, score, _ml, loc = cv2.minMaxLoc(res)
        if score < 0.7:
            return _crafted_confirm(screen, tpl) or _green_button(screen)
        cx, cy = x1 + loc[0] + tpl['w'] // 2, y1 + loc[1] + tpl['h'] // 2
        # Green button: a large share of green-hue pixels (the grey hammer button has none).
        hsv = cv2.cvtColor(screen[cy - 15:cy + 50, cx - 110:cx + 110], cv2.COLOR_BGR2HSV)
        green = ((hsv[..., 0] >= 35) & (hsv[..., 0] <= 85) & (hsv[..., 1] >= 90)).mean()
        if green >= 0.35:
            cost = screen[cy + 10:cy + 50, cx - 110:cx + 110].astype(int)
            red = ((cost[..., 2] > 200) & (cost[..., 1] < 140) & (cost[..., 0] < 140)).sum()
            if red >= RED_PIXELS_UNAFFORDABLE:
                return None              # cost on the button is red: not affordable
            return cx, cy + 20
        res[max(0, loc[1] - 20):loc[1] + 20, max(0, loc[0] - 60):loc[0] + 60] = -1
    return None


CRAFTED_REGION = (750, 140, 1460, 860)
CRAFTED_SCALE = 0.75


def _crafted_confirm(screen, tpl):
    """Crafted defenses (e.g. Hot Candle): the window lists the module stats, and the selected
    row's Confirm button sits mid-window with its label drawn at 75%, so the normal search near
    the bottom misses it (skipped every visit since 27 Oct). Same green / red-cost checks."""
    small = cv2.resize(tpl['img'], None, fx=CRAFTED_SCALE, fy=CRAFTED_SCALE, interpolation=cv2.INTER_AREA)
    x1, y1, x2, y2 = CRAFTED_REGION
    gray = cv2.cvtColor(screen[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
    _mn, score, _ml, loc = cv2.minMaxLoc(cv2.matchTemplate(gray, small, cv2.TM_CCOEFF_NORMED))
    if score < 0.7:
        return None
    cx, cy = x1 + loc[0] + small.shape[1] // 2, y1 + loc[1] + small.shape[0] // 2
    hsv = cv2.cvtColor(screen[cy - 12:cy + 38, cx - 80:cx + 80], cv2.COLOR_BGR2HSV)
    if ((hsv[..., 0] >= 35) & (hsv[..., 0] <= 85) & (hsv[..., 1] >= 90)).mean() < 0.35:
        return None
    cost = screen[cy + 8:cy + 38, cx - 80:cx + 80].astype(int)
    if ((cost[..., 2] > 200) & (cost[..., 1] < 140) & (cost[..., 0] < 140)).sum() >= RED_PIXELS_UNAFFORDABLE:
        return None
    return cx, cy + 15


def _close_window(vision):
    for _ in range(2):
        x = vision.match_template_region(WINDOW_CLOSE_REGION, 'upgrade_window_close', 0.55)
        if not x:
            return
        tap(*x)
        time.sleep(0.8)


def _save(screen, tag):
    os.makedirs('logs', exist_ok=True)
    path = os.path.join('logs', f"upgrade_{tag}_{time.strftime('%H-%M-%S')}.png")
    cv2.imwrite(path, screen)
    return path


def _free_count(vision, kind, screen=None):
    """Free builders / lab / pet slots for the success check (None when unreadable)."""
    if kind in ('builders', 'bb_builders'):
        return vision.read_builders_free(screen)
    if kind in ('lab', 'pets', 'bb_lab'):
        return tab_free_count(vision, screen if screen is not None else vision.grab(), kind)
    return None


def _try_card(vision, screen, card, kind, dry_run, free_before=None):
    sig = _signature(screen, card)
    if sig in _state['skip_rows']:
        return False
    y1, y2 = card
    tap((LIST_X[0] + LIST_X[1]) // 2, (y1 + y2) // 2)
    time.sleep(1.5)
    window = vision.grab()
    # With no builder free the row only selects the building (no window): never "confirm" there.
    if not vision.match_template(window, 'upgrade_window_close', 0.55, region=WINDOW_CLOSE_REGION):
        _log(f'{kind}: row at y={y1} opened no upgrade window')
        tap(*SAFE_TAP)
        time.sleep(0.6)
        return False
    import smart
    if planner.block_hero_upgrade(smart.config(), vision, window):   # Smart page: no hero upgrades in a war
        _close_window(vision)
        return False
    confirm = _green_confirm(vision, window)
    if not confirm:
        _state['skip_rows'].add(sig)    # crafting station, max level, ... : skip this session
        _log(f'{kind}: row at y={y1} has no affordable Confirm, window saved to {_save(window, "skip")}')
        _close_window(vision)
        return False
    if dry_run:
        _log(f'{kind}: dry run, would confirm at {confirm}')
        _close_window(vision)
        return True
    tap(*confirm)
    time.sleep(1.5)
    after = vision.grab()
    if vision.match_template_region(WINDOW_CLOSE_REGION, 'upgrade_window_close', 0.55):
        # Still open: a follow-up (gems / not enough resources). Never buy with gems.
        _log(f'{kind}: confirm did not go through, saved {_save(after, "stuck")}')
        _close_window(vision)
        return False
    close_menu(vision)
    time.sleep(1.0)
    # Success check as in MyBot: the free counter must have dropped.
    if free_before is not None and kind != 'equipment':
        now = _free_count(vision, kind)
        if now is not None and now >= free_before:
            _state['skip_rows'].add(sig)
            _log(f'{kind}: counter did not drop ({free_before} -> {now}), upgrade not started')
            return False
    _log(f'{kind}: upgrade started')
    return True



# Builder timers for Telegram /builders (issue #14): snapshot the in-progress
# rows of the Builders tab into builders_info.json, keyed by profile, so the
# remote can report when each builder becomes free per account.
_KNOWN_TITLES = (
    'Archer Queen', 'Barbarian King', 'Grand Warden', 'Royal Champion',
    'Minion Prince', 'Dragon Duke', 'Clan Castle', 'Blacksmith',
    'Hero Hall', 'Army Camp', 'Barracks', 'Dark Barracks',
    'Spell Factory', 'Dark Spell Factory', 'Laboratory', 'Pet House',
    'Workshop', 'Town Hall', 'Gold Storage', 'Elixir Storage',
    'Dark Elixir Storage', 'Gold Mine', 'Elixir Collector',
    'Dark Elixir Drill', 'Scattershot', 'Firespitter', 'Cannon',
    'Archer Tower', 'Mortar', 'Air Defense', 'Wizard Tower',
    'Air Sweeper', 'Hidden Tesla', 'Bomb Tower', 'X-Bow',
    'Inferno Tower', 'Eagle Artillery', 'Monolith', 'Spell Tower',
    'Ricochet Cannon', 'Multi Archer Tower', 'Multi Gear Tower',
    'Builder Hut', 'Crafting Station', 'Wall',
)


def _progress_rows(screen):
    """[(y1, y2), ...] of in-progress rows at the top of the Build menu.

    Rows are green only while under ~1 day is left; longer upgrades are
    dark brown, so a green-only scan returns nothing once every upgrade
    passes a day. In-progress rows sit at a fixed pitch from the top of
    the list (first row y=68, pitch 49, height 42 at 1600x900) above the
    "Suggested upgrades" header; suggested rows are light brown.
    Candidates are confirmed by OCR in the caller.
    """
    rows = []
    y = 68
    while y + 42 < LIST_Y[1] and len(rows) < 7:
        band = screen[y + 5:y + 37, 1250:1450].astype(int)  # BGR
        b, g, r = band[..., 0], band[..., 1], band[..., 2]
        green = float(((g > 90) & (g > b + 25) & (g > r + 25)).mean())
        dark = float(((r > 35) & (r < 120) & (g > 20) & (g < 95)
                      & (b > 10) & (b < 85) & (r > g) & (g > b)).mean())
        if green > 0.3 or dark > 0.3:
            rows.append((y, y + 42))
        else:
            break
        y += 49
    return rows


def _parse_time_left(text):
    """Parse an OCR'd '3h49m' / '2d22h' fragment into seconds, or None.

    Tolerates the misreads this font produces: a bare trailing number
    ('3h49' = 3h49m, '2d22' = 2d22h), a unit read as a digit ('15h285'
    = 15h28m, the 5 is the M), a unit read as 4 ('3h449m' = 3h49m), and
    a stray leading token from the builder portrait ('3 1d1').
    """
    text = text.lower().replace('i', '1').replace('l', '1')
    # Stray leading token: builder portrait read as a digit ('3 1d1').
    text = re.sub(r'^\s*\d+\s+(?=\d+\s*[dhms])', '', text)
    text = re.sub(r'[^0-9dhms]', ' ', text)
    pairs = [(int(n), u, False) for n, u in re.findall(r'(\d+)\s*([dhms])', text)]
    if not pairs:
        return None
    # Bare number after the last unit: the next smaller unit.
    tail = re.search(r'[dhms]\s*(\d+)\s*$', text.strip())
    if tail:
        nxt = {'d': 'h', 'h': 'm', 'm': 's'}.get(pairs[-1][1])
        if nxt:
            pairs.append((int(tail.group(1)), nxt, True))
    total, seen = 0, set()
    for num, unit, bare in pairs:
        if unit in seen:
            continue
        seen.add(unit)
        limit = {'d': 60, 'h': 24, 'm': 60, 's': 60}[unit]
        # '449m': the leading 4 is a misread H, drop it. Bare '285' after
        # '15h': the trailing 5 is a misread M, drop that instead.
        while num >= limit and num >= 100:
            num = int(str(num)[:-1]) if bare else int(str(num)[1:])
        if num >= limit and unit != 'd' and num >= 10:
            num = int(str(num)[:-1])
        total += num * {'d': 86400, 'h': 3600, 'm': 60, 's': 1}[unit]
    return total if total > 0 else None


def _ocr_white_text(roi, cfg, scales=(2, 3, 4), vmin=190, smax=90):
    """OCR white text on a coloured row at several upscales; list of reads."""
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    mask = ((hsv[..., 2] > vmin) & (hsv[..., 1] < smax)).astype(np.uint8) * 255
    reads = []
    for fx in scales:
        img = cv2.resize(255 - mask, None, fx=fx, fy=fx,
                         interpolation=cv2.INTER_CUBIC)
        img = cv2.copyMakeBorder(img, 16, 16, 16, 16,
                                 cv2.BORDER_CONSTANT, value=255)
        reads.append(planner._ocr(img, cfg).strip())
    return reads


def _canonical_title(text):
    """Map a garbled OCR title to the known English game name, or None.

    The game font is small-caps, so Tesseract returns mixed case with
    dropped/merged letters ('ARCHeRQueen', 'RovalCHaMpionN'). Letters
    only, so case and a missing space do not matter; a weak match is
    accepted only with a clear margin over the runner-up.
    """
    t = re.sub(r'[^a-z]', '', str(text).lower().replace('ﬂ', 'fl')
               .replace('ﬁ', 'fi'))
    if len(t) < 3:
        return None
    scored = sorted(
        ((difflib.SequenceMatcher(
            None, t, re.sub(r'[^a-z]', '', name.lower())).ratio(), name)
         for name in _KNOWN_TITLES), reverse=True)
    best, name = scored[0]
    floor = 0.75 if len(t) < 6 else 0.58
    if best >= floor and best - scored[1][0] >= 0.12:
        return name
    return None


def _read_time_left(screen, card):
    """Seconds left on an in-progress row, OCR of the right side, or None."""
    y1, y2 = card
    cfg = '--psm 7 -c tessedit_char_whitelist=0123456789dhmDHM'
    candidates = []

    def collect(reads):
        for text in reads:
            value = _parse_time_left(text)
            if value:
                # The stray portrait digit must not count as a digit.
                clean = re.sub(r'^\s*\d+\s+(?=\d+\s*[dhmsDHM])', '', text)
                candidates.append(
                    (value, sum(c.isdigit() for c in clean)))

    # 1475: before the clock icon; 1495: past the builder portrait,
    # which otherwise eats the thin '1' in '3H 1M' / '1d 11H'.
    for x1 in (1475, 1495):
        roi = screen[y1 + 4:y2 - 4, x1:1555]  # row borders pollute OCR
        if roi.size == 0:
            continue
        collect(_ocr_white_text(roi, cfg, scales=(2, 3)))
        collect(_ocr_white_text(roi, cfg, scales=(3,), vmin=150, smax=110))
    if not candidates:
        # Fallback: wider ROI and other white masks. A progress-fill
        # boundary crossing the digits can fragment the primary mask.
        for x1, x2, vmin, smax in ((1440, 1560, 150, 110),
                                   (1475, 1560, 220, 70),
                                   (1440, 1555, 190, 90)):
            roi = screen[y1 + 4:y2 - 4, x1:x2]
            if roi.size == 0:
                continue
            collect(_ocr_white_text(roi, cfg, scales=(2, 3),
                                    vmin=vmin, smax=smax))
    if not candidates:
        return None
    votes, digits = {}, {}
    for value, ndigits in candidates:
        votes[value] = votes.get(value, 0) + 1
        digits[value] = max(digits.get(value, 0), ndigits)
    best = max(votes, key=votes.get)
    if votes[best] == 1 and len(candidates) > 2:
        values = sorted(v for v, _ in candidates)
        return values[len(values) // 2]
    # Dropped-digit reads are smaller and shorter: a larger candidate
    # with more digits and at least two votes is the real reading.
    challengers = [v for v in votes if v > best and votes[v] >= 2
                   and digits[v] > digits[best]]
    return max(challengers) if challengers else best


def _read_row_title(screen, card):
    y1, y2 = card
    roi = screen[y1 + 4:y2 - 4, 1185:1420]  # borders off, ends before portrait
    if roi.size == 0:
        return ''
    # No whitelist: it eats the space between words ('BarbarianKing');
    # a stricter white mask reads some rows better ('Clan Castle').
    reads = [r for r in _ocr_white_text(roi, '--psm 7', scales=(2, 3)) if r]
    reads += [r for r in _ocr_white_text(roi, '--psm 7', scales=(3,),
                                         vmin=220, smax=70) if r]
    if not reads:
        return ''
    votes = {}
    for read in reads:
        canon = _canonical_title(read)
        if canon:
            votes[canon] = votes.get(canon, 0) + 1
    if votes:
        return max(votes, key=votes.get)
    # Unknown name: prefer the read with the most letters.
    return max(reads, key=lambda r: sum(c.isalpha() for c in r))


def _builders_info_path():
    try:
        from utils.runtime_paths import resolve_writable_path
        return str(resolve_writable_path('builders_info.json'))
    except Exception:
        return os.path.join(os.environ.get('APP_LAUNCH_DIR') or os.getcwd(),
                            'builders_info.json')


def _save_builder_info(cfg, screen, free, vision=None):
    """Snapshot busy builders for Telegram /builders; never breaks upgrades."""
    try:
        profile = None
        try:
            import main
            profile = main.active_profiles[main.current_profile_index]
        except Exception:
            profile = cfg.get('START_PROFILE')
        if not profile:
            return
        if vision is not None:
            time.sleep(2.0)  # let the menu animation settle before OCR
            screen = vision.grab()
        now = time.time()
        items = []
        for card in _progress_rows(screen):
            title = _read_row_title(screen, card)
            low = title.lower()
            # The "Suggested upgrades" header (or anything below it) ends
            # the in-progress block; it is dark like a long upgrade row.
            if 'uggest' in low or 'other' in low or len(items) >= 6:
                break
            left = _read_time_left(screen, card)
            if left is None and (not title or 'upgrade' in low):
                break
            # Never null a read time just because the title OCR came back
            # empty in this snapshot: the merge below restores the title,
            # and the finish time is inherited on a transient OCR failure.
            items.append({'title': title or '?',
                          'finish_at': now + left if left else None})
        path = _builders_info_path()
        data = {}
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
        except Exception:
            pass
        # Keep finish times stable between snapshots: a row matching the
        # previous snapshot keeps the earlier finish when readings differ
        # by <20 minutes, an unread title inherits the previous one, and
        # a transient unread time inherits the last known finish.
        prev_info = data.get(profile) or {}
        prev = prev_info.get('items') or []
        used = set()
        for idx, item in enumerate(items):
            match = None
            for j, old_item in enumerate(prev):
                if j in used:
                    continue
                ratio = difflib.SequenceMatcher(
                    None, item['title'].lower(),
                    str(old_item.get('title', '')).lower()).ratio()
                if ratio >= 0.6 and (match is None or ratio > match[0]):
                    match = (ratio, j)
            if match is None and idx < len(prev) and idx not in used \
                    and item['title'] == '?':
                match = (0.0, idx)
            if match is not None:
                used.add(match[1])
                old_item = prev[match[1]]
                if item['title'] == '?' and old_item.get('title'):
                    item['title'] = old_item['title']
                old_finish = old_item.get('finish_at')
                if old_finish and item['finish_at'] and \
                        abs(old_finish - item['finish_at']) < 1200:
                    item['finish_at'] = old_finish
                elif old_finish and not item['finish_at'] and \
                        old_finish > now and \
                        now - (prev_info.get('updated_at') or 0) < 7200:
                    item['finish_at'] = old_finish
        data[profile] = {'updated_at': now, 'free': free, 'items': items}
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
        _log(f'builders snapshot: free={free}, busy={len(items)}')
    except Exception as e:
        _log(f'builders snapshot failed: {e.__class__.__name__}: {e}')


def run_tab(vision, cfg, kind, free=None, dry_run=False, snapshot_free=None):
    """Start up to `free` upgrades from one tab. Returns how many were started.

    For builders, `free` is the count upgrades may use after applying the
    reserve, while `snapshot_free` is the raw counter reported by /builders.
    A builders count of None means the counter could not be read: snapshot
    that unknown state, but never fall back to starting upgrades, which
    could spend builders the user explicitly reserved.
    """
    _state['next_run'][kind] = time.time() + planner.interval(cfg, INTERVAL_SECONDS)
    if not open_menu(vision):
        _log('Build menu did not open')
        return 0
    tap(*TABS[kind])
    time.sleep(1.2)
    screen = vision.grab()
    if kind == 'builders':
        _save_builder_info(cfg, screen,
                           free if snapshot_free is None else snapshot_free,
                           vision)
        if free is None:
            _log('builders: free-builder counter could not be read; '
                 'skipping upgrades so reserved builders stay free')
            close_menu(vision)
            return 0
    elif free is None:
        free = tab_free_count(vision, screen, kind) if kind in ('lab', 'pets', 'bb_lab') else MAX_PER_RUN
    if not free:
        _log(f'{kind}: nothing free')
        close_menu(vision)
        return 0
    started = 0
    tried_y = set()            # rows already opened in this run (some rows animate, e.g. crafting)
    scrolled = 0
    for _scroll in range(MAX_SCROLLS + 4):
        for card in planner.order_cards(cfg, screen, find_cards(screen)):
            key_y = (scrolled, card[0] // 20)
            if (not card_affordable(screen, card) or key_y in tried_y
                    or _signature(screen, card) in _state['skip_rows']
                    or not planner.card_allowed(cfg, kind, screen, card)):
                continue
            tried_y.add(key_y)
            free_before = None if dry_run else _free_count(vision, kind, screen)
            if _try_card(vision, screen, card, kind, dry_run, free_before):
                started += 1
                if dry_run or started >= min(free, MAX_PER_RUN):
                    close_menu(vision)
                    return started
            # Closing an upgrade window also closes the Build menu: reopen it on the same tab
            # and rescan from the top (the list changes after an upgrade starts).
            if not open_menu(vision):
                return started
            tap(*TABS[kind])
            time.sleep(1.2)
            for _ in range(scrolled):
                swipe(*SCROLL, duration=500)
                time.sleep(0.8)
            screen = vision.grab()
            break
        else:
            if scrolled >= MAX_SCROLLS:
                break
            swipe(*SCROLL, duration=500)
            scrolled += 1
            time.sleep(1.0)
            screen = vision.grab()
            continue
    close_menu(vision)
    if not started:
        _log(f'{kind}: no affordable upgrade found')
    return started


def run_bb(vision, cfg, dry_run=False):
    """Builder Base upgrades (call while on the Builder Base)."""
    total = 0
    if due(cfg, 'bb_builders'):
        free = vision.read_builders_free()
        reserve = int(cfg.get('BB_KEEP_BUILDERS', 0) or 0)       # GitHub issue 4: keep some free
        free = None if free is None else max(0, free - reserve)
        if free:
            total += run_tab(vision, cfg, 'bb_builders', free, dry_run)
        else:
            _state['next_run']['bb_builders'] = time.time() + INTERVAL_SECONDS
    if due(cfg, 'bb_lab'):
        total += run_tab(vision, cfg, 'bb_lab', None, dry_run)
    if due(cfg, 'bb_walls') and not dry_run:
        # NEW (GitHub issue 4): Builder Base walls, like the home village ones: when the gold or
        # elixir storage is 90 % full and a builder is free (the builders kept free count: they are
        # kept "e.g. for walls"). Tested live 12 Dec: 1 wall, 192,000 Builder Gold.
        # FIX (19 Dec, GitHub issue 4: "doesn't check my Elixir and Gold after every loop"): this waited
        # the 30-minute upgrade interval, so in Builder Base only mode 6 of 8 loops never looked. The
        # check is only two numbers (the Build menu opens once one of them is enough): every visit.
        _state['next_run']['bb_walls'] = time.time() + 60
        if (vision.read_builders_free() or 0) > 0:
            import adb as adb_module
            import walls
            try:
                walls.upgrade_walls(adb_module, vision, walls.SHARED_STATS, cfg, village='bb')
            except Exception as e:
                _log(f'Builder Base walls failed: {e.__class__.__name__}: {e}')
                close_menu(vision)
        else:
            _log('Builder Base walls: no free builder')
    return total


def run(vision, cfg, dry_run=False):
    """Run every enabled tab. Builders use the home-screen free-builder counter."""
    total = 0
    planner.note_home_screen(cfg, vision)
    if due(cfg, 'builders'):
        raw_free = vision.read_builders_free()
        reserve = int(cfg.get('AUTO_UPGRADE_KEEP_BUILDERS', 0) or 0)
        free = None if raw_free is None else max(0, raw_free - reserve)
        # Open the tab even with 0 usable builders so /builders stays fresh.
        # Report the raw counter; only upgrades see the reserve subtracted.
        total += run_tab(vision, cfg, 'builders', free, dry_run,
                         snapshot_free=raw_free)
    for kind in ('lab', 'pets', 'equipment'):
        if due(cfg, kind):
            total += run_tab(vision, cfg, kind, None if kind != 'equipment' else 1, dry_run)
    return total
