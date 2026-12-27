"""Build a standalone evidence table from configuration and instructor figure labels."""
import csv
import json
from pathlib import Path
import sqlite3

here = Path(__file__).resolve().parent
config = here.parent/'config'/'insar'
original = json.loads((config/'december_snap.json').read_text())
sw = json.loads((config/'katowice_southwest_analysis.json').read_text())
with sqlite3.connect(here/'profile.sqlite') as db:
    db.execute("""CREATE TABLE IF NOT EXISTS demonstrations(
        name TEXT PRIMARY KEY, policy TEXT NOT NULL, valid_samples INTEGER,
        total_samples INTEGER, source TEXT NOT NULL)""")
    db.executemany("INSERT OR REPLACE INTO demonstrations VALUES (?,?,?,?,?)", [
        ('Original',json.dumps(original['qc']),None,None,'december_snap.json, no sample count supplied'),
        ('Southwest',json.dumps(sw),226,300,'katowice_southwest_analysis.json and instructor transect legend')
    ])
    cur = db.execute((here/'profile.sql').read_text())
    with (here/'profile.csv').open('w',newline='',encoding='utf8') as f:
        writer=csv.writer(f)
        writer.writerow([c[0] for c in cur.description])
        writer.writerows(cur)
