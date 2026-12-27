"""Run from Lab08. The default action checks inputs without starting SNAP."""
import argparse
import csv
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eo_processing.insar import parse_config
from eo_processing import database

work = ROOT/'work'/'katowice'
evidence = work/'evidence'
manifest = work/'batch.json'
queries = (ROOT/'lab-insar/queries.sql').read_text(encoding='utf-8-sig').split(';')[:2]

def eo(*args):
    subprocess.run([sys.executable,'-m','eo_processing',*map(str,args)], cwd=ROOT, check=True)

southwest = ROOT/'config/insar/katowice_southwest_analysis.json'

def assess_december():
    if not southwest.is_file():
        sys.exit("Apply the instructor's Southwest ZIP to Lab08 before reassessing.")
    frozen=json.loads(manifest.read_text(encoding="utf8"))["frozen"]["members"][0]
    if frozen["spec"]["pair"] != {"reference":"2019-12-08","secondary":"2019-12-20"}:
        sys.exit("Use the saved December manifest with --manifest.")
    for folder,options in [('report_southwest',[]),('report_southwest_qc055',['--minimum-coherence','0.55'])]:
        args=['--manifest',manifest,'--analysis-config',southwest]
        eo('assess',*args,*options)
        eo('report',*args,'--out',work/folder)

def export():
    evidence.mkdir(exist_ok=True)
    with sqlite3.connect((work/'catalogue.sqlite').as_uri()+'?mode=ro', uri=True) as db:
        for name, query in zip(('qc','stages'),queries):
            if name=='qc':
                query=query.replace("WHERE r.stage", """WHERE json_extract(q.policy_json,'$.analysis_aoi_bbox')=json(?)
                    AND json_extract(q.policy_json,'$.transect')=json(?)
                    AND json_extract(q.policy_json,'$.reference_bbox')=json(?) AND r.stage""")
                settings=json.loads(southwest.read_text())
                cursor=db.execute(query, [json.dumps(settings[k]) for k in ('aoi_bbox','transect','reference_bbox')])
            else:
                cursor = db.execute(query)
            with (evidence/(name+'.csv')).open('w',newline='',encoding='utf8') as stream:
                writer = csv.writer(stream)
                writer.writerow([c[0] for c in cursor.description])
                writer.writerows(cursor)

def summary():
    with (evidence/'qc.csv').open(encoding='utf8') as f:
        rows = [r for r in csv.DictReader(f) if r['reference_day']=='2019-12-08' and r['backend']=='snap']
    by_threshold = {float(r['minimum_coherence']):r for r in rows}
    a,b = [by_threshold[t] for t in (0.05,0.55)]
    if a['attempt_id'] != b['attempt_id']:
        raise ValueError('Different attempts. Inspect qc.csv before comparing.')
    body = ['# Katowice · 8–20 December 2019','',
            'Both assessments use '+a['attempt_id']+'. Only the coherence cutoff changed. '
            'The mask keeps finite LOS pixels in the dominant reference component. '
            'A gap can reflect failed coherence or component selection and does not indicate zero motion.','']
    for r,folder in zip((a,b),('report_southwest','report_southwest_qc055')):
        body += [f"## Coherence ≥ {r['minimum_coherence']} · {r['usable_pixels']} usable pixels · {r['outcome']}",
                 f"Assessment {r['assessment_id']}. Gold line marks the profile. Positive LOS is toward the sensor.",
                 f'![Phase in radians, coherence and LOS in mm](../{folder}/maps.png)',
                 f'![Distance in km and LOS in mm](../{folder}/transect.png)','']
    delta = int(b['usable_pixels'])-int(a['usable_pixels'])
    body += [f'Change in usable pixels at 0.55 relative to 0.05: {delta:+d}. '
             'Reassessment reuses the interferogram. Changing the coherence estimation window would require new processing.']
    (evidence/'comparison.md').write_text('\n\n'.join(body),encoding='utf8')

def main():
    global manifest,work,evidence
    parser = argparse.ArgumentParser()
    parser.add_argument('--reassess',action='store_true',help='Use existing December outputs without running SNAP')
    parser.add_argument('--manifest',type=Path,default=manifest)
    parser.add_argument('--slc-dir', type=Path, help='Folder containing the original SLC archives')
    parser.add_argument('--run',action='store_true')
    parser.add_argument('--january',action='store_true',help='Include the second pair')
    parser.add_argument('--gpt', default='gpt')
    parser.add_argument('--snaphu',default='snaphu')
    args=parser.parse_args()
    if args.reassess:
        manifest=args.manifest.resolve()
        work=manifest.parent
        evidence=work/'evidence'
        assess_december()
        export()
        summary()
        return
    graph=ET.parse(ROOT/'eo_processing/insar_graphs/overview.xml')
    node=next(n for n in graph.findall('node') if len(n.findall('sources/*'))>1)
    print(node.attrib['id'],node.findtext('operator'))
    paths = {}
    for month in ('december','january'):
        config=ROOT/'config/insar'/(month+'_snap.json')
        conf,rows=parse_config(config)
        directory = args.slc_dir or config.parent/conf['slc_dir']
        files=sorted({(directory/(r['parent']+'.zip')).resolve() for r in rows})
        paths[month]=(conf,files)
        print(month,conf['pair'])
        for p in files:
            print('present' if p.is_file() else 'missing',p.name)
    binaries={k:shutil.which(getattr(args,k)) for k in ('gpt','snaphu')}
    print(binaries)
    if not args.run:
        return
    if not all(binaries.values()):
        sys.exit('Provide SNAP gpt and snaphu using --gpt and --snaphu.')
    work.mkdir(parents=True,exist_ok=True)
    for month in (('december','january') if args.january else ('december',)):
        conf,files=paths[month]
        for p in files:
            if not p.is_file():
                sys.exit('Missing '+str(p))
        conf['snap'].update({k:str(Path(v).resolve()) for k,v in binaries.items()})
        conf['inventory']=str(ROOT/'config/insar'/conf['inventory'])
        conf['slc_dir']=str(files[0].parent)
        config=work/(month+'.json')
        config.write_text(json.dumps(conf,indent=2),encoding='utf8')
        eo('prepare','--config',config,'--workspace',work)
        eo('run','--manifest',manifest)
        if month=='december':
            assess_december()
        export()
        summary()

if __name__=='__main__':
    main()
