import json
import os
import re

from config.settings import ConfigManager
from core.monitor_paths import resource_path


APP_NAME = "AyoMONITOR"
APP_VERSION = "1.9.0"
_LANG_CACHE = {}
_THEME_NAMES = None
LANGUAGE_OPTIONS = [
    ("pl", "\U0001f1f5\U0001f1f1", "Polski"), ("en", "\U0001f1ec\U0001f1e7", "English"),
    ("uk", "\U0001f1fa\U0001f1e6", "\u0423\u043a\u0440\u0430\u0457\u043d\u0441\u044c\u043a\u0430"), ("uz", "\U0001f1fa\U0001f1ff", "O\u02bbzbekcha"),
    ("tr", "\U0001f1f9\U0001f1f7", "T\u00fcrk\u00e7e"), ("tg", "\U0001f1f9\U0001f1ef", "\u0422\u043e\u04b7\u0438\u043a\u04e3"),
    ("sw", "\U0001f1f0\U0001f1ea", "Kiswahili"), ("sv", "\U0001f1f8\U0001f1ea", "Svenska"),
    ("sr", "\U0001f1f7\U0001f1f8", "\u0421\u0440\u043f\u0441\u043a\u0438"), ("sq", "\U0001f1e6\U0001f1f1", "Shqip"),
    ("sl", "\U0001f1f8\U0001f1ee", "Sloven\u0161\u010dina"), ("sk", "\U0001f1f8\U0001f1f0", "Sloven\u010dina"),
    ("ro", "\U0001f1f7\U0001f1f4", "Rom\u00e2n\u0103"), ("pt", "\U0001f1f5\U0001f1f9", "Portugu\u00eas"),
    ("no", "\U0001f1f3\U0001f1f4", "Norsk"), ("nl", "\U0001f1f3\U0001f1f1", "Nederlands"),
    ("mt", "\U0001f1f2\U0001f1f9", "Malti"), ("mo", "\U0001f1f2\U0001f1e9", "Moldoveneasc\u0103"),
    ("mk", "\U0001f1f2\U0001f1f0", "\u041c\u0430\u043a\u0435\u0434\u043e\u043d\u0441\u043a\u0438"), ("lv", "\U0001f1f1\U0001f1fb", "Latvie\u0161u"),
    ("lt", "\U0001f1f1\U0001f1f9", "Lietuvi\u0173"), ("it", "\U0001f1ee\U0001f1f9", "Italiano"),
    ("lb", "\U0001f1f1\U0001f1fa", "L\u00ebtzebuergesch"), ("kk", "\U0001f1f0\U0001f1ff", "\u049a\u0430\u0437\u0430\u049b\u0448\u0430"),
    ("ka", "\U0001f1ec\U0001f1ea", "\u10e5\u10d0\u10e0\u10d7\u10e3\u10da\u10d8"), ("ja", "\U0001f1ef\U0001f1f5", "\u65e5\u672c\u8a9e"),
    ("is", "\U0001f1ee\U0001f1f8", "\u00cdslenska"), ("hy", "\U0001f1e6\U0001f1f2", "\u0540\u0561\u0575\u0565\u0580\u0565\u0576"),
    ("hu", "\U0001f1ed\U0001f1fa", "Magyar"), ("hr", "\U0001f1ed\U0001f1f7", "Hrvatski"),
    ("hi", "\U0001f1ee\U0001f1f3", "Hindi"), ("gl", "\U0001f1ea\U0001f1f8", "Galego"),
    ("ga", "\U0001f1ee\U0001f1ea", "Gaeilge"), ("fr", "\U0001f1eb\U0001f1f7", "Fran\u00e7ais"),
    ("fi", "\U0001f1eb\U0001f1ee", "Suomi"), ("eu", "\U0001f1ea\U0001f1f8", "Euskara"),
    ("et", "\U0001f1ea\U0001f1ea", "Eesti"), ("es", "\U0001f1ea\U0001f1f8", "Espa\u00f1ol"),
    ("el", "\U0001f1ec\U0001f1f7", "\u0395\u03bb\u03bb\u03b7\u03bd\u03b9\u03ba\u03ac"), ("de", "\U0001f1e9\U0001f1ea", "Deutsch"),
    ("da", "\U0001f1e9\U0001f1f0", "Dansk"), ("cs", "\U0001f1e8\U0001f1ff", "\u010ce\u0161tina"),
    ("co", "\U0001f1eb\U0001f1f7", "Corsu"), ("cg", "\U0001f1f2\U0001f1ea", "Crnogorski"),
    ("ca", "\U0001f1e6\U0001f1e9", "Catal\u00e0"), ("bs", "\U0001f1e7\U0001f1e6", "Bosanski"),
    ("bg", "\U0001f1e7\U0001f1ec", "\u0411\u044a\u043b\u0433\u0430\u0440\u0441\u043a\u0438"), ("az", "\U0001f1e6\U0001f1ff", "Az\u0259rbaycan dili"),
    ("isv", "\U0001f30d", "Med\u017euslovjansky"),
]


class SettingsLogic:
    @staticmethod
    def get_language_options():
        return LANGUAGE_OPTIONS

    @staticmethod
    def _theme_names(lang_code):
        global _THEME_NAMES
        if _THEME_NAMES is None:
            try:
                with open(resource_path("assets", "ayo_theme_names.json"), encoding="utf-8") as file:
                    _THEME_NAMES = json.load(file)
            except (OSError, ValueError):
                _THEME_NAMES = {}
        return {"theme_emerald": _THEME_NAMES.get("en", {}).get("theme_emerald", "Black & Emerald"),
                **_THEME_NAMES.get(lang_code, {})}

    @staticmethod
    def load_strings(lang_code):
        if lang_code in _LANG_CACHE:
            return _LANG_CACHE[lang_code]
        path = resource_path("i18n", f"monitor_{lang_code}.json")
        fallback_path = resource_path("i18n", "monitor_en.json")
        selected = path if os.path.exists(path) else fallback_path
        try:
            with open(selected, "r", encoding="utf-8") as file:
                _LANG_CACHE[lang_code] = json.load(file)
        except Exception as exc:
            print(f"Blad ladowania jezyka {lang_code}: {exc}")
            _LANG_CACHE[lang_code] = {}
        strings = _LANG_CACHE[lang_code]
        # All translated titles use the single application version constant.
        if "app_title" in strings:
            strings["app_title"] = re.sub(r"\b\d+\.\d+\.\d+\b", APP_VERSION,
                                          strings["app_title"])
        strings.update(SettingsLogic._theme_names(lang_code))
        return _LANG_CACHE[lang_code]

    @staticmethod
    def tr(key, default=None, lang_code=None):
        strings = SettingsLogic.load_strings(lang_code or ConfigManager().get("language"))
        return strings.get(key, default if default is not None else key)
