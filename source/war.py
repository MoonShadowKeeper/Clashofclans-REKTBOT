# war.py - Clan War / CWL attacks (new module; neither Basic nor MyBot PHMOD has one).
#
# Flow (captured from the live game, 1600x900):
#   home village -> war button (crossed swords, left side) -> war map
#   -> header shows "Battle Day" and "Attacks remaining" -> the game labels one enemy base
#      "Recommended target" -> tap that base -> target popup -> "Attack!"
#   -> war battle (same troop bar as multiplayer, no Next button) -> chosen strategy deploys
#   -> battle end screen -> Return Home (back to the war map) -> war-map "Return Home".
# A war attack is spent the moment "Attack!" is pressed, so the whole feature is off by default
# (WAR_ATTACKS_ENABLED) and limited per war (WAR_MAX_ATTACKS).
#
# FIX (23 Dec, issue 17 "Wars dont work"):
#   * "No war attacks remaining" switched war attacks off until the app was restarted, for every
#     account. Now each account has its own state, and a new war is noticed by itself.
#   * the recommended target was only looked for on the first screen of the enemy map: now the map is
#     scrolled to its end.
#   * every reason for not attacking is written to the log.
import copy
import json
import os
import time

import numpy as np

import fixed_points as fp
from actions import click_point
from adb import swipe, tap
from attack import cards
from ui2_zoom import zoom_out

WAR_DEBUG = False
WAR_ICON_REGION = (0, 500, 220, 660)
WAR_HEADER_REGION = (600, 100, 1000, 200)
WAR_ATTACKS_LEFT_REGION = (550, 180, 1050, 280)
WAR_MAP_REGION = (180, 230, 1420, 890)
WAR_POPUP_ATTACK_REGION = (880, 600, 1150, 760)
WAR_RETURN_HOME_REGION = (0, 700, 260, 900)
RECOMMENDED_LABEL_TO_BASE_DY = -92      # label sits ~92 px under the base it belongs to
WAR_RECHECK_SECONDS = 1800               # look at the war map at most every 30 min
WAR_NO_ATTACKS_RECHECK_SECONDS = 3 * 3600   # all attacks used: the next war starts much later
WAR_COUNT_RESET_SECONDS = 24 * 3600         # a battle day is 24 h: older attacks belong to another war
WAR_MAP_SWIPE = (600, 700, 600, 330, 500)
WAR_MAP_MAX_SWIPES = 16                     # 30 bases took 11
BATTLE_TIMEOUT_SECONDS = 240

STATE_FILE = os.path.join('logs', 'war_state.json')     # attacks used, kept over a restart of the bot

_accounts = {}        # account -> {'next_check', 'attacks_done', 'first_attack'}
_loaded = {'done': False}


def _log(msg):
    print(f'[WAR] {msg}')


