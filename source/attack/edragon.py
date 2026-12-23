# attack.edragon - Reconstructed from attack.edragon.dis.txt (Pyarmor 015394, Python 3.10).
import random
from attack.geometry import THREE_SIDES, FOUR_SIDES
from attack.attacklogic import (wait, closest_side_index, closest_side_midpoint, read_battle_snapshot,
                                deploy_troop, deploy_heroes, retap_heroes, deploy_event_troops_air,
                                build_line_points, deploy_siege_if_present, plan_strategy_spells,
                                dump_remaining_troops,
                                closest_point_on_line_with_margin, set_attack_runtime_settings,
                                hero_retap_delay, get_troop_drop_width, redeploy_missing)

AIR_TROOP_WIDTH = 320
DROP_SPEED = 0.5
FALLBACK_EDRAGON = 9
FALLBACK_BALLOON = 14          # defined but unused (balloon count has no OCR fallback)


def _build_dynamic_hero_lists(tabs):
    # Returns (main_heroes, duke_heroes) as lists of {'name': ...} dicts.
    # Main heroes in fixed priority order, then any other detected hero_* tabs
    # (alphabetical). 'hero_duke' is handled separately.
    priority = ['hero_queen', 'hero_king', 'hero_warden', 'hero_prince', 'hero_rc']
    present = [k for k in tabs.keys() if k.startswith('hero_') and k != 'hero_duke']
    ordered = [h for h in priority if h in present]
    ordered.extend(sorted(h for h in present if h not in ordered))
    main_heroes = [{'name': h} for h in ordered]
    duke_heroes = [{'name': 'hero_duke'}] if 'hero_duke' in tabs else []
    return (main_heroes, duke_heroes)


# Housing space of the known air troops that can be the main line.
MAIN_AIR_SPACE = {'troop_super_dragon': 40, 'troop_inferno_dragon': 15, 'troop_bdragon': 10,
                  'troop_super_minion': 12, 'troop_rocket_balloon': 8, 'troop_minion': 2}


