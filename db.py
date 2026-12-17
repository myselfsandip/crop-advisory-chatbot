import sqlite3
from content import ADVICE,CROPS,TOPICS

SCHEMA="""
CREATE TABLE IF NOT EXISTS crops(code TEXT PRIMARY KEY,name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS advisories(id INTEGER PRIMARY KEY,crop TEXT NOT NULL REFERENCES crops(code),topic TEXT NOT NULL,en TEXT NOT NULL,hi TEXT NOT NULL,bn TEXT NOT NULL,UNIQUE(crop,topic));
CREATE TABLE IF NOT EXISTS consultation_history(id INTEGER PRIMARY KEY,visitor TEXT NOT NULL,advisory_id INTEGER NOT NULL REFERENCES advisories(id),created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS feedback(consultation_id INTEGER PRIMARY KEY REFERENCES consultation_history(id),helpful INTEGER NOT NULL CHECK(helpful IN(0,1)));
"""

def connect(path):
    con=sqlite3.connect(path)
    con.row_factory=sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con

def init_db(path):
    con=connect(path)
    with con:
        con.executescript(SCHEMA)
        for code,names in CROPS.items():
            con.execute("INSERT OR IGNORE INTO crops VALUES(?,?)",(code,names[0]))
            for topic,texts in zip(TOPICS,ADVICE[code]):
                con.execute("INSERT INTO advisories(crop,topic,en,hi,bn) VALUES(?,?,?,?,?) ON CONFLICT(crop,topic) DO UPDATE SET en=excluded.en,hi=excluded.hi,bn=excluded.bn",(code,topic,*texts))
    con.close()
