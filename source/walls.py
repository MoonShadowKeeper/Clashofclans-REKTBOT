# walls.py -- reconstructed from statically-decrypted Pyarmor bytecode (ACBot Basic v1.6.7)
# Python 3.10. Pyarmor enter/exit wrappers stripped; local names re-chosen from usage.
import os
import time
import random
import numpy as np
import cv2
from actions import click_point, click_point_raw, open_home_menu, close_home_menu, close_home_menu_and_reset
import fixed_points as fp

MAX_SCROLLS = 8
MAX_SEARCH_LOOPS = 11
MAX_CLICKS = 15
WALL_DEBUG = False
COST_CHECK_Y_OFFSET = -38
COST_CHECK_WIDTH = 38
COST_CHECK_HEIGHT = 15
COST_CHECK_X_OFFSET = 30
ADD1_CHECK_X_OFFSET = 0
ADD1_CHECK_Y_OFFSET = 52
WALL_COST_ROI_DEBUG = False
WALL_UPGRADE_BOTTOM_THRESHOLD = 0.85
WALL_NO_SCROLL_Y_CENTER_THRESHOLD = 690
WALL_LOOT_BAR_READY_THRESHOLD = 0.9
# FIX: once every wall is at the highest level the game allows, "Wall" disappears from the upgrade
# list. Storages then stay full, so the original searched the whole list (~2.5 min) before every
# attack and found nothing. After a search finds no wall at all, skip the wall step for this long.
WALL_NONE_RECHECK_SECONDS = 3600
_no_walls_by_village = {}


def _village_key(village='home'):
    """FIX (23 Dec, issue 21): kept per account. One account without walls to upgrade stopped the wall
    upgrades of every other account for an hour, again and again."""
    try:
        from smart.economy import _account
        return village, _account()[0]
    except Exception:
        return village, None


def any_left(village='home'):
    """False while the last search of this account's wall list found no wall to upgrade."""
    return time.time() >= _no_walls_by_village.get(_village_key(village), 0.0)
SHARED_STATS = None          # set by farming: Builder Base walls count in the session stats too


def _random_point_in_region(region):
    x1, y1, x2, y2 = [int(v) for v in region]
    if x2 < x1:
        x1, x2 = x2, x1
    if y2 < y1:
        y1, y2 = y2, y1
    # Humanization: uniformly random point inside the swipe region.
    return (random.randint(x1, x2), random.randint(y1, y2))


def _scroll_wall_list_down(adb):
    x1, y1 = _random_point_in_region(fp.HOME_UPGRADE_LIST_BOTTOM_REGION)
    x2, y2 = _random_point_in_region(fp.HOME_UPGRADE_LIST_TOP_REGION)
    adb.swipe(x1, y1, x2, y2, 150)


def _scroll_wall_list_up(adb):
    x1, y1 = _random_point_in_region(fp.HOME_UPGRADE_LIST_UP_START_REGION)
    x2, y2 = _random_point_in_region(fp.HOME_UPGRADE_LIST_BOTTOM_REGION)
    y2 -= int(fp.HOME_LIST_SCROLL_UP_SHORTEN_PX)
    adb.swipe(x1, y1, x2, y2, 600)


def cost_region_from_gold_button(gold_btn):
    x, y = gold_btn
    y = y + COST_CHECK_Y_OFFSET
    x = x + COST_CHECK_X_OFFSET
    half_w = COST_CHECK_WIDTH // 2
    half_h = COST_CHECK_HEIGHT // 2
    return (x - half_w, y - half_h, x + half_w, y + half_h)


def cost_region_from_elixir_button(elixir_btn):
    x, y = elixir_btn
    y = y + COST_CHECK_Y_OFFSET
    x = x + COST_CHECK_X_OFFSET
    half_w = COST_CHECK_WIDTH // 2
    half_h = COST_CHECK_HEIGHT // 2
    return (x - half_w, y - half_h, x + half_w, y + half_h)


def cost_region_from_add_button(add1_btn):
    x, y = add1_btn
    y = y + ADD1_CHECK_Y_OFFSET
    x = x + ADD1_CHECK_X_OFFSET
    half_w = COST_CHECK_WIDTH // 2
    half_h = COST_CHECK_HEIGHT // 2
    return (x - half_w, y - half_h, x + half_w, y + half_h)


