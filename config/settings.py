import json
import os
import tempfile
from pathlib import Path


class ConfigManager:
    def __init__(self, config_file="config.json"):
        config_dir = Path.home() / ".config" / "AyoMONITOR"
        config_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = config_dir / config_file

        self.defaults = {
            "theme": "emerald",
            "theme_schema": 2,
            "language": "pl",
        }
        self.settings = self.load_config()

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if not isinstance(data, dict):
                    raise ValueError('Configuration must be an object')
                if data.get('theme_schema', 1) == 1:
                    if data.get('theme') == 'dark':
                        data['theme'] = 'emerald'
                    data['theme_schema'] = 2
                    try:
                        self._write_config({**self.defaults, **data})
                    except OSError as exc:
                        print(f'Nie można zapisać migracji motywu: {exc}')
                return {**self.defaults, **data}
            except Exception as e:
                print(f"Błąd ładowania pliku konfiguracyjnego ({self.config_path}): {e}")
        return self.defaults.copy()

    def save_config(self):
        self._write_config(self.settings)

    def _write_config(self, data):
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                             dir=self.config_path.parent,
                                             delete=False) as f:
                temporary = Path(f.name)
                json.dump(data, f, indent=4)
            os.replace(temporary, self.config_path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def get(self, key):
        return self.settings.get(key, self.defaults.get(key))

    def set(self, key, value):
        self.settings[key] = value
        self.save_config()
