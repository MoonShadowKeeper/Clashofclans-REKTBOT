# attack/cards.py - every card of the battle bar used for what it is (NEW, 20 Dec).
#
# Before this, whatever a strategy did not place itself went in one way: every leftover spell on the
# Town Hall at once (a Clone there clones nothing, a Rage there runs out before any troop arrives),
# every leftover troop on one line, and cards that turned up later (event rewards, reinforcements
# after a damage threshold, cards beyond the right edge of a scrolling bar) only by chance.
#
# Now:
#   * every card has a role: troops by kind (tank, air, wall breaker, swarm, ranged, healer), siege
#     machines (air or ground) and spells (boosts on the troops, controls ahead of them, damage on the
#     core, Clone where the troops were dropped, Revive / Recall late);
#   * spells are queued with a delay that matches what they do and cast at the moment they are due,
#     on where the troops should be by then (they move from the drop line towards the Town Hall);
#     several copies of one spell are spread in time and to both sides of the troops' path;
#   * troops go in by role order: tanks, then wall breakers, then damage, then support and healers;
#   * the whole bar (every page of a scrolling bar) is read again every few seconds while the battle
#     runs, so a card that appears later is used too;
#   * the same spell can sit in two slots (the army's own and the Clan Castle's): both count.
import contextlib
import math
import time

import cv2

from adb import tap, tap_raw

REACH_SECONDS = 24          # how long troops take from the drop line to the Town Hall (rough)
SCAN_SECONDS = 18           # full bar scan while the battle runs (about 5 s each; reward picks scan at once)
MAP_CENTRE = (800, 430)
CARD_Y = 811                # card row of the battle bar (count labels are read on this row)
MAX_TAPS = 12

# ------------------------------------------------------------------ roles
AIR_TANK = {'troop_lava_hound', 'troop_ice_hound', 'event_lavaloon'}
TANK = {'troop_giant', 'troop_super_giant', 'troop_golem', 'troop_pekka', 'troop_yeti', 'troop_titan',
        'troop_meteor_golem', 'event_icegolem', 'event_witchgolem', 'event_giantgiant', 'event_mecha',
        'event_elephantrider'}
WALL_BREAKER = {'troop_wall_breaker', 'troop_super_wall_breaker', 'event_ramrider'}
AIR = {'troop_dragon', 'troop_bdragon', 'troop_edragon', 'troop_super_dragon', 'troop_inferno_dragon',
       'troop_dragon_rider', 'troop_balloon', 'troop_rocket_balloon', 'troop_minion', 'troop_super_minion',
       'event_azuredragon', 'event_goldendragon', 'event_iceminion'}
HEALER = {'troop_healer'}
SWARM = {'troop_archer', 'troop_barbarian', 'troop_goblin', 'troop_sneaky_goblin', 'troop_super_archer',
         'troop_super_barbarian', 'event_goblin', 'event_barcher', 'event_pumpkinbarbarian'}
RANGED = {'troop_wizard', 'troop_super_wizard', 'troop_witch', 'troop_super_witch', 'troop_bowler',
          'troop_super_bowler', 'troop_head_hunter', 'troop_druid', 'troop_thrower', 'troop_ruin_witch',
          'event_partywizard', 'event_broomwitch', 'event_giantthrower', 'event_totemthrower',
          'event_hogwizard', 'event_firecracker'}
AIR_SIEGE = {'siege_blimp', 'siege_slammer'}

# drop order and line width (px) per role
ROLE_ORDER = ('air_tank', 'tank', 'wall_breaker', 'air', 'melee', 'swarm', 'ranged', 'healer')
ROLE_WIDTH = {'air_tank': 120, 'tank': 140, 'wall_breaker': 70, 'air': 360, 'melee': 240,
              'swarm': 420, 'ranged': 300, 'healer': 100}
ROLE_PAUSE = {'tank': 1.5, 'air_tank': 1.5, 'wall_breaker': 1.0, 'healer': 0.0}


def troop_role(name):
    if name in AIR_TANK:
        return 'air_tank'
    if name in TANK:
        return 'tank'
    if name in WALL_BREAKER:
        return 'wall_breaker'
    if name in HEALER:
        return 'healer'
    if name in AIR:
        return 'air'
    if name in SWARM:
        return 'swarm'
    if name in RANGED:
        return 'ranged'
    return 'melee'


