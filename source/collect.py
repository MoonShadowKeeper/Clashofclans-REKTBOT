# collect.py - collect resources, the loot cart and the gem box (new module, Pro feature).
#
# MyBot PHMOD: Collect.au3 / CheckTombs.au3 / the loot cart. Re-implemented on our 1600x900 home view:
#   * full collectors show a gold / elixir / dark elixir bubble; tapping a bubble collects that
#     collector (templates/collect/collect_bubble_*.png, matched in colour so the three never mix).
#   * the loot cart shows a "Collect" label; tapping the cart opens a window with a Collect button.
#   * a gem box / gem mine shows a blue gem bubble.
# Each bubble is tapped once per pass; the pass repeats until nothing is left (max 3 passes).
import os
import time

import cv2

from adb import swipe, tap

BUBBLES = ('collect_bubble_gold', 'collect_bubble_elixir', 'collect_bubble_dark', 'collect_bubble_gem')
BUBBLE_THRESHOLD = 0.78
# HUD panels (x1, y1, x2, y2) masked out of the search.
HUD = ((0, 0, 360, 320), (1230, 0, 1600, 330), (0, 380, 160, 660), (0, 700, 340, 900),
       (340, 780, 820, 900), (1270, 380, 1600, 900))
CART_LABEL_TO_CART_DY = 40
CART_WINDOW_REGION = (500, 500, 1100, 800)
INTERVAL_SECONDS = 600
SAFE_TAP = (1544, 578)        # fixed_points.SAFE_CLOSE_POINT: empty ground, deselects buildings

_state = {'next_run': 0.0}


def _log(msg):
    print(f'[COLLECT] {msg}')


def due(cfg):
    return bool(cfg.get('COLLECT_RESOURCES', False)) and time.time() >= _state['next_run']


