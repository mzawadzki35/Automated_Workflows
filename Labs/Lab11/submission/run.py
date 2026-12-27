"""Run all four time frames against the personal read-only database."""
from datetime import date
from pathlib import Path
import sqlite3
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from run_query import period, show

def run(cadence,day,db):
    start,stop=period(cadence,day)
    print(f'{cadence} UTC [{start}, {stop})')
    sql=(HERE/'queries'/f'my_{cadence}.sql').read_text(encoding='utf8')
    for query in sql.split(';'):
        if not query.strip():
            continue
        print(next(line[3:] for line in query.splitlines() if line.startswith('-- Q')))
        show(db.execute(query,dict(start=start.isoformat(),stop=stop.isoformat(),fresh=10)))

if __name__=='__main__':
    day=date.fromisoformat(sys.argv[1] if len(sys.argv)>1 else '2025-06-05')
    with sqlite3.connect((HERE/'ndmi.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        for cadence in ('weekly','monthly','quarterly','yearly'):
            run(cadence,day,db)