def run_attack(adb, vision, active_config=None):
    v = vision                       # `adb` argument is unused
    set_attack_runtime_settings(active_config)
    print('=== EDRAGON ATTACK START ===')
    tabs = v.detect_tabs()
    # FIX: with a regular Dragon army (no Electro Dragons) this guessed 9 E-Drags, deployed none
    # and left the dragons to the end-of-attack dump. Hand the attack to the Dragon strategy.
    if 'troop_edragon' not in tabs and 'troop_dragon' in tabs:
        print('[EDRAGON] No Electro Dragons in the army but Dragons are: using the Dragon strategy')
        from attack import dragon
        dragon.run_attack(adb, vision, active_config)
        return 'dragon'           # strategy actually used (farming logs it)
    # FIX (16 Dec, seen in every battle of a 14 Dec run): with no Electro Dragon card the attack had no
    # main line at all ("EDRAGON OCR failed, using fallback: 9"); the army's big card (x8 of a troop the
    # bot has no picture for) only went in at the very end, after the heroes and spells. The biggest
    # such card now goes in as the main line.
    unknown_main = None
    if 'troop_edragon' not in tabs:
        try:
            from attack.lootmax import find_unknown_cards
            big = [c for c in find_unknown_cards(v, tabs, v.grab()) if c[3] == 'troop' and c[2] >= 3]
            if big:
                unknown_main = max(big, key=lambda c: c[2])
        except Exception as e:
            print(f'[EDRAGON] Unknown-card check failed: {e.__class__.__name__}: {e}')
    main_heroes, duke_heroes = _build_dynamic_hero_lists(tabs)
    snapshot = read_battle_snapshot(v, tabs, log_prefix='EDRAGON')
    # FIX (22 Dec, seen live over 212 battles): with 8 Super Dragons and no Electro Dragons there was no
    # main line either; they went in as 'left over' about 8 s after the siege machine. The biggest known
    # air troop is the main line now.
    # Biggest means housing space (10 Minions are not the main force next to 8 Super Dragons).
    known_main = None
    if 'troop_edragon' not in tabs:
        air = [(int(snapshot.get(k, 0) or 0) * space, k) for k, space in MAIN_AIR_SPACE.items() if k in tabs]
        if air and max(air)[0] >= 40 and (not unknown_main or max(air)[0] >= unknown_main[2] * 10):
            known_main, unknown_main = max(air)[1], None
            print(f'[EDRAGON] No Electro Dragons in the army: {snapshot[known_main]}x {known_main[6:]} go in as the main line')
        elif unknown_main:
            print(f'[EDRAGON] No Electro Dragons in the army: the {unknown_main[2]}x card without a '
                  f'picture (x={unknown_main[0]}) goes in as the main line')
    main_count = (int(snapshot.get('troop_edragon', 0) or 0) or (int(snapshot[known_main]) if known_main else 0)
                  or (unknown_main[2] if unknown_main else 0))
    balloon_count = snapshot.get('troop_balloon', 0)
    th_pos = v.get_townhall_pos()
    width = get_troop_drop_width(AIR_TROOP_WIDTH)

    # Pick the one of the 3 attack sides whose midpoint is nearest the Town Hall,
    # and the point on that edge nearest the TH (kept width/2 from the ends).
    import smart                     # Smart page: entry side from the real deploy line (optional)
    side_idx = closest_side_index(smart.entry_point(active_config, v, th_pos), THREE_SIDES)
    side_line = THREE_SIDES[side_idx]
    center = closest_point_on_line_with_margin(th_pos, side_line, width / 2)
    from attack import cards                 # leftovers and spells follow this side (attack/cards.py)
    cards.set_side(th_pos, side_line, center)

    if not main_count or main_count <= 0:
        main_count = FALLBACK_EDRAGON
        print('[EDRAGON] EDRAGON OCR failed, using fallback:', main_count)
        check_popup = getattr(v, 'check_error_popup_once', None)
        if callable(check_popup):
            check_popup()

    main_line_points = build_line_points(side_line, center=center, width=width, count=main_count)
    balloon_line_points = build_line_points(side_line, center=center, width=width, count=balloon_count)

    # 1) main air troop line
    # NOTE: unlike attack.dragon, the point lists are passed unsliced here.
    if 'troop_edragon' in tabs:
        deploy_troop(tabs['troop_edragon'], main_line_points)
        snapshot['troop_edragon'] = max(0, int(snapshot.get('troop_edragon', 0)) - int(main_count))
    elif unknown_main:
        deploy_troop((unknown_main[0], unknown_main[1]), main_line_points)
    elif known_main:
        deploy_troop(tabs[known_main], main_line_points)
        snapshot[known_main] = max(0, int(snapshot.get(known_main, 0)) - int(main_count))
    plan_strategy_spells(tabs, center, th_pos, snapshot)     # timed from here, whatever the rest takes
    wait(0.6)

    # 1b) FIX: Dragon Riders ride with the main line. They used to wait for the final dump, i.e. after
    # every hero and spell had gone in, and arrived alone (1-2 stars with a Dragon + Rider army).
    rider_count = int(snapshot.get('troop_dragon_rider', 0) or 0)
    if rider_count > 0 and 'troop_dragon_rider' in tabs:
        deploy_troop(tabs['troop_dragon_rider'],
                     build_line_points(side_line, center=center, width=width, count=rider_count))
        snapshot['troop_dragon_rider'] = 0

    # 2) balloons on the same line
    if 'troop_balloon' in tabs:
        deploy_troop(tabs['troop_balloon'], balloon_line_points)
        snapshot['troop_balloon'] = max(0, int(snapshot.get('troop_balloon', 0)) - int(balloon_count))
    # 2b) whatever the game refused (taps inside the no-deploy zone): again, right away
    redeploy_missing(v, tabs, ['troop_edragon', 'troop_dragon_rider', 'troop_balloon'] +
                     ([known_main] if known_main else []), side_line, center, width,
                     snapshot)
    cards.wait(v, 0.4)

    # 3) event troops along the same side (centered on side midpoint)
    deploy_event_troops_air(tabs, v, side_line, snapshot_counts=snapshot)
    cards.wait(v, 0.25)

    # 4) heroes at the point of the side closest to the TH (margin 0)
    hero_point = closest_point_on_line_with_margin(th_pos, side_line, 0)
    deploy_heroes(tabs, hero_point, main_heroes)

    # 5) "hero_duke": dropped at the midpoint of a random neighbouring side (+-1) of the 4-side diamond
    if duke_heroes:
        four_idx = closest_side_index(th_pos, FOUR_SIDES)
        duke_idx = (four_idx + random.choice([-1, 1])) % len(FOUR_SIDES)
        duke_point = closest_side_midpoint(th_pos, [FOUR_SIDES[duke_idx]])
        deploy_heroes(tabs, duke_point, duke_heroes)

    cards.tick(v, limit=1)
    tabs = cards.pick_waiting_reward(v, tabs)

    # 6) siege machine at hero point
    deploy_siege_if_present(tabs, hero_point, v)

    # 7) hero abilities, leftovers, duke ability (a spell whose number could not be read is planned by
    # cards.play_bar after this)
    tabs = cards.pick_waiting_reward(v, tabs)
    cards.wait(v, hero_retap_delay(1.0))
    tabs = cards.pick_waiting_reward(v, tabs)       # an open reward window would take the ability taps
    retap_heroes(tabs, main_heroes)
    dump_remaining_troops(tabs, v, side_line=side_line, center=center, troop_counts=snapshot, width=AIR_TROOP_WIDTH)
    if duke_heroes:
        retap_heroes(cards.pick_waiting_reward(v, tabs), duke_heroes)
    print('=== EDRAGON ATTACK FINISHED ===')
