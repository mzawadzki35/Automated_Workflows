"""Build the personal QC database from the frozen inventory and course assessments."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
import sys
import tempfile

HERE=Path(__file__).resolve().parent
INVENTORY=HERE.parents[1]/'Lab10/submission/inventory.txt'

def build(db,items,assessments):
    db.executescript("""
    CREATE TABLE inventory(item_id TEXT PRIMARY KEY, acquired_at TEXT NOT NULL);
    CREATE TABLE results(
        item_id TEXT PRIMARY KEY REFERENCES inventory(item_id),
        attempt_id TEXT UNIQUE NOT NULL, request_id TEXT NOT NULL, assessment_id INTEGER UNIQUE NOT NULL,
        state TEXT NOT NULL CHECK(state IN ('accepted','review','rejected')),
        valid_pixels INTEGER NOT NULL, aoi_pixels INTEGER NOT NULL,
        mean_ndmi REAL, loss_group TEXT, reason TEXT NOT NULL, scl_json TEXT NOT NULL,
        CHECK(valid_pixels BETWEEN 0 AND aoi_pixels AND aoi_pixels>0),
        CHECK((state='accepted')=(mean_ndmi IS NOT NULL)));
    """)
    db.executemany("INSERT INTO inventory VALUES (?,?)",[
        (i,datetime.strptime(i.split('_')[2],'%Y%m%dT%H%M%S').strftime('%Y-%m-%dT%H:%M:%SZ')) for i in items])
    for a in assessments:
        if 'attempt_id' not in a:
            continue
        counts=a['scl_counts_in_aoi']
        assert sum(counts.values())==a['aoi_pixels']
        groups={'cloud / shadow':(3,8,9,10),'snow / ice':(11,),'dark / unclassified':(2,7),'missing / defective':(0,1)}
        losses={k:sum(counts[str(i)] for i in ids) for k,ids in groups.items()}
        losses['other exclusions']=max(0,a['aoi_pixels']-a['valid_pixels']-sum(losses.values()))
        state=a['outcome']
        if state=='accepted':
            assert a['valid_fraction']>=0.70
        group={'accepted':'usable','review':'review'}.get(state,max(losses,key=losses.get))
        db.execute("INSERT INTO results VALUES (?,?,?,?,?,?,?,?,?,?,?)",(
            a['member_id'],a['attempt_id'],a['request_id'],a['assessment_id'],state,
            a['valid_pixels'],a['aoi_pixels'],a['mean_ndmi'],group,a['reason'],json.dumps(counts)))
    db.executescript("""
    CREATE TABLE observations AS
      SELECT i.item_id,i.acquired_at,substr(i.acquired_at,1,10) AS day,
             CASE WHEN r.attempt_id IS NULL THEN 'unverified' ELSE 'succeeded' END AS processing_state,
             coalesce(r.state,'missing') AS state,r.valid_pixels,r.aoi_pixels,
             1.0*r.valid_pixels/r.aoi_pixels AS coverage,r.mean_ndmi,
             coalesce(r.loss_group,'no verified output') AS loss_group,
             r.reason,r.attempt_id,r.assessment_id,r.request_id
      FROM inventory i LEFT JOIN results r USING(item_id);
    CREATE UNIQUE INDEX obs_item ON observations(item_id);
    CREATE INDEX obs_day ON observations(day);
    """)
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert db.execute('SELECT count(*) FROM observations').fetchone()[0]==len(items)

if __name__=='__main__':
    items=INVENTORY.read_text().splitlines()
    data=json.loads(Path(sys.argv[1]).read_text())
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        target=Path(tmp)/'ndmi.sqlite'
        db=sqlite3.connect(target)
        try:
            build(db,items,data)
            print(db.execute("SELECT state,count(*) FROM observations GROUP BY state").fetchall())
        finally:
            db.close()
        target.replace(HERE/'ndmi.sqlite')
