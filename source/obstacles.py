# obstacles.py - remove obstacles (trees, bushes, rocks, ...) on the home village (Pro feature).
#
# MyBot PHMOD CleanBBYard / CheckTombs: image-search obstacles, tap one, tap "Remove" in the info
# bar, repeat. Here each obstacle kind is a template in templates/obstacles/ (cut from the village at
# the zoomed-out home view). Tapping an obstacle selects it and shows its info bar with a
# "Remove" button (templates/obstacles/obstacle_remove_button.png: the word, in the game's font; when
# the bar is not recognised, the screen is saved to logs/obstacle_bar_*.png for cutting it).
# FIX (23 Dec, issue 20): the pictures were never shipped, so this never removed anything. Now: tree,
# tree with several crowns, pine, bush and trunk. Event obstacles (Christmas trees, cakes, ...) are left
# alone, players collect them.
# Removing costs resources and a builder; the pass stops when no builder is free.
import glob
import os
import time

import cv2

from adb import tap

TEMPLATE_DIR = os.path.join('templates', 'obstacles')
MATCH_THRESHOLD = 0.8
HUD = ((0, 0, 360, 320), (1230, 0, 1600, 330), (0, 380, 160, 660), (0, 700, 340, 900),
       (340, 780, 820, 900), (1270, 380, 1600, 900))
REMOVE_REGION = (300, 600, 1300, 800)
SAFE_TAP = (1544, 578)
INTERVAL_SECONDS = 1800
MAX_PER_RUN = 3
MAX_TRIES = 8                 # taps per run on things that turn out to have no Remove button
REMOVE_THRESHOLD = 0.75       # 300 other screens scored less than 0.65
WORD_SCALES = (0.9, 0.95, 1.0, 1.05, 1.1, 1.15)

_state = {'next_run': 0.0}


def _log(msg):
    print(f'[OBSTACLE] {msg}')


def due(cfg):
    return bool(cfg.get('REMOVE_OBSTACLES', False)) and time.time() >= _state['next_run']


def _templates():
    out = {}
    for path in glob.glob(os.path.join(TEMPLATE_DIR, 'obstacle_*.png')):
        name = os.path.splitext(os.path.basename(path))[0]
        if name == 'obstacle_remove_button':
            continue
        img = cv2.imread(path)
        if img is not None:
            out[name] = img
    return out


def find_obstacles(screen):
    """[(name, (x, y)), ...] of obstacle templates found on the village."""
    search = screen.copy()
    for x1, y1, x2, y2 in HUD:
        search[y1:y2, x1:x2] = 0
    found = []
    import zoomnorm                       # scenery that zooms out less than the reference
    for name, tpl in _templates().items():
        res, tpl = zoomnorm.match_world(search, tpl, MATCH_THRESHOLD)
        h, w = tpl.shape[:2]
        for _ in range(10):
            _mn, score, _ml, loc = cv2.minMaxLoc(res)
            if score < MATCH_THRESHOLD:
                break
            found.append((name, (loc[0] + w // 2, loc[1] + h // 2)))
            res[max(0, loc[1] - h):loc[1] + h, max(0, loc[0] - w):loc[0] + w] = -1
    return found


def _find_word(vision, screen, key, threshold):
    """Centre of a word on the info bar. The game writes it a little smaller when there are many buttons."""
    entry = vision.templates.get(key)
    if not entry:
        return None
    x1, y1, x2, y2 = REMOVE_REGION
    roi = cv2.cvtColor(screen[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
    word = entry['img'] if entry['img'].ndim == 2 else cv2.cvtColor(entry['img'], cv2.COLOR_BGR2GRAY)
    best, pos = threshold, None
    for scale in WORD_SCALES:
        t = cv2.resize(word, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        _mn, score, _ml, loc = cv2.minMaxLoc(cv2.matchTemplate(roi, t, cv2.TM_CCOEFF_NORMED))
        if score >= best:
            best, pos = score, (x1 + loc[0] + t.shape[1] // 2, y1 + loc[1] + t.shape[0] // 2)
    return pos


def _remove_selected(vision):
    screen = vision.grab()
    button = _find_word(vision, screen, 'obstacle_remove_button', REMOVE_THRESHOLD)
    if _find_word(vision, screen, 'info_upgrade_text', 0.8):
        return False                        # a building or a wall was tapped
    if _find_word(vision, screen, 'info_add_wall_text', 0.75):
        return False                        # several walls selected: there "Remove Wall" is a button too
    if not button:
        os.makedirs('logs', exist_ok=True)
        path = os.path.join('logs', f"obstacle_bar_{time.strftime('%H-%M-%S')}.png")
        cv2.imwrite(path, screen)
        _log(f'Remove button not recognised, saved {path}')
        return False
    tap(*button)
    time.sleep(1.0)
    return True


def run(vision, cfg):
    _state['next_run'] = time.time() + INTERVAL_SECONDS
    if not _templates():
        _log('No obstacle templates in templates/obstacles yet')
        return 0
    removed, tried, free = 0, [], None
    for _ in range(MAX_TRIES):
        if removed >= MAX_PER_RUN:
            break
        free = vision.read_builders_free()
        if free is not None and free <= 0:
            _log('No free builder')
            break
        found = [(n, p) for n, p in find_obstacles(vision.grab())
                 if all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 30 for q in tried)]
        if not found:
            break
        name, pos = found[0]
        tried.append(pos)
        tap(*pos)
        time.sleep(1.0)
        if _remove_selected(vision):
            removed += 1
            _log(f'Removing {name[len("obstacle_"):]}')
        tap(*SAFE_TAP)
        time.sleep(0.8)
    if removed:
        _log(f'{removed} obstacle(s) queued for removal')
    elif not tried and (free is None or free > 0):
        _log('No trees, bushes or trunks found')
    return removed