# spell: (target, first cast after the main drop in s, s between copies, px further than the troops)
#   troops - where the troops are by then          ahead - in front of them (defences they reach next)
#   entry  - where they were dropped (just inside)  core  - the Town Hall
SPELL_PLAN = {
    'spell_clone':        ('troops', 0.5, 0.8, 0),
    'spell_haste':        ('troops', 3, 5, 0),
    'spell_rage':         ('troops', 5, 6, 0),
    'spell_angry':        ('troops', 5, 6, 0),
    'spell_heal':         ('troops', 7, 6, 0),
    'spell_jump':         ('ahead', 4, 6, 90),
    'spell_invis':        ('ahead', 9, 5, 40),
    'spell_overgrowth':   ('ahead', 7, 8, 170),
    'spell_freeze':       ('ahead', 8, 6, 140),
    'spell_iceblock':     ('ahead', 8, 6, 140),
    'spell_totem':        ('ahead', 8, 6, 120),
    'spell_poison':       ('ahead', 9, 6, 150),
    'spell_skeleton':     ('ahead', 8, 5, 150),
    'spell_yellowcard':   ('ahead', 8, 6, 120),
    'spell_equake':       ('core', 1, 0.3, 0),
    'spell_zap':          ('core', 2, 0.3, 0),
    'spell_birthdayboom': ('core', 3, 1, 0),
    'spell_bats':         ('core', 9, 4, 0),
    'spell_revive':       ('troops', 16, 8, 0),
    'spell_recall':       ('troops', 18, 6, 0),
}
UNKNOWN_SPELL = ('troops', 6, 5, 0)
SIDE_SPREAD = (0, 90, -90, 150, -150)       # copies to both sides of the troops' path


def spell_plan(name):
    return SPELL_PLAN.get(name, UNKNOWN_SPELL)


# ------------------------------------------------------------------ battle state
_s = {'t0': None, 'th': None, 'side': None, 'centre': None, 'queue': [], 'last_scan': 0.0,
      'queued': {}, 'cast_on': {}, 'active': False, 'dead': set(), 'fails': {}, 'page': 0, 'where': {}, 'blind': {}}


def _log(msg):
    print(f'[CARDS] {msg}')


def reset():
    """Before every attack."""
    _s.update(t0=None, th=None, side=None, centre=None, queue=[], last_scan=0.0, queued={}, cast_on={},
              active=True, dead=set(), fails={}, page=0, where={}, at_start=True, patch={}, blind={},
              bar_end=None, shot=None, far=0)


def _in_battle(vision):
    try:
        return bool(vision.is_in_battle())
    except Exception:
        return True


@contextlib.contextmanager
def still(vision, frame):
    """Every check in this block looks at `frame` instead of taking its own screenshot. FIX (23 Dec,
    forum): one cast took seven screenshots; on a PC where one takes a second or more, the spells
    were only cast when the battle was nearly over."""
    own = 'grab' in vision.__dict__
    before = vision.__dict__.get('grab')
    vision.grab = lambda *a, **k: frame
    try:
        yield
    finally:
        if own:
            vision.grab = before
        else:
            del vision.grab


def _ready(vision, frame):
    """The battle runs and no reward window covers the map (both read from one screenshot)."""
    with still(vision, frame):
        return _in_battle(vision) and not _reward_open(vision)


def _dead_key(page, name, pos):
    """A card that did not take a drop: by name, or by place for a card without a picture."""
    return name if name else f'@{page}:{int(pos[0]) // 40}'


def stop():
    _s['active'] = False
    _s['queue'] = []


def started(seconds_ago=0.0):
    """The main troops went in (or `seconds_ago` they did)."""
    if _s['t0'] is None:
        _s['t0'] = time.time() - seconds_ago


def set_side(th, side_line, centre=None):
    """The attack side a strategy chose (otherwise the side nearest the Town Hall is used)."""
    if th:
        _s['th'] = (int(th[0]), int(th[1]))
    if side_line:
        _s['side'] = side_line
    if centre:
        _s['centre'] = (int(centre[0]), int(centre[1]))


def _context(vision):
    from attack.attacklogic import BASE_CENTRE, THREE_SIDES, closest_side_index, closest_point_on_line_with_margin
    th = _s['th'] or getattr(vision, 'last_th_pos', None) or BASE_CENTRE
    th = (int(th[0]), int(th[1]))
    side = _s['side'] or THREE_SIDES[closest_side_index(th, THREE_SIDES)]
    centre = _s['centre'] or closest_point_on_line_with_margin(th, side, 160)
    centre = (int(centre[0]), int(centre[1]))
    if _s['t0'] is None:
        _s['t0'] = time.time()
    return th, side, centre


def _lerp(a, b, t):
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def _towards(p, q, px):
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy) or 1.0
    step = min(px, d * 0.9)
    return p[0] + dx / d * step, p[1] + dy / d * step


def _sideways(p, axis_from, axis_to, px):
    dx, dy = axis_to[0] - axis_from[0], axis_to[1] - axis_from[1]
    d = math.hypot(dx, dy) or 1.0
    return p[0] - dy / d * px, p[1] + dx / d * px


