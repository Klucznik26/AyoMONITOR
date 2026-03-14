import json
import os
from pathlib import Path

class ConfigManager:
    def __init__(self, config_file="config.json"):
        # Użyj standardowego katalogu konfiguracyjnego użytkownika
        config_dir = Path.home() / ".config" / "AyoMONITOR"
        # Upewnij się, że katalog istnieje
        config_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = config_dir / config_file
        
        self.defaults = {
            "theme": "dark",
            "language": "pl"
        }
        self.settings = self.load_config()

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return {**self.defaults, **data}
            except Exception as e:
                print(f"Błąd ładowania pliku konfiguracyjnego ({self.config_path}): {e}")
        return self.defaults.copy()

    def save_config(self):
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.settings, f, indent=4)

    def get(self, key):
        return self.settings.get(key, self.defaults.get(key))

    def set(self, key, value):
        self.settings[key] = value
        self.save_config()