def save_cost_roi_debug_image(vision, region, tag):
    if not WALL_DEBUG:
        return None
    screen = vision.grab()
    if screen is None or screen.size == 0:
        return None
    x1, y1, x2, y2 = region
    x1 = max(0, x1)
    y1 = max(0, y1)
    x2 = min(screen.shape[1] - 1, x2)
    y2 = min(screen.shape[0] - 1, y2)
    debug_img = screen.copy()
    cv2.rectangle(debug_img, (x1, y1), (x2, y2), (0, 255, 255), 2)
    cv2.putText(debug_img, f'cost-roi:{tag}', (x1, max(20, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    ts = int(time.time() * 1000)
    filename = f'debug_wall_cost_roi_{tag}_{ts}.png'
    cv2.imwrite(filename, debug_img)
    print(f'[WALL]Saved debug ROI image: {filename}')


def _get_storage_fill_ratios(vision):
    ratios = vision.get_loot_bar_fill_ratios()
    return {'gold': ratios.get('gold', 0.0), 'elixir': ratios.get('elixir', 0.0)}


def find_upgrade_buttons(vision):
    v = vision
    screen = v.grab()
    buttons = v.match_two_templates(screen, 'wall_chain', 0.8)
    if not buttons:
        buttons = v.match_two_templates(screen, 'wall_single', 0.8)
    if not buttons:
        return (None, None)
    # Sorted left-to-right: first = gold upgrade button, second = elixir upgrade button.
    buttons.sort(key=lambda p: p[0])
    gold_btn = buttons[0] if len(buttons) > 0 else None
    elixir_btn = buttons[1] if len(buttons) > 1 else None
    return (gold_btn, elixir_btn)


def find_wall_adjust_buttons(vision):
    v = vision
    add1_btn = v.match_template_region(fp.WALL_BUTTON_REGION, 'wall_add1', 0.7)
    add10_btn = v.match_template_region(fp.WALL_BUTTON_REGION, 'wall_add10', 0.7)
    if add1_btn and add10_btn and add10_btn[0] >= add1_btn[0]:
        add10_btn = None
    remove_btn = v.match_template_region(fp.WALL_BUTTON_REGION, 'wall_remove', 0.7)
    return (add1_btn, add10_btn, remove_btn)


def should_scroll_wall_list(vision):
    # RECON: bytecode body is only `return True` (source lines 44-53 were compiled
    # away as unreachable). co_names still reference match_template_region,
    # fp.WALL_UPGRADE_BOTTOM_SEARCH_REGION, WALL_UPGRADE_BOTTOM_THRESHOLD,
    # WALL_DEBUG, print and WALL_NO_SCROLL_Y_CENTER_THRESHOLD, i.e. a disabled
    # "small panel" detector existed in source but is dead code in this build.
    return True


def _wall_rows(vision, screen):
    """Centres of every "Wall x N" row on the Build menu page (top to bottom)."""
    tpl = vision.templates.get('wall_upgrade')
    if not tpl:
        return []
    x1, y1, x2, y2 = fp.UPGRADE_LIST_REGION
    gray = cv2.cvtColor(screen[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
    res = cv2.matchTemplate(gray, tpl['img'], cv2.TM_CCOEFF_NORMED)
    rows = []
    for _ in range(8):
        _mn, score, _ml, loc = cv2.minMaxLoc(res)
        if score < 0.9:
            break
        rows.append((x1 + loc[0] + tpl['w'] // 2, y1 + loc[1] + tpl['h'] // 2))
        res[max(0, loc[1] - 30):loc[1] + 30, :] = -1
    return sorted(rows, key=lambda r: r[1])


def _row_resource(screen, row):
    """'gold' / 'elixir' from the icon after the row's cost in the Build menu list (walls are never
    paid in dark elixir, and the dark background must not outvote a small purple icon)."""
    y = int(row[1])
    roi = screen[max(0, y + 2):y + 45, 1530:1598].astype(int)
    if roi.size == 0:
        return None
    b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
    gold = int(((r > 180) & (g > 150) & (b < 100)).sum())
    elixir = int(((r > 130) & (b > 150) & (g < 120)).sum())
    if max(gold, elixir) < 15:
        return None
    return 'gold' if gold >= elixir else 'elixir'


def _select_row_for(dev, vision, want):
    """FIX (18 Dec, GitHub issue 4: Builder Base elixir walls "never get upgraded"): the Build menu
    lists one "Wall x N" row per wall level and only some levels take elixir, but the lowest row on
    the page was always taken, so the elixir pass ended with "No elixir upgrade button" every time.
    Every wall row on the page is tried now, rows whose listed cost is paid in `want` first, until
    one shows an Upgrade button for `want`. Returns True when such a row is selected."""
    screen = vision.grab()
    rows = _wall_rows(vision, screen)
    rows.sort(key=lambda r: (_row_resource(screen, r) != want, -r[1]))   # matching icon, cheapest first
    for row in rows[:6]:
        if select_wall_row_new_ui(dev, vision, row) and want in _ui_upgrade_buttons(vision, vision.grab()):
            return True
        print(f'[WALL]The wall row at y={row[1]} has no {want} upgrade, trying the next one')
    try:
        os.makedirs('logs', exist_ok=True)
        path = os.path.join('logs', f"wall_no_{want}_{time.strftime('%Y-%m-%d_%H-%M-%S')}.png")
        cv2.imwrite(path, vision.grab())
        print(f'[WALL]No wall row with a {want} upgrade, screen saved to {path}')
    except Exception:
        pass
    return False


def find_wall_entry(adb, vision, pause_if_needed=None, open_menu=None, new_ui=True, want=None):
    """open_menu: opens the Build menu on the right tab (default: home village Buildings tab).
    want: 'gold' / 'elixir' - pick a wall row that can be paid with it (new interface)."""
    pause = pause_if_needed
    v = vision
    dev = adb
    for attempt in range(2):
        if open_menu:
            open_menu()
        else:
            open_home_menu(dev)
        can_scroll = should_scroll_wall_list(v)
        if can_scroll:
            # Scroll builder/upgrade list fully to the bottom first.
            for _ in range(MAX_SCROLLS):
                _scroll_wall_list_down(dev)
                time.sleep(0.5)
        for _ in range(MAX_SEARCH_LOOPS):
            if callable(pause):
                pause()
            time.sleep(1)
            wall_pos = v.find_wall_upgrade()
            if wall_pos and new_ui:
                print('[WALL]Found wall upgrade')
                if want:
                    _select_row_for(dev, v, want)
                    return True                # the pass reports when no row takes `want`
                if select_wall_row_new_ui(dev, v, wall_pos):
                    return True
                wall_pos = None                # fall back to the old window below
            if wall_pos:
                print('[WALL]Found wall upgrade')
                click_point_raw(dev, wall_pos)
                time.sleep(0.5)
                close_home_menu(dev)
                time.sleep(1)
                level = v.detect_wall_level()
                print(f'[WALL]Detected level {level} wall')
                more_btn = v.match_template_region(fp.WALL_BUTTON_REGION, 'upgrade_more', 0.85)
                if more_btn:
                    screen = v.grab()
                    bx, by = more_btn
                    pad = 10
                    x1 = max(bx - pad, 0)
                    y1 = max(by - pad, 0)
                    x2 = min(bx + pad, screen.shape[1])
                    y2 = min(by + pad, screen.shape[0])
                    roi = screen[y1:y2, x1:x2]
                    h, w = roi.shape[:2]
                    roi = roi[h // 4:3 * h // 4, w // 4:3 * w // 4]
                    avg = roi.mean(axis=(0, 1))
                    b, g, r = avg
                    if WALL_DEBUG:
                        print(f'[WALL] avg BGR at button: {avg}')
                    if r > 180 and r > g + 40:
                        # "Select more" button is red -> only a single wall can be afforded.
                        if WALL_DEBUG:
                            print('[WALL] RED button → upgrading single')
                        gold_btn, elixir_btn = find_upgrade_buttons(v)
                        if gold_btn is not None:
                            click_point(dev, gold_btn)
                            time.sleep(0.3)
                            click_point(dev, fp.WALL_CONFIRM_BUTTON)
                            time.sleep(0.5)
                            print('[WALL] Final wall upgraded')
                            return True
                        # RECON: falls through to the scroll logic below when no gold button found
                    else:
                        if WALL_DEBUG:
                            print('[WALL] GREY button → opening more')
                        click_point(dev, more_btn)
                        time.sleep(0.5)
                        return True
            if not can_scroll:
                print('[WALL]Scroll disabled in small panel mode')
                break
            _scroll_wall_list_up(dev)
            time.sleep(1.5)
        if attempt == 0:
            print('[WALL]Wall not found on first pass, retrying search')
        if callable(pause):
            pause()
    print('[WALL]No more walls')
    if not open_menu:
        close_home_menu_and_reset(dev, v)
    return False


def perform_wall_upgrade(adb, vision, stats, use_gold, use_elixir):
    v = vision
    dev = adb
    gold_btn, elixir_btn = find_upgrade_buttons(v)
    if gold_btn is None and elixir_btn is None:
        print('[WALL]Upgrade buttons not detected')
        return None
    if gold_btn is not None and elixir_btn is None:
        if use_elixir and not use_gold:
            print('[WALL]Elixir upgrade not available')
            return None
        use_elixir = False

    add1_btn, add10_btn, remove_btn = find_wall_adjust_buttons(v)
    if not add1_btn or not remove_btn:
        print('[WALL]Adjust buttons not detected')
        return None

    gold_region = cost_region_from_gold_button(gold_btn) if gold_btn is not None else None
    elixir_region = cost_region_from_elixir_button(elixir_btn) if elixir_btn is not None else None
    add1_region = cost_region_from_add_button(add1_btn)
    add10_region = cost_region_from_add_button(add10_btn) if add10_btn is not None else None
    if gold_region is not None:
        save_cost_roi_debug_image(v, gold_region, 'gold_base')
    if elixir_region is not None:
        save_cost_roi_debug_image(v, elixir_region, 'elixir_base')
    save_cost_roi_debug_image(v, add1_region, 'add1_base')
    if add10_region is not None:
        save_cost_roi_debug_image(v, add10_region, 'add10_base')

    # ---------------- GOLD ----------------
    if use_gold and gold_btn is not None:
        count = 0
        while True:
            can_add10 = add10_btn is not None and not v.is_cost_red(add10_region)
            if add10_btn is not None and not can_add10:
                save_cost_roi_debug_image(v, add10_region, 'gold_add10_blocked')
            if can_add10:
                click_point(dev, add10_btn)
                count += 10
                time.sleep(0.1)
                continue
            if v.is_cost_red(add1_region):
                save_cost_roi_debug_image(v, add1_region, 'gold_add1_blocked')
                if v.is_cost_red(gold_region):
                    save_cost_roi_debug_image(v, gold_region, 'gold_upgrade_blocked')
                    while count > 0 and v.is_cost_red(gold_region):
                        click_point(dev, remove_btn)
                        count -= 1
                        time.sleep(0.2)
                    time.sleep(0.3)
                break
            click_point(dev, add1_btn)
            count += 1
            time.sleep(0.1)
            if v.is_cost_red(gold_region):
                save_cost_roi_debug_image(v, gold_region, 'gold_upgrade_blocked')
                while count > 0 and v.is_cost_red(gold_region):
                    click_point(dev, remove_btn)
                    count -= 1
                    time.sleep(0.2)
                time.sleep(0.3)
                break
        if count <= 0 and v.is_cost_red(gold_region):
            save_cost_roi_debug_image(v, gold_region, 'gold_upgrade_blocked')
            print('[WALL]Aborting')
            close_home_menu_and_reset(dev, v)
            return 'aborted'
        print('[WALL]Attempting GOLD upgrade')
        save_cost_roi_debug_image(v, gold_region, 'gold_upgrade_affordable')
        click_point(dev, gold_btn)
        time.sleep(0.5)
        screen = v.grab()
        okay = v.match_template(screen, 'okay_button', 0.85)
        if okay:
            click_point(dev, okay)
            print('[WALL]Successfully upgraded using GOLD')
            if stats:
                stats.walls_upgraded += count + 1

    # ---------------- ELIXIR ----------------
    if use_elixir and elixir_btn is not None:
        count = 0
        while True:
            can_add10 = add10_btn is not None and not v.is_cost_red(add10_region)
            if add10_btn is not None and not can_add10:
                save_cost_roi_debug_image(v, add10_region, 'elixir_add10_blocked')
            if can_add10:
                click_point(dev, add10_btn)
                count += 10
                time.sleep(0.15)
                continue
            if v.is_cost_red(add1_region):
                save_cost_roi_debug_image(v, add1_region, 'elixir_add1_blocked')
                if v.is_cost_red(elixir_region):
                    save_cost_roi_debug_image(v, elixir_region, 'elixir_upgrade_blocked')
                    while count > 0 and v.is_cost_red(elixir_region):
                        click_point(dev, remove_btn)
                        count -= 1
                        time.sleep(0.2)
                    time.sleep(0.3)
                break
            click_point(dev, add1_btn)
            count += 1
            time.sleep(0.15)
            if v.is_cost_red(elixir_region):
                save_cost_roi_debug_image(v, elixir_region, 'elixir_upgrade_blocked')
                while count > 0 and v.is_cost_red(elixir_region):
                    click_point(dev, remove_btn)
                    count -= 1
                    time.sleep(0.2)
                time.sleep(0.3)
                break
        if count <= 0 and v.is_cost_red(elixir_region):
            save_cost_roi_debug_image(v, elixir_region, 'elixir_upgrade_blocked')
            print('[WALL]Aborting')
            close_home_menu_and_reset(dev, v)
            return 'aborted'
        print('[WALL]Attempting ELIXIR upgrade')
        save_cost_roi_debug_image(v, elixir_region, 'elixir_upgrade_affordable')
        click_point(dev, elixir_btn)
        time.sleep(0.5)
        screen = v.grab()
        okay = v.match_template(screen, 'okay_button', 0.85)
        if okay:
            click_point(dev, okay)
            print('[WALL]Successfully upgraded using ELIXIR')
            if stats:
                stats.walls_upgraded += count + 1
    return None


def upgrade_walls(adb, vision, stats=None, cfg=None, pause_if_needed=None, village='home'):
    """Upgrade walls when the gold and/or elixir storage is 90 % full. village='bb' runs on the
    Builder Base (its Build menu has a Buildings tab of its own)."""
    pause = pause_if_needed
    st = stats
    dev = adb
    v = vision
    if village == 'bb':
        import upgrades

        def open_menu():
            upgrades.open_menu(v)
            dev.tap(*upgrades.TABS['bb_builders'])
            time.sleep(1.2)

        def close_menu():
            upgrades.close_menu(v)
    else:
        open_menu = None

        def close_menu():
            close_home_menu_and_reset(dev, v)
    if not any_left(village):
        return None  # FIX: no upgradeable walls on the last search (logged then)
    print('[WALL]Checking loot for wall upgrades')
    if village == 'bb':
        # The Builder Base storage bars do not fill like the home ones (read 0 % at 591,831 gold, live
        # 12 Dec); the counters read fine there, so the amount is compared with a setting instead.
        need = int((cfg or {}).get('BB_WALL_MIN_LOOT', 1_000_000) or 0)
        gold, elixir = v.read_loot()
        gold_ready, elixir_ready = gold >= need, elixir >= need
        print(f'[WALL]Builder Base: {gold:,} gold / {elixir:,} elixir, walls start at {need:,}')
        if not gold_ready and not elixir_ready:
            return None
    else:
        ratios = _get_storage_fill_ratios(v)
        gold_ratio = ratios.get('gold', 0.0)
        elixir_ratio = ratios.get('elixir', 0.0)
        gold_ready = gold_ratio >= WALL_LOOT_BAR_READY_THRESHOLD
        elixir_ready = elixir_ratio >= WALL_LOOT_BAR_READY_THRESHOLD
        if not gold_ready and not elixir_ready:
            print('[WALL]Insufficient loot for wall upgrades, waiting for 90%')
            return None
    if gold_ready and elixir_ready:
        print('[WALL]Sufficient Gold/Elixir detected, starting wall upgrades')
    elif gold_ready:
        print('[WALL]Sufficient Gold detected, starting wall upgrades')
    else:
        print('[WALL]Sufficient Elixir detected, starting wall upgrades')
    none_until = 0.0
    for use_gold, ready in ((True, gold_ready), (False, elixir_ready)):
        if not ready:
            continue
        if find_wall_entry(dev, v, pause_if_needed=pause, open_menu=open_menu,
                           want='gold' if use_gold else 'elixir'):
            done = perform_wall_upgrade_new_ui(dev, v, st, use_gold=use_gold, use_elixir=not use_gold)
            if done == 'aborted':
                close_menu()
                return None
            if not done:
                close_menu()                  # the next pass opens the menu and the row again
                time.sleep(0.8)
        else:
            # FIX: the list had no wall at all; the elixir pass would search it again
            none_until = time.time() + WALL_NONE_RECHECK_SECONDS
            break
    if none_until:
        _no_walls_by_village[_village_key(village)] = none_until
        print('[WALL]No upgradeable walls, skipping wall upgrades until '
              + time.strftime('%H:%M', time.localtime(none_until)))
    close_menu()
    print('[WALL]Wall upgrades finished')
    return None

# ---------------------------------------------------------------------------------------------------
# FIX (12 Dec 2026, GitHub issue 4 "it doesn't upgrade the walls anymore"): since the game's October
# 2026 interface update, tapping a "Wall x N" row in the Build menu keeps the menu open and shows a
# 2x2 button grid left of it (Info / Select Row / Upgrade More / Upgrade, measured live). The old code
# looked for the previous "select more" button in a strip above that grid, never found it and gave up
# with "No more walls". "Upgrade More" turns the grid into -1 / +10 / +1 / Upgrade, with the total
# cost printed above the Upgrade button (red when it cannot be paid). With gold and elixir walls there
# is one Upgrade button per resource; the icon next to its cost tells which.
WALL_UI_REGION = (150, 380, 1170, 900)      # left of the Build menu panel (it starts at x ~1170)
WALL_UI_THRESHOLD = 0.72
WALL_UI_MAX_ADD10 = 30                      # at most 300 walls per upgrade
_WALL_UI_KEYS = ('wallui_more', 'wallui_upgrade_one', 'wallui_upgrade_multi', 'wallui_add10',
                 'wallui_add1', 'wallui_remove')


def _ui_find(vision, screen, key, threshold=WALL_UI_THRESHOLD):
    """[(cx, cy, x1, y1, score), ...] of one new-UI wall button (best first, overlapping hits merged)."""
    tpl = vision.templates.get(key)
    if not tpl:
        return []
    img = tpl['img'] if isinstance(tpl, dict) else tpl
    x1, y1, x2, y2 = WALL_UI_REGION
    gray = cv2.cvtColor(screen[y1:y2, x1:x2], cv2.COLOR_BGR2GRAY)
    if gray.shape[0] < img.shape[0] or gray.shape[1] < img.shape[1]:
        return []
    res = cv2.matchTemplate(gray, img, cv2.TM_CCOEFF_NORMED)
    th, tw = img.shape[:2]
    hits = []
    for _ in range(4):
        _mn, score, _ml, loc = cv2.minMaxLoc(res)
        if score < threshold:
            break
        hits.append((x1 + loc[0] + tw // 2, y1 + loc[1] + th // 2, x1 + loc[0], y1 + loc[1], float(score)))
        res[max(0, loc[1] - th):loc[1] + th, max(0, loc[0] - tw):loc[0] + tw] = -1
    return hits


def _ui_upgrade_buttons(vision, screen):
    """{'gold': hit, 'elixir': hit} of the Upgrade button(s) shown, by the icon next to the cost."""
    found = {}
    for key in ('wallui_upgrade_multi', 'wallui_upgrade_one'):
        for hit in _ui_find(vision, screen, key):
            res = _ui_cost_resource(screen, hit)
            if res and res not in found:
                found[res] = hit
        if found:
            break
    return found


def _ui_cost_box(hit):
    """The cost line above an Upgrade button: (digits box, icon box)."""
    _cx, _cy, x1, y1, _s = hit
    return (x1 + 2, y1 - 30, x1 + 100, y1 - 3), (x1 + 100, y1 - 30, x1 + 124, y1 - 3)


def _ui_cost_resource(screen, hit):
    _digits, (ix1, iy1, ix2, iy2) = _ui_cost_box(hit)
    roi = screen[max(0, iy1):iy2, ix1:ix2].astype(int)
    if roi.size == 0:
        return None
    b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
    gold = int(((r > 180) & (g > 150) & (b < 90)).sum())
    elixir = int(((r > 150) & (b > 150) & (g < 110)).sum())
    if max(gold, elixir) < 15:
        return None
    return 'gold' if gold >= elixir else 'elixir'


def _ui_cost_red(vision, hit, screen=None):
    """True when the cost above this Upgrade button is red (not enough loot). Only the digits are
    checked: the gold icon has orange-red edges (the 2.1.14 Builder Base upgrade bug)."""
    screen = vision.grab() if screen is None else screen
    (x1, y1, x2, y2), _icon = _ui_cost_box(hit)
    roi = screen[max(0, y1):y2, x1:x2].astype(int)
    b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
    # red digits are salmon (~B125 G130 R240, measured live); normal ones white on beige
    return int(((r > 190) & (r - g > 70) & (r - b > 70)).sum()) >= 25


def _ui_cost_crop(vision, hit):
    (x1, y1, x2, y2), _icon = _ui_cost_box(hit)
    return vision.grab()[max(0, y1):y2, x1:x2].copy()


def select_wall_row_new_ui(dev, vision, wall_pos):
    """Tap a "Wall x N" row and press "Upgrade More". True when the -1/+10/+1/Upgrade grid (or a single
    Upgrade button, when that level has one wall) is showing."""
    click_point_raw(dev, (int(wall_pos[0]) + 100, int(wall_pos[1])))
    time.sleep(1.5)
    screen = vision.grab()
    more = _ui_find(vision, screen, 'wallui_more')
    if more:
        click_point_raw(dev, more[0][:2])
        time.sleep(1.0)
        screen = vision.grab()
    if _ui_upgrade_buttons(vision, screen):
        return True
    print('[WALL]Wall buttons not found after selecting the row')
    return False


def perform_wall_upgrade_new_ui(dev, vision, stats, use_gold, use_elixir, dry_run=False):
    """Add walls of the selected level while the total stays affordable, then upgrade them.
    Returns the number of walls upgraded (0 = none), or 'aborted'."""
    screen = vision.grab()
    buttons = _ui_upgrade_buttons(vision, screen)
    resource = 'gold' if use_gold and 'gold' in buttons else 'elixir' if use_elixir and 'elixir' in buttons else None
    if resource is None:
        print(f'[WALL]No {"gold" if use_gold else "elixir"} upgrade button for these walls')
        return 0
    upgrade = buttons[resource]
    add10 = _ui_find(vision, screen, 'wallui_add10')
    add1 = _ui_find(vision, screen, 'wallui_add1')
    remove = _ui_find(vision, screen, 'wallui_remove')
    count = 1
    if _ui_cost_red(vision, upgrade, screen):
        # FIX (15 Dec, GitHub issue 4: Builder Base walls "ignore" one resource): this ended the whole
        # wall step, so with too little gold for one wall the elixir pass never ran.
        print(f'[WALL]Not enough {resource} for one wall, trying the other resource')
        return 0
    # +10 while affordable, then +1 up to the limit, then -1 back to an affordable total.
    for button, step, limit in ((add10, 10, WALL_UI_MAX_ADD10), (add1, 1, 9)):
        if not button:
            continue
        for _ in range(limit):
            before = _ui_cost_crop(vision, upgrade)
            click_point_raw(dev, button[0][:2])
            time.sleep(0.45)
            if cv2.absdiff(before, _ui_cost_crop(vision, upgrade)).mean() < 1.0:
                break                                   # no more walls of this level
            count += step
            if _ui_cost_red(vision, upgrade):
                break
        if _ui_cost_red(vision, upgrade):
            break
    guard = 0
    while _ui_cost_red(vision, upgrade) and remove and count > 1 and guard < 40:
        click_point_raw(dev, remove[0][:2])
        count -= 1
        guard += 1
        time.sleep(0.35)
    if _ui_cost_red(vision, upgrade):
        print('[WALL]Total cost still red, aborting')
        return 'aborted'
    if dry_run:
        print(f'[WALL]Dry run: would upgrade {count} wall(s) with {resource} at {upgrade[:2]}')
        return count
    print(f'[WALL]Upgrading {count} wall(s) with {resource}')
    click_point_raw(dev, upgrade[:2])
    time.sleep(1.2)
    okay = vision.match_template(vision.grab(), 'okay_button', 0.85)
    if okay:                                            # some versions ask to confirm
        click_point(dev, okay)
        time.sleep(1.0)
    if stats:
        stats.walls_upgraded += count
    return count
