import sqlite3
from .config import DB_FILE
def init_db():
    with sqlite3.connect(DB_FILE) as c:
        c.execute('''CREATE TABLE IF NOT EXISTS library (
        id INTEGER PRIMARY KEY AUTOINCREMENT, media_type TEXT, tmdb_id INTEGER,
        imdb_id TEXT, title TEXT, year TEXT, season INTEGER, episode INTEGER,
        video_path TEXT, subtitle_path TEXT, provider TEXT, language TEXT,
        added_at DATETIME DEFAULT CURRENT_TIMESTAMP)''')
def add_download(row):
    with sqlite3.connect(DB_FILE) as c:
        c.execute("INSERT INTO library(media_type,tmdb_id,imdb_id,title,year,season,episode,video_path,subtitle_path,provider,language) VALUES(?,?,?,?,?,?,?,?,?,?,?)",row)
def get_downloads():
    with sqlite3.connect(DB_FILE) as c:
        return c.execute("SELECT title,season,episode,language,provider,subtitle_path,added_at FROM library ORDER BY id DESC LIMIT 500").fetchall()
