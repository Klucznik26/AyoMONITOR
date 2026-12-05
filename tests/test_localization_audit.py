"""Guard against complete-looking but English-filled translation resources."""
import json
import unittest
from pathlib import Path

from core.monitor_settings_logic import SettingsLogic


ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / "i18n"
REQUIRED_TRANSLATIONS = {
    "app_title", "gpu_not_found", "status_generating", "status_system",
    "status_high_load", "status_pillow_missing", "cpu_temp",
    "temp_unavailable", "info_desc_main", "lang_ja",
}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate translation key: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


class LocalizationAuditTests(unittest.TestCase):
    def test_exact_locale_inventory_and_required_language_names(self):
        options = SettingsLogic.get_language_options()
        codes = {code for code, _, _ in options}
        self.assertEqual(len(options), 49)
        self.assertEqual(len(codes), 49)
        self.assertEqual({path.stem.removeprefix("monitor_") for path in I18N.glob("monitor_*.json")}, codes)
        required_names = {"lang_" + code for code in codes}
        reference = read_json(I18N / "monitor_en.json")
        for code in sorted(codes):
            with self.subTest(locale=code):
                strings = read_json(I18N / f"monitor_{code}.json")
                self.assertEqual(set(strings), set(reference))
                self.assertTrue(required_names <= strings.keys())
                self.assertTrue(all(isinstance(value, str) and value.strip() for value in strings.values()))
                self.assertEqual(strings["lang_ee"], strings["lang_et"])
                self.assertEqual(strings["lang_gr"], strings["lang_el"])

    def test_no_copied_english_in_known_untranslated_fields(self):
        reference = read_json(I18N / "monitor_en.json")
        for path in sorted(I18N.glob("monitor_*.json")):
            if path.stem == "monitor_en":
                continue
            strings = read_json(path)
            for key in REQUIRED_TRANSLATIONS:
                with self.subTest(locale=path.stem, key=key):
                    self.assertNotEqual(strings[key].strip(), reference[key].strip())

    def test_all_seven_shared_theme_names(self):
        names = read_json(ROOT / "assets" / "ayo_theme_names.json")
        expected = {"theme_" + key for key in ("dark", "light", "creative", "relax", "arctic", "system", "emerald")}
        self.assertEqual(set(names), {code for code, _, _ in SettingsLogic.get_language_options()})
        for code, translations in names.items():
            with self.subTest(locale=code):
                self.assertEqual(set(translations), expected)
                self.assertTrue(all(isinstance(value, str) and value.strip() for value in translations.values()))
                self.assertTrue(all(SettingsLogic.load_strings(code)[key] == value for key, value in translations.items()))

    def test_native_labels_and_polish_regressions(self):
        options = {code: name for code, _, name in SettingsLogic.get_language_options()}
        self.assertEqual(options["hi"], "हिंदी")
        pl = read_json(I18N / "monitor_pl.json")
        self.assertEqual(pl["lang_ja"], "japoński")
        self.assertEqual(pl["distro"], "Dystrybucja")
        self.assertEqual(pl["arch"], "Architektura")
        self.assertEqual(pl["temp_unavailable"], "Brak danych")
        ja = read_json(I18N / "monitor_ja.json")
        self.assertEqual(ja["lang_ja"], "日本語")
