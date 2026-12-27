"""Check the December pair using only the standard library, then run on request."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import webbrowser
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
PROGRAMS = Path(os.environ.get("ProgramFiles", "C:/Program Files"))
CONFIG = ROOT / "config" / "insar"

def pair():
    config = json.loads((CONFIG / "december_snap.json").read_text())
    rows = json.loads((CONFIG / config["inventory"]).read_text())
    return sorted({row["parent"] + ".zip" for row in rows
                   if row["date"] in config["pair"].values()})

def valid(path):
    if not path.is_file():
        return False
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            base = path.stem + ".SAFE/"
            return base + "manifest.safe" in names and any(
                n.startswith(base + "measurement/s1b-iw2-slc-vv-") and n.endswith(".tiff")
                for n in names)
    except (OSError, zipfile.BadZipFile):
        return False

def locate(name, explicit, candidates):
    if explicit:
        return shutil.which(str(explicit))
    return shutil.which(name) or next((str(p) for p in candidates if p.is_file()), None)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--download", action="store_true", help="Open missing scenes in your browser")
    parser.add_argument("--slc-dir", type=Path)
    parser.add_argument("--gpt")
    parser.add_argument("--snaphu")
    args = parser.parse_args()
    names = pair()
    folders = [args.slc_dir] if args.slc_dir else [ROOT/"data/katowice/slc", HOME/"Downloads"]
    folder = max(folders, key=lambda d: sum(valid(d/n) for n in names))
    ready = True
    print("SLC:", folder)
    for name in names:
        if valid(folder/name):
            print("OK", name)
        else:
            ready = False
            print("Missing or invalid ZIP archive:", name)
            url = "https://datapool.asf.alaska.edu/SLC/SB/" + name
            print(url)
            if args.download and not any(valid(d/name) for d in folders):
                webbrowser.open_new_tab(url)
    gpt = locate("gpt.exe", args.gpt, [PROGRAMS/d/"bin/gpt.exe" for d in ("esa-snap","snap","SNAP")])
    snaphu = locate("snaphu.exe", args.snaphu, (HOME/".snap/auxdata").glob("**/snaphu.exe"))
    print("SNAP GPT:", gpt or "not found")
    print("SNAPHU:", snaphu or "not found")
    missing = [m for m in ("numpy","rasterio","matplotlib","fsspec") if not importlib.util.find_spec(m)]
    if missing:
        print("Missing Python packages:", ", ".join(missing))
        print("python -m pip install -r requirements.txt")
    if not ready or not gpt or not snaphu or missing:
        sys.exit("Resolve the issues above and try again. Keep both ZIP archives in the same folder.")
    if args.run:
        subprocess.run([sys.executable, str(ROOT/"submission/katowice.py"), "--run",
                        "--slc-dir", str(folder.resolve()), "--gpt", str(Path(gpt).resolve()),
                        "--snaphu", str(Path(snaphu).resolve())], cwd=ROOT, check=True)
        print(ROOT/"work/katowice/evidence/comparison.md")
    else:
        print("All checks passed. Add --run to start processing.")

if __name__ == "__main__":
    main()
