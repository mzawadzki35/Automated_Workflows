"""Reproduce the 2025 Las Wolski run with EO Processing 1.4.0."""
import json
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from eo_processing import database, acquisition, planning, runner, qc
from eo_processing.common import write_json

ROOT = Path(__file__).resolve().parent
WORK = ROOT / 'work'
BOX = [19.84, 50.04, 19.87, 50.06]
FIRST = 'S2C_T34UDA_20250605T095638_L2A'

def fetch(item):
    cfg = WORK / (item + '.json')
    write_json(cfg, dict(aois={'las_wolski': BOX}, item_ids=[item], bands=['nir08','swir16','scl']))
    for i in range(3):
        folder = WORK / f'{item}-{i}'
        try:
            acquisition.acquire(cfg, folder)
            return folder
        except Exception as exc:
            print(item, type(exc).__name__, str(exc)[:160], flush=True)
            time.sleep(2**i)
    return None

def process(items, bundles):
    db = WORK/'catalogue.sqlite'
    database.initialize(db, project_root=ROOT)
    jobs = []
    for item, bundle in zip(items,bundles,strict=True):
        if bundle is None:
            continue
        database.register_bundle(db,bundle)
        jobs.append(dict(member_id=item,item_id=item,aoi_bbox=BOX,product='ndmi',
            plugin='../extensions/my_product.py',parameters={'epsilon':1e-6},
            preparation=dict(resolution_m=20,mask_policy='scl',excluded_scl=[0,1,2,3,7,8,9,10,11])))
    cfg, batch = WORK/'plan.json', WORK/'batch.json'
    write_json(cfg,dict(database='catalogue.sqlite',workspace='.',max_attempts=2,jobs=jobs))
    planning.freeze(cfg,batch)
    result = runner.run(batch)
    print('Processing complete:',result['complete'])
    assessments = qc.assess(batch,0.70)['assessments']
    export = WORK/'export'
    export.mkdir()
    with database.connect(db,readonly=True) as c:
        for a in assessments:
            if 'attempt_id' not in a:
                continue
            row = c.execute('SELECT request_id, metrics_json FROM scientific_qc_assessments WHERE assessment_id=?',(a['assessment_id'],)).fetchone()
            a['request_id']=row[0]
            m=json.loads(row[1])
            a.update({k:m[k] for k in ('aoi_pixels','valid_pixels','valid_fraction','scl_counts_in_aoi')})
            a['mean_ndmi']=m['product_metrics']['mean_ndmi'] if a['outcome']=='accepted' else None
            if a['member_id']==FIRST:
                for file in ('index.tif','valid_mask.tif','receipt.json'):
                    shutil.copy(WORK/'outputs'/a['attempt_id']/file,export/file)
    write_json(export/'assessments.json',assessments)
    print('Expected, processed:',len(items),len(assessments))

if __name__=='__main__':
    items=(ROOT/'inventory.txt').read_text().splitlines()
    WORK.mkdir()
    with ThreadPoolExecutor(max_workers=5) as pool:
        process(items,pool.map(fetch,items))