def _safe(p, around=0):
    """A point not on a button or the troop bar (moved towards the middle of the map if needed).
    `around`: the taps are spread this far round it, so that area must be free too."""
    from attack.attacklogic import tap_is_safe
    q = (int(p[0]), int(p[1]))
    for _ in range(8):
        if all(tap_is_safe((q[0] + dx, q[1] + dy)) for dx in {-around, around} for dy in {-around, around}):
            return q
        q = tuple(int(v) for v in _towards(q, MAP_CENTRE, 40))
    return q


def _path(centre, th):
    """The way the army takes: from the drop to the Town Hall and, when that stands near the edge, on to
    the middle of the base. FIX (23 Dec): the path ended at the Town Hall; with one at the edge every Rage
    and Freeze would have stayed there while the troops flew on."""
    from attack.attacklogic import BASE_CENTRE
    if math.dist(centre, th) < 0.8 * math.dist(centre, BASE_CENTRE):
        return [centre, th, BASE_CENTRE]
    return [centre, th]


def _along(path, px):
    """(point, segment start, segment end) `px` pixels along `path`."""
    for a, b in zip(path, path[1:]):
        d = math.dist(a, b)
        if (px <= d or b is path[-1]) and d > 0:
            return _lerp(a, b, min(1.0, px / d)), a, b
        px -= d
    return path[-1], path[0], path[-1]


def spell_target(vision, name, copy_index=0, when=None):
    """Where the copy_index-th copy of spell `name` goes if cast at `when` (default: now)."""
    th, _side, centre = _context(vision)
    kind, _first, _gap, depth = spell_plan(name)
    when = time.time() if when is None else when
    progress = max(0.05, min(0.85, (when - _s['t0']) / REACH_SECONDS))
    path = _path(centre, th)
    length = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
    front = length * progress                    # px along the path
    if kind == 'core':
        ring = [(0, 0), (35, 0), (-35, 0), (0, 30), (0, -30)]
        dx, dy = ring[copy_index % len(ring)]
        return _safe((th[0] + dx, th[1] + dy))
    if kind == 'entry':
        front = min(depth, length * 0.9)
    elif kind == 'ahead':
        front += min(depth, (length - front) * 0.9)
    p, a, b = _along(path, front)
    return _safe(_sideways(p, a, b, SIDE_SPREAD[copy_index % len(SIDE_SPREAD)]))


def queue_spell(name, count, card=None, first=None):
    """Queue `count` more copies of a spell. `card` = (page, x) for a card without a picture. `first`:
    seconds after the main drop for the first one (default: SPELL_PLAN)."""
    count = int(count or 0)
    if count <= 0:
        return
    key = name if card is None else f'{name}@{card[0]}:{card[1]}'
    already = _s['queued'].get(key, 0)
    if already >= count:
        return
    _kind, usual, gap, _depth = spell_plan(name)
    first = usual if first is None else first
    t0 = _s['t0'] if _s['t0'] is not None else time.time()
    base = max(time.time(), t0 + first)
    for i in range(already, count):
        _s['queue'].append({'key': key, 'name': name, 'card': card, 'due': base + (i - already) * gap,
                            'copy': i})
    _s['queued'][key] = count
    _log(f'{count - already}x {name.replace("spell_", "")} planned ({_kind}, first in '
         f'{max(0, int(base - time.time()))} s)')


def pending():
    return bool(_s['queue'])


def overdue(seconds=0.0):
    """A queued spell should have been cast at least `seconds` ago."""
    now = time.time()
    return any(e['due'] + seconds <= now for e in _s['queue'])


# ------------------------------------------------------------------ the bar
def _page_cards(vision, frame=None):
    """(recognised cards {name: pos}, cards without a picture [(x, y, n, kind)]) of the bar page shown."""
    tabs = vision.detect_tabs() or {}
    try:
        from attack.lootmax import find_unknown_cards
        unknown = find_unknown_cards(vision, tabs, vision.grab() if frame is None else frame)
    except Exception:
        unknown = []
    return tabs, unknown


BAR_END_SECONDS = 15        # a card can still be added later: then the bar is tried again


