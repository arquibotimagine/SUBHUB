import json, os
from pathlib import Path
APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SUBHUB"
APP_DIR.mkdir(parents=True, exist_ok=True)
SETTINGS_FILE = APP_DIR / "settings.json"
DB_FILE = APP_DIR / "library.sqlite3"
DEFAULTS = {"tmdb_token":"","subdl_key":"","opensubtitles_key":"",
 "opensubtitles_user_agent":"SUBHUB v1.0","auto_rename":True,"overwrite":False}
def load_settings():
    data = DEFAULTS.copy()
    try: data.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except Exception: pass
    return data
def save_settings(data):
    SETTINGS_FILE.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
