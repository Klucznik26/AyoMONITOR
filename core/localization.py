import json
import os

from core.paths import resource_path


LANGUAGE_OPTIONS = [
    ("pl", "\U0001f1f5\U0001f1f1", "Polski"),
    ("en", "\U0001f1ec\U0001f1e7", "English"),
    ("bg", "\U0001f1e7\U0001f1ec", "\u0411\u044a\u043b\u0433\u0430\u0440\u0441\u043a\u0438"),
    ("cs", "\U0001f1e8\U0001f1ff", "\u010ce\u0161tina"),
    ("da", "\U0001f1e9\U0001f1f0", "Dansk"),
    ("de", "\U0001f1e9\U0001f1ea", "Deutsch"),
    ("es", "\U0001f1ea\U0001f1f8", "Espa\u00f1ol"),
    ("et", "\U0001f1ea\U0001f1ea", "Eesti"),
    ("fi", "\U0001f1eb\U0001f1ee", "Suomi"),
    ("fr", "\U0001f1eb\U0001f1f7", "Fran\u00e7ais"),
    ("hu", "\U0001f1ed\U0001f1fa", "Magyar"),
    ("is", "\U0001f1ee\U0001f1f8", "\u00cdslenska"),
    ("it", "\U0001f1ee\U0001f1f9", "Italiano"),
    ("lt", "\U0001f1f1\U0001f1f9", "Lietuvi\u0173"),
    ("lv", "\U0001f1f1\U0001f1fb", "Latvie\u0161u"),
    ("nl", "\U0001f1f3\U0001f1f1", "Nederlands"),
    ("no", "\U0001f1f3\U0001f1f4", "Norsk"),
    ("pt", "\U0001f1f5\U0001f1f9", "Portugu\u00eas"),
    ("ro", "\U0001f1f7\U0001f1f4", "Rom\u00e2n\u0103"),
    ("sk", "\U0001f1f8\U0001f1f0", "Sloven\u010dina"),
    ("sv", "\U0001f1f8\U0001f1ea", "Svenska"),
    ("uk", "\U0001f1fa\U0001f1e6", "\u0423\u043a\u0440\u0430\u0457\u043d\u0441\u044c\u043a\u0430"),
    ("el", "\U0001f1ec\U0001f1f7", "\u0395\u03bb\u03bb\u03b7\u03bd\u03b9\u03ba\u03ac"),
    ("ka", "\U0001f1ec\U0001f1ea", "\u10e5\u10d0\u10e0\u10d7\u10e3\u10da\u10d8"),
    ("tr", "\U0001f1f9\U0001f1f7", "T\u00fcrk\u00e7e"),
    ("sr", "\U0001f1f7\U0001f1f8", "\u0421\u0440\u043f\u0441\u043a\u0438"),
    ("sl", "\U0001f1f8\U0001f1ee", "Sloven\u0161\u010dina"),
    ("ca", "\U0001f1ea\U0001f1f8", "Catal\u00e0"),
    ("hr", "\U0001f1ed\U0001f1f7", "Hrvatski"),
    ("sq", "\U0001f1e6\U0001f1f1", "Shqip"),
    ("mt", "\U0001f1f2\U0001f1f9", "Malti"),
    ("mk", "\U0001f1f2\U0001f1f0", "\u041c\u0430\u043a\u0435\u0434\u043e\u043d\u0441\u043a\u0438"),
    ("bs", "\U0001f1e7\U0001f1e6", "Bosanski"),
    ("hy", "\U0001f1e6\U0001f1f2", "\u0540\u0561\u0575\u0565\u0580\u0565\u0576"),
    ("az", "\U0001f1e6\U0001f1ff", "Az\u0259rbaycan dili"),
    ("lb", "\U0001f1f1\U0001f1fa", "L\u00ebtzebuergesch"),
    ("ga", "\U0001f1ee\U0001f1ea", "Gaeilge"),
    ("kk", "\U0001f1f0\U0001f1ff", "\u049a\u0430\u0437\u0430\u049b\u0448\u0430"),
    ("gl", "\U0001f1ea\U0001f1f8", "Galego"),
    ("eu", "\U0001f1ea\U0001f1f8", "Euskara"),
    ("co", "\U0001f1eb\U0001f1f7", "Corsu"),
    ("sw", "\U0001f1f0\U0001f1ea", "Kiswahili"),
]


def load_strings(lang_code):
    strings = {}
    i18n_path = resource_path("i18n", f"{lang_code}.json")
    fallback_path = resource_path("i18n", "en.json")
    path = i18n_path if os.path.exists(i18n_path) else fallback_path
    try:
        with open(path, "r", encoding="utf-8") as file:
            strings = json.load(file)
    except Exception as exc:
        print(f"Blad ladowania jezyka {lang_code}: {exc}")
    return strings