def _go(vision, target):
    """Show bar page `target` (0 = the start). Each page is one measured swipe (attacklogic.scroll_bar);
    the page shown is remembered, so no swipe is spent when the bar is already there (a swipe plus
    its check costs about 1.5 s). False when the bar ends before that page."""
    from attack.attacklogic import scroll_bar
    if target == 0 and _s['page'] == 0 and _s.get('at_start'):
        return True                              # already there: no swipe
    if target < _s['page'] or target == 0:
        # back to the start by swiping until the bar stops moving: the page counter can be wrong after
        # a window covered the bar (review, 20 Dec), the start never is
        for _ in range(6):
            if not scroll_bar(vision, back=True):
                break
        _s['page'] = 0
        _s['at_start'] = True
    while _s['page'] < target:
        # FIX (23 Dec, live): every look for a card that was gone swiped a bar that has only one page
        # (4 s each, up to four times), and no troop went in meanwhile. The end is remembered for a while.
        end = _s.get('bar_end')
        if end and end[0] == _s['page'] and time.time() < end[1]:
            return False
        if not scroll_bar(vision):
            # a page further right was seen in this battle: the swipe was lost, the bar does not end here
            if _s['page'] >= _s.get('far', 0):
                _s['bar_end'] = (_s['page'], time.time() + BAR_END_SECONDS)
            return False
        _s['page'] += 1
        _s['far'] = max(_s.get('far', 0), _s['page'])
        _s['at_start'] = False
    return _s['page'] == target


def _rewind(vision):
    _go(vision, 0)


def _count(vision, pos, frame=None):
    # the small bar (80 %) sits lower: its cards are read on the row they were found on
    row = int(pos[1]) if getattr(vision, 'use_smallest_troop_bar_size', False) and pos[1] > 700 else CARD_Y
    n = vision.read_troop_count((int(pos[0]), row), vision.grab() if frame is None else frame)
    return int(n) if n and n > 0 else 0


