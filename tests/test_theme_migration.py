import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from config.settings import ConfigManager


class ThemeMigrationTests(unittest.TestCase):
    def test_existing_dark_migrates_once(self):
        with tempfile.TemporaryDirectory() as home, patch.object(Path, "home", return_value=Path(home)):
            path = Path(home) / ".config" / "AyoMONITOR" / "config.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"theme": "dark", "language": "pl", "extra": 7}))
            cfg = ConfigManager()
            self.assertEqual(cfg.get("theme"), "emerald")
            self.assertEqual(cfg.get("extra"), 7)
            self.assertEqual(json.loads(path.read_text())["theme_schema"], 2)
            cfg.set("theme", "dark")
            self.assertEqual(ConfigManager().get("theme"), "dark")

    def test_fresh_default_and_other_existing_selection(self):
        with tempfile.TemporaryDirectory() as home, patch.object(Path, "home", return_value=Path(home)):
            cfg = ConfigManager()
            self.assertEqual(cfg.get("theme"), "emerald")
            cfg.config_path.write_text(json.dumps({"theme": "arctic", "language": "en"}))
            cfg = ConfigManager()
            self.assertEqual(cfg.get("theme"), "arctic")
            self.assertEqual(cfg.get("language"), "en")