def _save():
    try:
        os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
        with open(STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump({k: [st['attacks_done'], st['first_attack']] for k, st in _accounts.items()}, f)
    except OSError as e:
        _log(f'The attack count could not be saved: {e}')


def _load():
    _loaded['done'] = True
    try:
        with open(STATE_FILE, encoding='utf-8') as f:
            for key, (done, first) in json.load(f).items():
                _accounts.setdefault(key, {'next_check': 0.0, 'attacks_done': int(done), 'first_attack': float(first)})
    except (OSError, ValueError, TypeError, AttributeError):
        pass


def _state():
    """The war state of the account being played."""
    if not _loaded['done']:
        _load()
    try:
        from smart.economy import _account
        key = _account()[0] or ''
    except Exception:
        key = ''
    st = _accounts.setdefault(key, {'next_check': 0.0, 'attacks_done': 0, 'first_attack': 0.0})
    if st['attacks_done'] and time.time() - st['first_attack'] >= WAR_COUNT_RESET_SECONDS:
        st['attacks_done'] = 0
    return st


def _find_target(vision, screen):
    """(x, y) of the "Recommended target" label, scrolling the enemy map down to its end."""
    x1, y1, x2, y2 = WAR_MAP_REGION
    for step in range(WAR_MAP_MAX_SWIPES + 1):
        label = vision.match_template(screen, 'war_recommended_target', 0.8, region=WAR_MAP_REGION)
        if label:
            return label
        if step == WAR_MAP_MAX_SWIPES:
            return None
        swipe(*WAR_MAP_SWIPE)
        time.sleep(1.0)
        now = vision.grab()
        moved = np.abs(now[y1:y2, x1:x2].astype(np.int16) - screen[y1:y2, x1:x2]).mean()
        if moved < 4:                       # the end of the map
            return None
        screen = now
    return None


def _war_button(vision):
    return vision.match_template_region(WAR_ICON_REGION, 'war_icon_home', 0.8)


def _go_home_from_war_map(vision):
    btn = vision.match_template_region(WAR_RETURN_HOME_REGION, 'war_return_home', 0.8)
    tap(*(btn or (104, 822)))
    for _ in range(20):
        time.sleep(1)
        if vision.is_home_village():
            return True
    return False


def due(cfg):
    if not cfg.get('WAR_ATTACKS_ENABLED', False):
        return False
    st = _state()
    if st['attacks_done'] >= int(cfg.get('WAR_MAX_ATTACKS', 2) or 2):
        return False
    return time.time() >= st['next_check']


def run(adb, vision, cfg, attack_modules, pause_if_needed=None):
    """Make one war attack if the war is on Battle Day and we have attacks left.

    Returns 'attacked', 'skipped' (nothing to do, home village restored) or 'RECOVERY'."""
    st = _state()
    st['next_check'] = time.time() + WAR_RECHECK_SECONDS
    btn = _war_button(vision)
    if not btn:
        _log('No war button on the home village (no war running, or this account is not in it), '
             f'next look in {WAR_RECHECK_SECONDS // 60} min')
        return 'skipped'
    tap(*btn)
    time.sleep(4)
    screen = vision.grab()
    if not vision.match_template(screen, 'war_battle_day', 0.8, region=WAR_HEADER_REGION):
        _log('War is not on Battle Day, skipping')
        return 'skipped' if _go_home_from_war_map(vision) else 'RECOVERY'
    if not vision.match_template(screen, 'war_attacks_remaining', 0.8, region=WAR_ATTACKS_LEFT_REGION):
        st['next_check'] = time.time() + WAR_NO_ATTACKS_RECHECK_SECONDS
        _log(f'No war attacks remaining, next look in {WAR_NO_ATTACKS_RECHECK_SECONDS // 3600} h')
        return 'skipped' if _go_home_from_war_map(vision) else 'RECOVERY'
    label = _find_target(vision, screen)
    if not label:
        _log('The game shows no "Recommended target" on the enemy map (nothing left worth attacking), skipping')
        return 'skipped' if _go_home_from_war_map(vision) else 'RECOVERY'
    target = (label[0], label[1] + RECOMMENDED_LABEL_TO_BASE_DY)
    _log(f'Recommended target at {target}')
    tap(*target)
    time.sleep(2)
    attack_btn = vision.match_template_region(WAR_POPUP_ATTACK_REGION, 'war_attack_button', 0.8)
    if not attack_btn:
        _log('Target popup has no Attack! button (attacked already or not allowed), skipping')
        return 'skipped' if _go_home_from_war_map(vision) else 'RECOVERY'

    strategy = str(cfg.get('WAR_ATTACK_STRATEGY') or cfg.get('SELECTED_ATTACK_STRATEGY') or 'edragon')
    module = attack_modules.get(strategy) or attack_modules['edragon']
    war_cfg = copy.copy(cfg)
    war_cfg['SELECTED_ATTACK_STRATEGY'] = strategy
    if cfg.get('WAR_CSV_SCRIPT'):
        war_cfg['CSV_ATTACK_SCRIPT'] = cfg['WAR_CSV_SCRIPT']
    _log(f'Attacking with {strategy}' + (f" ({war_cfg.get('CSV_ATTACK_SCRIPT')})" if strategy == 'csv' else ''))
    # counted before the tap: from here on the attack can be spent, whatever loads or crashes next
    if not st['attacks_done']:
        st['first_attack'] = time.time()
    st['attacks_done'] += 1
    st['next_check'] = 0.0                  # a second attack does not have to wait half an hour
    _save()
    tap(*attack_btn)
    deadline = time.time() + 30
    while time.time() < deadline and not vision.is_in_battle():
        time.sleep(1)
    if not vision.is_in_battle():
        _log('War battle screen did not load')
        return 'RECOVERY'
    # The battle camera starts zoomed in here (no home-village zoom-out before it): the strategies'
    # drop points assume the zoomed-out view, otherwise every troop tap lands in the red zone.
    zoom_out()
    time.sleep(0.8)
    try:
        ended = cards.fight(vision, lambda: module.run_attack(adb, vision, war_cfg), BATTLE_TIMEOUT_SECONDS,
                            pause_if_needed)
    except Exception as e:
        _log(f'Strategy crashed: {e.__class__.__name__}: {e}')
        return 'RECOVERY'
    if not ended:
        _log('War battle did not end in time')
        return 'RECOVERY'
    stars = vision.detect_battle_end_stars()
    _log(f'War attack finished: {stars} star(s)')
    from actions import tap_return_home
    tap_return_home(adb, vision)
    time.sleep(5)
    if vision.is_home_village():
        return 'attacked'
    return 'attacked' if _go_home_from_war_map(vision) else 'RECOVERY'
