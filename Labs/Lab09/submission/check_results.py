"""Run from Lab09 with the path to the relocated project."""
import json, re, sqlite3, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare_runs import load_case

root = Path(sys.argv[1]).resolve()
a, b = [load_case(root / name) for name in ('native','threshold')]
with sqlite3.connect((root/'native.sqlite').as_uri()+'?mode=ro', uri=True) as db:
    db.row_factory = sqlite3.Row
    rows = [dict(row) for row in db.execute("""
        SELECT a.attempt_id, json_extract(r.normalized_json,'$.parameters.threshold') AS threshold,
               a.status, q.outcome AS qc
        FROM processing_attempts a JOIN processing_requests r USING (request_id)
        LEFT JOIN latest_scientific_qc q USING (attempt_id)
        ORDER BY a.started_at""")]
for case, name in zip((a,b), ('native','threshold')):
    report = root/name/'report'
    links = re.findall(r"href=['\"]([^'\"]+)['\"]", (report/'index.html').read_text(encoding='utf8'))
    assert len(links)>=4 and all((report/link).is_file() for link in links)
    row = next(r for r in rows if r['attempt_id']==case[1])
    row.update(case[3]['product_metrics'], valid_pixels=case[3]['valid_pixels'])
    assert row['qc']==case[2]['outcome']
for role in ('index','valid_mask'):
    np.testing.assert_array_equal(a[4][role][-1], b[4][role][-1])
x,y = a[4]['water'][-1], b[4]['water'][-1]
lost = (x==1)&(y==0)
assert not ((x==0)&(y==1)).any()
v = a[4]['index'][-1][lost]
assert np.all((v>0)&(v<=0.15))
print(json.dumps(dict(attempts=rows, index_equal=True, valid_mask_equal=True,
                      lost_pixels=int(lost.sum()), lost_m2=int(lost.sum()*a[3]['pixel_area_m2']),
                      lost_index_range=[float(v.min()),float(v.max())] if v.size else []),indent=2))
