"""Read-only checks on the submitted results, with missing-scene replay in memory."""
import json
import sqlite3
from build import HERE, INVENTORY, build
from run import period, date

def query(c, name, i, day):
    start,stop=period(name,date.fromisoformat(day))
    sql=(HERE/'queries'/f'my_{name}.sql').read_text().split(';')[i]
    return c.execute(sql,dict(start=start.isoformat(),stop=stop.isoformat(),fresh=10)).fetchall()

def verify():
    assessments=json.loads((INVENTORY.parent/'result/assessments.json').read_text())
    items=INVENTORY.read_text().splitlines()
    db=sqlite3.connect((HERE/'ndmi.sqlite').as_uri()+'?mode=ro', uri=True)
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
    assert not db.execute("SELECT * FROM observations WHERE (state='accepted')<>(mean_ndmi IS NOT NULL)").fetchall()
    assert query(db,'yearly',1,'2025-06-05')==[(201,173,62,54)]
    assert query(db,'weekly',1,'2025-06-05')[0][0:3]==('2025-06-05',3,0.3621)
    assert query(db,'monthly',1,'2025-06-05')==[('2025-05-21','2025-06-05',15)]
    assert query(db,'quarterly',0,'2025-06-05')[1]==('2025-05',16,2,2,'sparse')
    for month in range(1,13):
        for cadence,n in [('weekly',2),('monthly',2),('quarterly',1),('yearly',2)]:
            for i in range(n):
                query(db,cadence,i,f'2025-{month:02}-01')
    # Remove the accepted scene only from results. Its expected row must survive.
    replay=sqlite3.connect(':memory:')
    item='S2C_T34UDA_20250605T095638_L2A'
    build(replay,items,[a for a in assessments if a['member_id']!=item])
    assert replay.execute("SELECT state,mean_ndmi,attempt_id FROM observations WHERE item_id=?",(item,)).fetchone()==('missing',None,None)
    r=query(replay,'weekly',1,'2025-06-05')[0]
    assert (r[0],r[1],r[-1])==('2025-05-21',18,'stale')
    assert query(replay,'weekly',1,'2024-12-01')[0][-1]=='no result'
    print('Passed: integrity, withheld values, date counts, all cadences, lookback, missing and stale cases.')
    print('Replay with 5 June missing at 8 June close:',r)
    db.close()
    replay.close()

if __name__=='__main__':
    verify()