def _spell_left(vision, pos, frame):
    """Copies left on a spell card. FIX (23 Dec): a number that could not be read counted as none, so
    such a spell was never planned. A card that still has its colours holds at least one: that one is
    cast, and the next look at the bar plans the next."""
    from attack.lootmax import _card_is_grey
    n = _count(vision, pos, frame)
    if n or _card_is_grey(frame, pos[0], CARD_Y) or _s['blind'].get(int(pos[0]) // 60, 0) >= 12:
        return n
    return 1


def count_spell(vision, name, pos, frame=None):
    """Copies of a spell on the bar page shown, over both of its slots. FIX (23 Dec, forum): only the
    best matching slot was counted, so the Clan Castle's Rage was planned after the own ones were gone."""
    frame = vision.grab() if frame is None else frame
    slots = (getattr(vision, 'tab_matches', {}) or {}).get(name) or [pos]
    return sum(_spell_left(vision, p, frame) for p in slots)


def plan_spells(vision, own, copies_after, more_pages=False):
    """Right after the main drop of a script: queue every spell card it does not use itself. `own` =
    {spell: copies the script drops}; more copies than that come `copies_after` s after the drop."""
    seen = set()
    for page in (_pages(vision) if more_pages else [0]):
        frame = vision.grab()
        with still(vision, frame):
            tabs, unknown = _page_cards(vision, frame)
        for name, pos in tabs.items():
            if not name.startswith('spell_') or name in seen:
                continue
            seen.add(name)
            _s['where'][name] = (page, int(pos[0]))
            queue_spell(name, count_spell(vision, name, pos, frame) - own.get(name, 0),
                        first=copies_after if own.get(name) else None)
        for x, _y, n, kind in unknown:
            if kind == 'spell':
                _queue_unknown(frame, page, x, n)


def plan_known_spells(tabs, counts):
    """Queue the spells of a bar that was read before the attack: no screenshot, so it costs nothing.
    FIX (23 Dec, forum): the built-in strategies planned their spells after the heroes and the siege
    machine; on a slow PC they were all late by then."""
    for name, pos in tabs.items():
        n = int((counts or {}).get(name, 0) or 0) if name.startswith('spell_') else 0
        if n > 0:
            _s['where'][name] = (0, int(pos[0]))
            queue_spell(name, n)
            counts[name] = 0


def _queue_unknown(frame, page, x, n):
    """Queue a spell card without a picture; its look is kept, to find it again when the bar moved."""
    key = f'spell_unknown@{page}:{x}'
    if key not in _s['patch']:
        _s['patch'][key] = frame[740:890, max(0, int(x) - 50):int(x) + 50].copy()
    queue_spell('spell_unknown', n + _s['cast_on'].get(key, 0), card=(page, x))


def _pages(vision):
    """Show every page of the battle bar in turn (yields its index), then go back to the first."""
    from attack.attacklogic import BAR_MAX_PAGES
    _go(vision, 0)
    page = 0
    try:
        while True:
            yield page
            if page >= BAR_MAX_PAGES or not _go(vision, page + 1):
                break
            page += 1
    finally:
        _go(vision, 0)


def _match_near(vision, name, x, frame=None):
    """Where the card `name` is near bar x (one template, one screenshot), or None."""
    tpl = (getattr(vision, 'tab_templates', {}) or {}).get(name)
    if not tpl:
        return None
    img = tpl['img']
    if getattr(vision, 'use_smallest_troop_bar_size', False):
        img = cv2.resize(img, None, fx=0.8, fy=0.8, interpolation=cv2.INTER_AREA)
    frame = vision.grab() if frame is None else frame
    x1, x2 = max(0, int(x) - 140), min(frame.shape[1], int(x) + 140)
    roi = frame[730:895, x1:x2]
    if roi.shape[0] < img.shape[0] or roi.shape[1] < img.shape[1]:
        return None
    _mn, score, _ml, loc = cv2.minMaxLoc(cv2.matchTemplate(roi, img, cv2.TM_CCOEFF_NORMED))
    if score < 0.8:
        return None
    return (x1 + loc[0] + img.shape[1] // 2, 730 + loc[1] + img.shape[0] // 2)


def _reward_open(vision):
    try:
        from attack.attacklogic import _reward_window_open
        return _reward_window_open(vision)
    except Exception:
        return False


def _drop_points(side, centre, role, n):
    from attack.attacklogic import _safe_points
    return _safe_points(side, centre, ROLE_WIDTH.get(role, 280), max(1, min(int(n), 40)))


def drop_troops(vision, cards, label='still in the bar', page=0, frame=None):
    """Drop troop cards [(name, pos, count)] by role: tanks first, support and healers last. A card
    whose count does not go down (the spot was refused) is tried on the other sides. `frame`: a
    screenshot taken just now."""
    from attack.attacklogic import THREE_SIDES, closest_point_on_line_with_margin, deploy_troop
    th, side, centre = _context(vision)
    others = [s for s in THREE_SIDES if s is not side]
    by_role = {}
    for name, pos, n in cards:
        by_role.setdefault(troop_role(name) if name else 'melee', []).append((name, pos, n))
    played = 0                                   # `frame`: the last screenshot, also used for the next check
    for role in ROLE_ORDER:
        group = by_role.get(role, [])
        for name, pos, n in group:
            if page == 0 and played and tick(vision, frame, limit=1):    # spells and leftovers take turns
                frame = _s.get('shot')
            frame = vision.grab() if frame is None else frame
            # FIX (20 Dec, live): drops went on the victory screen. FIX (23 Dec, review): and on a "Pick a
            # Reward!" window; the count then stayed the same and the card was given up for the battle.
            if not _ready(vision, frame):
                return played                    # the next look at the bar plays the rest
            spot = centre if role not in ('wall_breaker',) else closest_point_on_line_with_margin(th, side, 40)
            print(f'[DEPLOY] {n}x {(name or "card without a picture").replace("troop_", "").replace("event_", "")}'
                  f' ({role}) {label}')
            left = n
            for s, c in [(side, spot)] + [(o, closest_point_on_line_with_margin(th, o, 160)) for o in others]:
                pts = _drop_points(s, c, role, left)
                if not pts:
                    continue
                deploy_troop((int(pos[0]), CARD_Y if pos[1] > 700 else int(pos[1])), pts)
                played += len(pts)
                time.sleep(0.5)
                frame = vision.grab()
                before, left = left, _count(vision, pos, frame)
                if not left:
                    break
                if not _ready(vision, frame):
                    return played
                if left >= before:
                    # FIX (20 Dec, live): a count that does not go down is a misread or a card the game
                    # refuses; tapping it every scan left a used card selected ("Select a different
                    # unit") and kept the bar moving for the rest of the battle.
                    _s['dead'].add(_dead_key(page, name, pos))
                    print(f'[DEPLOY] That card still shows {left}: leaving it alone for this battle')
                    break
        if group and ROLE_PAUSE.get(role):
            time.sleep(ROLE_PAUSE[role])
            frame = None
    return played


def drop_siege(vision, pos, name, frame=None):
    from attack.attacklogic import closest_point_on_line_with_margin, place_siege, siege_deployed
    if siege_deployed(vision.grab() if frame is None else frame, pos[0]):
        return False                    # already out: tapping its card would use its ability
    th, side, _centre = _context(vision)
    point = _safe(closest_point_on_line_with_margin(th, side, 0))
    kind = 'air' if name in AIR_SIEGE else 'ground'
    print(f'[DEPLOY] {name.replace("siege_", "")} ({kind} siege machine) on the side nearest the Town Hall')
    return place_siege(vision, pos, [point], name)


def play_bar(vision, label='still in the bar'):
    """Read every page of the battle bar: troops, siege machines and heroes still there go in now
    (troops by role), spells are queued for their moment. Returns True when it did something."""
    if not _s['active'] or not _ready(vision, vision.grab()):
        return False
    from attack.attacklogic import hero_not_deployed, closest_point_on_line_with_margin
    _s['last_scan'] = time.time()
    th, side, _centre = _context(vision)
    did = False
    for page in _pages(vision):
        if page == 0:
            tick(vision)                         # spells do not wait for the bar to be read
        frame = vision.grab()
        with still(vision, frame):
            if not _in_battle(vision):
                break
            tabs, unknown = _page_cards(vision, frame)
        troops, heroes, stop = [], [], False
        for name, pos in tabs.items():
            if name.startswith('hero_'):
                if hero_not_deployed(frame, pos):
                    heroes.append((name, pos))
                continue
            if name.startswith('siege_') and name != 'siege_none':
                # FIX (22 Dec): a siege card shows no count, so the count check below skipped it every
                # time and a machine the game had refused was never tried again.
                if _dead_key(page, name, pos) not in _s['dead']:
                    placed = drop_siege(vision, (pos[0], CARD_Y), name, frame)
                    did = bool(placed) or did
                    if placed is None:
                        stop = True              # a reward window or the end: nothing more is tapped now,
                        break                    # the next scan looks again
                    _s['dead'].add(_dead_key(page, name, pos))      # one siege machine per battle
                continue
            n = count_spell(vision, name, pos, frame) if name.startswith('spell_') else _count(vision, pos, frame)
            if not n or _dead_key(page, name, pos) in _s['dead']:
                continue
            if name.startswith('spell_'):
                _s['where'][name] = (page, int(pos[0]))
                queue_spell(name, n + _s['cast_on'].get(name, 0))
            elif name == 'siege_none':
                if _dead_key(page, None, pos) not in _s['dead']:
                    troops.append((None, (pos[0], CARD_Y), n))   # a pale card (seen: reward troops), not a siege
            else:
                troops.append((name, pos, n))
        if stop:
            break
        for x, y, n, kind in unknown:
            if _dead_key(page, None, (x, y)) in _s['dead']:
                continue
            if kind == 'spell':
                _queue_unknown(frame, page, x, n)
            else:
                troops.append((None, (x, y), n))
        if troops:
            drop_troops(vision, troops, label, page)
            did = True
        for name, pos in heroes:
            if not _in_battle(vision):
                break
            point = _safe(closest_point_on_line_with_margin(th, side, 0))
            print(f'[DEPLOY] {name.replace("hero_", "")} was still in the bar - dropping it')
            tap(*pos)
            time.sleep(0.25)
            tap_raw(*point)
            time.sleep(0.6)
            did = True
        if did and _reward_open(vision):
            break
    _s['last_scan'] = time.time()                # the next full look counts from the end of this one
    return did


def _find_card(vision, entry, frame):
    """Show the page holding the queued spell's card. (position, copies, screenshot), or None when it
    is gone. The place seen in the last scan is tried first with one template (fast); only when the card
    is not there (a reward card added at the start moves every card one slot) are the pages searched."""
    from attack.attacklogic import BAR_MAX_PAGES
    name = entry['name']

    def show(page):
        """The screenshot of bar page `page` (a new one only when the bar had to move), or None."""
        nonlocal frame
        was, end = (_s['page'], _s.get('at_start')), _s.get('bar_end')
        if not _go(vision, page):
            if (_s['page'], _s.get('at_start')) != was or _s.get('bar_end') is not end:
                frame = vision.grab()            # the bar was touched
            return None
        if (_s['page'], _s.get('at_start')) != was:
            frame = vision.grab()
        return frame

    if entry['card'] is not None:
        # a card without a picture: found again by the look it had when it was planned, so a reward
        # card added at the start (every card moves one slot) does not make another card get tapped
        page, x = entry['card']
        if show(page) is None:
            return None
        patch = _s['patch'].get(entry['key'])
        if patch is not None and patch.size:
            x1, x2 = max(0, int(x) - 260), min(frame.shape[1], int(x) + 260)
            roi = frame[730:895, x1:x2]
            if roi.shape[0] >= patch.shape[0] and roi.shape[1] >= patch.shape[1]:
                _mn, score, _ml, loc = cv2.minMaxLoc(cv2.matchTemplate(roi, patch, cv2.TM_CCOEFF_NORMED))
                if score < 0.75:
                    return None
                x = x1 + loc[0] + patch.shape[1] // 2
        n = _count(vision, (x, CARD_Y), frame)
        return ((x, CARD_Y), n, frame) if n else None
    seen = _s['where'].get(name)
    if seen and show(seen[0]) is not None:
        hit = _match_near(vision, name, seen[1], frame)
        n = _spell_left(vision, hit, frame) if hit else 0
        if n:
            return hit, n, frame
    for page in range(BAR_MAX_PAGES + 1):            # no _pages(): it scrolls back when it ends
        if show(page) is None:
            return None
        with still(vision, frame):
            tabs = vision.detect_tabs() or {}
        if name in tabs:
            slots = (getattr(vision, 'tab_matches', {}) or {}).get(name) or [tabs[name]]
            for pos in slots:                        # the second slot when the first one is used up
                n = _spell_left(vision, pos, frame)
                if n:
                    _s['where'][name] = (page, int(pos[0]))
                    return pos, n, frame
    return None


def _give_up(key):
    left = [e for e in _s['queue'] if e['key'] == key]
    _s['queue'] = [e for e in _s['queue'] if e['key'] != key]
    _s['queued'][key] = max(0, _s['queued'].get(key, 0) - len(left))


def tick(vision, frame=None, limit=None):
    """Cast every queued spell that is due (call often while the battle runs; it costs nothing when none
    is). Leaves the bar on its first page. True when something was tapped.

    FIX (23 Dec, forum): one screenshot per spell now, used for every check of that cast.
    `limit`: at most this many casts. While the army goes in, spells and troops take turns: on a slow PC
    the next spell was always due by then, and the siege machine came 20-35 s after the troops."""
    if not _s['active'] or not overdue():
        return False
    frame = vision.grab() if frame is None else frame
    taken = time.time()
    if not _ready(vision, frame):
        return False
    done, tries, casts = False, {}, 0
    while limit is None or casts < limit:
        now = time.time()
        # at most twice each: the second time for the copies in the spell's other slot
        due = sorted((e for e in _s['queue'] if e['due'] <= now and tries.get(e['key'], 0) < 2),
                     key=lambda e: e['due'])
        if not due:
            break
        key, name = due[0]['key'], due[0]['name']
        tries[key] = tries.get(key, 0) + 1
        batch = [e for e in due if e['key'] == key]
        found = _find_card(vision, batch[0], frame)
        if found is None:
            # not found: used up, or hidden for a moment (a window over the bar). Look again a few
            # times before giving the spell up, and let a later scan plan it again.
            misses = _s['fails'].get('miss:' + key, 0) + 1
            _s['fails']['miss:' + key] = misses
            if misses <= 3:
                for e in batch:
                    e['due'] = time.time() + 3
            else:
                _log(f'{name.replace("spell_", "")}: its card is not in the bar any more')
                _give_up(key)
            frame, taken = vision.grab(), time.time()
            continue
        pos, before, shot = found
        if time.time() - taken > 1.0 and shot is frame:      # looked for a while: a window can be open now
            shot = vision.grab()
        frame = shot
        if not _ready(vision, frame):
            # FIX (20 Dec, live): a "Pick a Reward!" window opened during a cast; the taps meant for
            # the map would pick a reward instead. Everything waits until the battle loop picked it.
            for e in _s['queue']:
                e['due'] = max(e['due'], time.time() + 1)
            break
        points = [spell_target(vision, name, e['copy']) for e in batch]
        blind = not _count(vision, pos, frame)               # its number cannot be read: one copy, unchecked
        if blind:
            slot = int(pos[0]) // 60
            _s['blind'][slot] = _s['blind'].get(slot, 0) + 1
        done = True
        casts += 1
        tap(int(pos[0]), int(pos[1]))
        time.sleep(0.25)
        # no more taps than this slot holds: the other copies are in the second slot (the next round)
        for p in points[:max(1, before)]:
            tap_raw(*p)
            time.sleep(0.25)
        time.sleep(0.35)
        frame, taken = vision.grab(), time.time()
        after = 0 if blind else _count(vision, pos, frame)
        if after > before:                                   # a number never goes up: misread, so it was used
            after = max(0, before - len(points))
        kind = spell_plan(name)[0]
        if after >= before:
            # the spell was not used (card not selected, or the spot refused): try once more in a few
            # seconds a little further in, then leave it to the end-of-battle check
            fails = _s['fails'].get(key, 0) + 1
            _s['fails'][key] = fails
            if not _s.get('fail_saved'):
                _s['fail_saved'] = True
                try:
                    import os
                    os.makedirs('logs', exist_ok=True)
                    path = os.path.join('logs', f"spell_not_cast_{time.strftime('%H-%M-%S')}.png")
                    cv2.imwrite(path, frame)
                    _log(f'screen saved to {path} (card at {pos})')
                except Exception:
                    pass
            if fails <= 2:
                for e in batch:
                    e['due'] = time.time() + 3
                _log(f'{name.replace("spell_", "")} was not used ({before} -> {after}), trying again')
            else:
                _give_up(key)
                card = batch[0]['card']
                _s['dead'].add(_dead_key(card[0], None, (card[1], 0)) if card else _dead_key(0, name, pos))
                _log(f'{name.replace("spell_", "")} could not be cast, leaving it')
        else:
            cast = batch[:max(1, before - after)]
            _s['cast_on'][key] = _s['cast_on'].get(key, 0) + len(cast)
            _s['queue'] = [e for e in _s['queue'] if e not in cast]
            _log(f'{len(cast)}x {name.replace("spell_", "")} cast ({kind}) at {points[0]}, '
                 f'{time.time() - _s["t0"]:.0f} s after the troops')
        if not _ready(vision, frame):
            break
    moved = _s['page'] != 0 or not _s.get('at_start')
    _go(vision, 0)                                       # back to the first page
    _s['shot'] = None if moved else frame                # still what the screen shows
    return done


def wait(vision, seconds):
    """Wait `seconds` between two steps of an attack, casting a spell that comes due meanwhile (one at a
    time: the next step does not wait for all of them). True when one was cast."""
    until, done = time.time() + seconds, False
    while True:
        done = tick(vision, limit=1) or done
        left = until - time.time()
        if left <= 0:
            return done
        time.sleep(min(0.4, left))


def claim_reward(vision):
    """Pick the reward when the in-battle "Pick a Reward!" window is open. True when it was (the
    reward can add a card at the start of the bar: every card then sits one place further right)."""
    import fixed_points as fp
    if not fp.PICK_BATTLE_REWARD_ENABLED:
        return False
    screen = vision.grab()
    pick = vision.match_template(screen, 'pick_battle_reward', fp.PICK_BATTLE_REWARD_THRESHOLD,
                                 region=fp.PICK_BATTLE_REWARD_REGION)
    pick_end = None if pick else vision.match_template(
        screen, 'pick_end_battle_reward', fp.PICK_BATTLE_REWARD_THRESHOLD, region=fp.PICK_BATTLE_REWARD_REGION)
    if not pick and not pick_end:
        return False
    print('[BATTLE] Claiming In-Battle rewards')
    time.sleep(2)
    _s['bar_end'] = None                                     # a reward can add a card: look at every page again
    tap(*(fp.PICK_BATTLE_REWARD_TAP if pick else fp.PICK_END_BATTLE_REWARD_TAP))
    time.sleep(3)
    return True


def pick_waiting_reward(vision, tabs):
    """Between two steps of a strategy: pick a reward that is waiting. Returns `tabs`, moved along when
    the reward added a card. FIX (23 Dec): the window stayed open until the strategy was done, and no
    spell or siege machine could go in meanwhile."""
    frame = vision.grab()
    with still(vision, frame):
        if not _reward_open(vision) or not claim_reward(vision):
            return tabs
    frame = vision.grab()
    with still(vision, frame):
        now = vision.detect_tabs() or {}
    shifts = sorted(int(now[k][0]) - int(tabs[k][0]) for k in now if k in tabs)
    dx = shifts[len(shifts) // 2] if shifts else 0
    for name, (page, x) in list(_s['where'].items()):
        if page == 0:
            _s['where'][name] = (0, x + dx)
    return {k: now.get(k) or (int(p[0]) + dx, p[1]) for k, p in tabs.items()}


def fight(vision, attack, timeout, pause=None):
    """A whole battle for the modes with their own loop (war, ranked): `attack()` deploys, then the
    planned spells, rewards and late cards are played until the end screen. False when the battle did
    not end in `timeout` s. FIX (23 Dec): those loops only waited, so every spell the strategies had
    planned since 2.1.21 stayed in the bar."""
    reset()
    vision.last_th_pos = None
    vision.last_th_name = None
    begin = time.time()
    try:
        attack()
        started(seconds_ago=max(0.0, time.time() - begin - 4))
        try:
            play_bar(vision, 'left over or beyond the end of the bar')
        except Exception as e:
            print(f'[ATTACK] Cards left in the bar were not played: {e.__class__.__name__}: {e}')
        begin = time.time()
        while time.time() - begin < timeout:
            if callable(pause):
                pause()
            frame = vision.grab()
            with still(vision, frame):
                if vision.is_battle_end():
                    return True
                picked = claim_reward(vision)
            try:
                if picked:
                    play_bar(vision, 'from the reward')
                in_battle(vision, None if picked else frame)
            except Exception as e:               # a card that fails must not end the battle's handling
                print(f'[DEPLOY] Late cards not played: {e.__class__.__name__}: {e}')
            time.sleep(1.5)
        return False
    finally:
        stop()


def in_battle(vision, frame=None):
    """Called every loop of the battle wait: due spells, and a full bar scan every SCAN_SECONDS."""
    if not _s['active']:
        return
    try:
        tick(vision, frame)
        if time.time() - _s['last_scan'] >= SCAN_SECONDS:
            play_bar(vision, 'that appeared during the battle')
    except Exception as e:
        _log(f'check failed: {e.__class__.__name__}: {e}')
