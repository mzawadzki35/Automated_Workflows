"""Probe the exact course inputs or fetch them in a short-lived runner."""
import json
import os
from pathlib import Path
import sys
import zipfile
import requests

mode = sys.argv[1]
assert mode in ('probe','december','both')
rows = json.loads(Path('config/insar/katowice_inventory.json').read_text())
names = sorted({r['parent']+'.zip' for r in rows if mode != 'december' or r['date'] < '2020'})
folder = Path('data/katowice/slc')
if mode != 'probe':
    import asf_search as asf
    token = os.environ.pop('EARTHDATA_TOKEN','').strip()
    if not token:
        sys.exit('Set EARTHDATA_TOKEN in Actions secrets before selecting a pair.')
    try:
        session = asf.ASFSession().auth_with_token(token)
    except Exception:
        sys.exit('Earthdata authentication failed. Verify the token and ASF application approval.')
    folder.mkdir(parents=True,exist_ok=True)
for name in names:
    url = 'https://sentinel1.asf.alaska.edu/SLC/SB/' + name
    if mode == 'probe':
        try:
            with requests.get(url, headers={'Range':'bytes=0-3'}, stream=True, timeout=40) as r:
                print(name, 'anonymous HTTP', r.status_code, 'ZIP signature', next(r.iter_content(4),b'')==b'PK\x03\x04')
        except requests.RequestException:
            print(name, 'network probe failed')
        continue
    print('Fetching',name,flush=True)
    try:
        asf.download_urls(urls=[url],path=str(folder),session=session)
    except Exception:
        sys.exit('ASF download failed. Check account authorization, product availability and free disk.')
    with zipfile.ZipFile(folder/name) as z:
        if name[:-4]+'.SAFE/manifest.safe' not in z.namelist():
            sys.exit('Unexpected Sentinel product structure')