def _find_all(vision, screen, key, threshold=BUBBLE_THRESHOLD):
    tpl = vision.colour_templates.get(key) if hasattr(vision, 'colour_templates') else None
    if tpl is None:
        path = os.path.join('templates', 'collect', f'{key}.png')
        if not os.path.exists(path):      # optional template (e.g. the BB cart before it is cut)
            return []
        tpl = cv2.imread(path)
        if tpl is None:
            return []
        if not hasattr(vision, 'colour_templates'):
            vision.colour_templates = {}
        vision.colour_templates[key] = tpl
    search = screen.copy()
    for x1, y1, x2, y2 in HUD:
        search[y1:y2, x1:x2] = 0
    import zoomnorm                       # scenery that zooms out less than the reference
    res, tpl = zoomnorm.match_world(search, tpl, threshold)
    h, w = tpl.shape[:2]
    hits = []
    while len(hits) < 20:
        _mn, score, _ml, loc = cv2.minMaxLoc(res)
        if score < threshold:
            break
        hits.append((loc[0] + w // 2, loc[1] + h // 2))
        res[max(0, loc[1] - h):loc[1] + h, max(0, loc[0] - w):loc[0] + w] = -1
    return hits


def _collect_cart(vision, screen):
    label = _find_all(vision, screen, 'collect_label', 0.75)
    if not label:
        return False
    x, y = label[0]
    tap(x, y + CART_LABEL_TO_CART_DY)
    time.sleep(1.5)
    window = vision.grab()
    button = vision.match_template(window, 'collect_cart_button', 0.8, region=CART_WINDOW_REGION)
    if button:
        tap(*button)
        _log('Loot cart collected')
    else:
        os.makedirs('logs', exist_ok=True)
        path = os.path.join('logs', f"loot_cart_{time.strftime('%H-%M-%S')}.png")
        cv2.imwrite(path, window)
        _log(f'Loot cart window not recognised, saved {path}')
    time.sleep(1.0)
    _close_popup(vision)
    return True


def _deselect(vision):
    """A tap on a collector whose storage is full selects the building instead: tap empty space so
    the next tap cannot land on its info bar (Lab Assistant, Upgrade, ...), and close any window."""
    tap(*SAFE_TAP)
    time.sleep(0.5)
    _close_popup(vision)


BB_BUBBLES = ('collect_bubble_bb_gold', 'collect_bubble_bb_elixir')


_bb_cart_handled = {'at': 0.0, 'collected': False}


def run_bb(vision):
    """Builder Base collectors (one tap per type, like the home village).

    FIX (16 Dec, GitHub issue 4 screenshots: "opens the Elixir Cart but closes it almost immediately"):
    a full Elixir Cart carries the same purple bubble as an elixir collector (matched at 0.78+ on the
    reporter's screen), so this tap opened the cart window and the deselect tap closed it again. When
    the cart window opens here, the cart is collected and its window closed properly."""
    taps = 0
    for key in BB_BUBBLES:
        hits = _find_all(vision, vision.grab(), key)
        if hits:
            tap(*hits[0])
            taps += 1
            time.sleep(0.8)
            window = _wait_cart_window(vision, 2.0)
            if window is not None:
                _log('That bubble was the Elixir Cart')
                _bb_cart_handled.update(at=time.time(), collected=_cart_from_window(vision, window))
                continue
            _deselect(vision)
    if taps:
        _log(f'Builder Base: collected {taps} resource type(s)')
    return taps


# Builder Base Elixir Cart (GitHub issue 4, 10 Dec; checked live 11 Dec). A small wooden cart on the
# top edge of the map. It fills with a "Defense Reward" for every attack started; tapping it opens an
# "Elixir Cart" window whose Collect button is green when there is something in it and grey when not.
# The bot's zoom-out plus corner drags (builder_base.BB_CORNER_PANS) always put the map in the same
# place (two runs differed by 0.9 of 255), with the cart at BB_CART_POINT.
BB_CART_POINT = (1007, 157)
BB_CART_TITLE_REGION = (560, 50, 1040, 140)
BB_CART_COLLECT = (1078, 722, 1276, 796)     # the Collect button of the cart window
BB_CART_CLOSE = (1340, 88)
BB_CART_HUD = ((0, 0, 400, 320), (1230, 0, 1600, 330), (0, 380, 160, 660), (0, 650, 340, 900),
               (340, 780, 820, 900), (1270, 380, 1600, 900))


BB_CART_ART_REGION = (250, 560, 640, 880)    # the cart picture at the bottom left of the window
BB_CART_WAIT = 5.0                           # s: a slow emulator draws the window after its zoom-in


def _cart_window_open(vision, screen=None):
    """FIX (15 Dec, GitHub issue 4: "opens the Elixir Cart but closes it almost immediately"): only the
    "Elixir Cart" title was checked, which is text (another game language, or a window still zooming
    in, fails it), and the bot then closed the window. The cart picture in the window has no text: it
    scores 1.0 / 0.996 on a full and an empty cart and at most 0.47 on 1028 other screens."""
    screen = vision.grab() if screen is None else screen
    if vision.match_template(screen, 'bb_cart_title', 0.8, region=BB_CART_TITLE_REGION):
        return True
    return bool(vision.match_template(screen, 'bb_cart_art', 0.75, region=BB_CART_ART_REGION))


def _wait_cart_window(vision, seconds=BB_CART_WAIT):
    """The screen once the cart window is open, or None after `seconds`."""
    end = time.time() + seconds
    while True:
        screen = vision.grab()
        if _cart_window_open(vision, screen):
            time.sleep(0.4)                  # let the window finish drawing before reading Collect
            return vision.grab()
        if time.time() >= end:
            return None
        time.sleep(0.5)


def _cart_collect_green(screen):
    x1, y1, x2, y2 = BB_CART_COLLECT
    hsv = cv2.cvtColor(screen[y1:y2, x1:x2], cv2.COLOR_BGR2HSV)
    return float(((hsv[..., 0] >= 35) & (hsv[..., 0] <= 85) & (hsv[..., 1] > 110)).mean()) > 0.35


def _find_bb_cart(vision, screen):
    tpl = vision.templates.get('bb_elixir_cart')
    if not tpl:
        return None
    img = tpl['img']
    gray = cv2.cvtColor(screen, cv2.COLOR_BGR2GRAY)
    if img.ndim == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    res = cv2.matchTemplate(gray, img, cv2.TM_CCOEFF_NORMED)
    th, tw = img.shape[:2]
    for x1, y1, x2, y2 in BB_CART_HUD:
        res[max(0, y1 - th // 2):max(0, y2 - th // 2), max(0, x1 - tw // 2):max(0, x2 - tw // 2)] = -1
    _mn, score, _ml, loc = cv2.minMaxLoc(res)
    return (loc[0] + tw // 2, loc[1] + th // 2) if score >= 0.75 else None


def collect_bb_cart(vision):
    """Open the Builder Base Elixir Cart and collect it. Returns True when something was collected."""
    if time.time() - _bb_cart_handled['at'] < 30:
        return _bb_cart_handled['collected']        # run_bb just opened and collected it
    import builder_base
    from ui2_zoom import zoom_out
    # FIX (12 Dec, GitHub issue 4 log: "Elixir Cart did not open" once in ten visits): the first tap
    # can land while a collector is still selected (that tap only deselects it) or while the map is
    # still gliding. A second try puts the camera back and taps again.
    window = None
    for attempt in range(2):
        zoom_out()
        time.sleep(0.5)
        for pan in builder_base.BB_CORNER_PANS:
            swipe(*pan, duration=350)
            time.sleep(0.5)
        time.sleep(0.6)
        screen = vision.grab()
        # the cart's own bubble (when it is full) is the surest spot: the cart picture differs between
        # sceneries (0.42 on the green one, 16 Dec) and the map does not always end up in one place
        # FIX (19 Dec, GitHub issue 4): while someone attacks the Builder Base the cart's bubble shows two
        # crossed axes instead of the drop, and the cart was then never tapped.
        near = [h for key in ('collect_bubble_bb_elixir', 'collect_bubble_bb_axes')
                for h in _find_all(vision, screen, key)
                if abs(h[0] - BB_CART_POINT[0]) < 350 and abs(h[1] - BB_CART_POINT[1]) < 260]
        spot = (near[0] if near else None) or _find_bb_cart(vision, screen) or BB_CART_POINT
        tap(*spot)
        time.sleep(1.0)
        opened = _wait_cart_window(vision)
        if opened is not None:
            window = opened
            break
        window = vision.grab()
        _deselect(vision)
        time.sleep(0.5)
    else:
        os.makedirs('logs', exist_ok=True)
        path = os.path.join('logs', f"bb_cart_{time.strftime('%H-%M-%S')}.png")
        cv2.imwrite(path, window)
        _log(f'Builder Base Elixir Cart did not open, saved {path}')
        return False
    return _cart_from_window(vision, window)


def _cart_from_window(vision, window):
    """The cart window is open (`window` is its screen): collect when Collect is green, then close it."""
    collected = False
    if _cart_collect_green(window):
        x1, y1, x2, y2 = BB_CART_COLLECT
        tap((x1 + x2) // 2, (y1 + y2) // 2)
        time.sleep(1.5)
        collected = True
        _log('Builder Base Elixir Cart collected')
    else:
        _log('Builder Base Elixir Cart is empty')
    if _cart_window_open(vision):
        tap(*BB_CART_CLOSE)
        time.sleep(1.0)
    return collected



def run(vision, cfg):
    """Collect everything visible on the (zoomed-out) home village. Returns the number of taps.

    One tap per resource type: the game collects every collector of that type at once. A type
    whose bubbles stay after the tap has a full storage and is left alone."""
    _state['next_run'] = time.time() + INTERVAL_SECONDS
    taps = 0
    for key in BUBBLES:
        hits = _find_all(vision, vision.grab(), key)
        if not hits:
            continue
        tap(*hits[0])
        taps += 1
        time.sleep(0.8)
        _deselect(vision)
        left = _find_all(vision, vision.grab(), key)
        name = key.rsplit('_', 1)[1]
        if len(left) >= len(hits):
            _log(f'{name}: storage full, not collected')
        else:
            _log(f'{name}: collected from {len(hits) - len(left)} collector(s)')
    if cfg.get('COLLECT_LOOT_CART', True):
        _collect_cart(vision, vision.grab())
        _deselect(vision)
    return taps


def _close_popup(vision):
    """Close a window opened from the village (red X at the top right), if any."""
    for _ in range(2):
        x = vision.match_template_region((1100, 0, 1600, 200), 'upgrade_window_close', 0.8)
        if not x:
            return
        tap(*x)
        time.sleep(0.8)
