# crb/i18n.py - the app's own text in other languages (NEW, 21 Dec; asked for on the forum: Turkish,
# then the other major languages of Clash of Clans players).
#
# Only the app is translated: pages, settings, buttons, messages. The bot's log stays in English, and
# Clash of Clans itself must stay in English, because the bot reads English text on the game's buttons.
#
# A language is a JSON file in crb/lang/<code>.json: {"English text": "translated text", ...}. Text with
# no entry (or an empty one) is shown in English, so a partial translation never breaks the app.
# Placeholders such as {0} or {name} must be kept in the translation.
# tools/i18n_strings.py lists every text the app shows and checks the files.
import json
import os

LANGS = [('en', 'English'), ('ar', 'العربية'), ('de', 'Deutsch'), ('es', 'Español'), ('fa', 'فارسی'),
         ('fi', 'Suomi'), ('fr', 'Français'), ('hi', 'हिन्दी'), ('id', 'Bahasa Indonesia'), ('it', 'Italiano'),
         ('ja', '日本語'), ('ko', '한국어'), ('ms', 'Bahasa Melayu'), ('nl', 'Nederlands'), ('no', 'Norsk'),
         ('pl', 'Polski'), ('pt', 'Português (Brasil)'), ('ru', 'Русский'), ('th', 'ไทย'), ('tr', 'Türkçe'),
         ('uk', 'Українська'), ('vi', 'Tiếng Việt'), ('zh', '简体中文'), ('tw', '繁體中文')]
RTL = {'ar', 'fa'}                     # written right to left: the window is mirrored
LANG_DIR = os.path.join(os.path.dirname(__file__), 'lang')

_state = {'lang': 'en', 'table': {}}


def available():
    """Languages whose file is there (English always)."""
    return [(code, name) for code, name in LANGS
            if code == 'en' or os.path.isfile(os.path.join(LANG_DIR, f'{code}.json'))]


def set_language(code):
    """Load a language before the window is built. Unknown or broken files fall back to English."""
    table = {}
    if code and code != 'en':
        try:
            with open(os.path.join(LANG_DIR, f'{code}.json'), encoding='utf-8') as f:
                data = json.load(f)
            table = {k: v for k, v in data.items() if isinstance(k, str) and isinstance(v, str) and v.strip()}
        except Exception as e:
            print(f'[CRB] Language "{code}" could not be loaded ({e.__class__.__name__}: {e}); using English')
            code = 'en'
    _state['lang'] = code if table else 'en'
    _state['table'] = table
    return _state['lang']


def language():
    return _state['lang']


def is_rtl():
    return _state['lang'] in RTL


def peek(code, text):
    """`text` in another language without switching to it (for "restart to use ...")."""
    try:
        with open(os.path.join(LANG_DIR, f'{code}.json'), encoding='utf-8') as f:
            return json.load(f).get(text) or text
    except Exception:
        return text


def tr(text):
    """The text in the chosen language, or the English text when there is no translation.
    Spaces around the text (used to keep a gap after a button's icon) are kept."""
    if not text or not _state['table'] or not isinstance(text, str):
        return text
    table = _state['table']
    if text in table:
        return table[text]
    core = text.strip()
    if core != text and core in table:
        start = text.index(core)
        return text[:start] + table[core] + text[start + len(core):]
    return text


def upper(text):
    """Upper case that is right for the language (Turkish: i -> İ, ı -> I)."""
    if _state['lang'] == 'tr':
        text = text.replace('i', 'İ').replace('ı', 'I')
    return text.upper()


def N_(text):
    """Marks text that is translated later, where it is shown (tools/i18n_strings.py finds it)."""
    return text
