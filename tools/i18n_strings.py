"""Every text the Clash Rekt Bot app shows, for translating it (source/crb/lang/<code>.json).

    python tools/i18n_strings.py check tr     report missing / unused entries and broken placeholders
    python tools/i18n_strings.py update tr    add new texts (empty, shown in English until filled in),
                                              drop texts the app no longer shows, keep the rest

Texts come from tr('...') and N_('...') calls in source/crb/*.py, and from the settings catalogue,
the page layout (schema) and the colour scheme names. Exit code 1 when `check` finds a problem.
"""
import ast
import glob
import json
import os
import string
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, 'source')
CRB = os.path.join(SOURCE, 'crb')
LANG_DIR = os.path.join(CRB, 'lang')


def _code_texts():
    out = []
    for path in sorted(glob.glob(os.path.join(CRB, '*.py'))):
        tree = ast.parse(open(path, encoding='utf-8').read())
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ('tr', 'N_') and n.args:
                a = n.args[0]
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    out.append(a.value)
    return out


def _catalogue_texts():
    sys.path.insert(0, SOURCE)
    from crb import schema, settings_catalog as cat
    out = []
    for s in cat.SETTINGS:
        out += [schema.TITLES.get(s['key'], s['label']), s['help']]
        if s['kind'] not in ('bool', 'int', 'float', 'choice'):
            out.append(s['label'])          # a text field shows it as its placeholder
        for choice in s.get('choices') or []:
            out.append(choice[1])
    out += list(schema.TITLES.values())
    for _key, title, sub, cards in schema.PAGES:
        out += [title, sub]
        for card_title, hint, _icon, _keys in cards:
            out += [card_title, hint]
    out += list(cat.STRATEGY_HELP.values())
    for name in dir(cat):
        if name.endswith('_CHOICES'):
            for choice in getattr(cat, name):
                if len(choice) > 1 and isinstance(choice[1], str):
                    out.append(choice[1])
    # colour scheme names (theme.py imports Qt, so read them from the file)
    tree = ast.parse(open(os.path.join(CRB, 'theme.py'), encoding='utf-8').read())
    for n in ast.walk(tree):
        if isinstance(n, ast.Dict):
            for k, v in zip(n.keys, n.values):
                if isinstance(k, ast.Constant) and k.value == 'name' and isinstance(v, ast.Constant):
                    out.append(v.value)
    return out


def texts():
    seen, out = set(), []
    for t in _code_texts() + _catalogue_texts():
        t = (t or '').strip()
        if t and t not in seen and any(c.isalpha() for c in t):
            seen.add(t)
            out.append(t)
    return out


def _fields(s):
    try:
        return sorted((f, spec or '', conv or '') for _lit, f, spec, conv in string.Formatter().parse(s)
                      if f is not None)
    except ValueError:
        return None


def check(code):
    path = os.path.join(LANG_DIR, f'{code}.json')
    table = json.load(open(path, encoding='utf-8'))
    wanted = texts()
    missing = [t for t in wanted if not (table.get(t) or '').strip()]
    unused = [t for t in table if t not in set(wanted)]
    broken = [t for t, v in table.items() if v and _fields(t) != _fields(v)]
    for t in missing:
        print('MISSING  ', t[:100])
    for t in unused:
        print('UNUSED   ', t[:100])
    for t in broken:
        print('PLACEHOLDERS', t[:80], '->', table[t][:80])
    print(f'{code}: {len(wanted)} texts, {len(wanted) - len(missing)} translated, {len(missing)} missing, '
          f'{len(unused)} unused, {len(broken)} with wrong placeholders')
    return not (missing or unused or broken)


def update(code):
    path = os.path.join(LANG_DIR, f'{code}.json')
    table = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    new = {t: table.get(t, '') for t in texts()}
    os.makedirs(LANG_DIR, exist_ok=True)
    crlf = os.path.exists(path) and b'\r\n' in open(path, 'rb').read()    # keep the file's line endings
    with open(path, 'w', encoding='utf-8', newline='\r\n' if crlf else '\n') as f:
        json.dump(new, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(f'{path}: {len(new)} texts, {sum(1 for v in new.values() if not v)} to translate')


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('check', 'update'):
        sys.exit(__doc__)
    ok = check(sys.argv[2]) if sys.argv[1] == 'check' else (update(sys.argv[2]) or True)
    sys.exit(0 if ok else 1)
