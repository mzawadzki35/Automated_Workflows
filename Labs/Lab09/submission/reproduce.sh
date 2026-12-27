#!/usr/bin/env bash
# Run in Bash on Linux or WSL with the course package installed.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---docker}
case "$mode" in
  --native) target=native ;;
  --docker) target=container; docker image inspect eo-processing:1.4.0 >/dev/null ;;
  *) echo "Use --native or --docker"; exit 2 ;;
esac
out=$(mktemp -d "$PWD/lab09.XXXXXX")
echo "Results: $out"
p="$out/Krakow"
mkdir "$p"
cp -r Krakow/config Krakow/inputs "$p/"
native() { python -m eo_processing "$@"; }
container() {
  docker run --rm --platform linux/amd64 --network none --user "$(id -u):$(id -g)" \
    --env "EO_PROCESSING_IMAGE_ID=$image" \
    --mount "type=bind,source=$p,target=/project" \
    --mount "type=bind,source=$p/inputs,target=/project/inputs,readonly" \
    eo-processing:1.4.0 "$@"
}
process_case() {
  local runner=$1 base=$2 name=$3
  local manifest="$base/$name/batch.json"
  if [[ $name != threshold ]]; then
    "$runner" doctor > "$out/$name-doctor.json"
    "$runner" init --database "$base/$name.sqlite"
    "$runner" register --database "$base/$name.sqlite" --bundle "$base/inputs"
  fi
  "$runner" plan --config "$base/config/$name.json" --out "$manifest"
  "$runner" run --manifest "$manifest"
  "$runner" assess --manifest "$manifest"
  "$runner" report --manifest "$manifest" --out "$base/$name/report"
}
process_case native "$p" native
if [[ $mode == --docker ]]; then
  image=$(docker image inspect --format '{{.Id}}' eo-processing:1.4.0)
  process_case container /project container
  python compare_runs.py "$p/native" "$p/container" > "$out/comparison.json"
fi
cp -a "$p" "$out/Krakow moved"
mv "$p" "$out/Krakow-original"
p="$out/Krakow moved"
native status --manifest "$p/$target/batch.json" > "$out/status.json"
native integrity --database "$p/$target.sqlite" > "$out/integrity.json"
python - "$p/$target" "$out" <<'PY'
import json,re,sys
from pathlib import Path
w,out=map(Path,sys.argv[1:])
report=w/'report'
links=re.findall(r"""href=['"]([^'"]+)['"]""",(report/'index.html').read_text())
assert len(links)>=4 and all((report/link).is_file() for link in links)
attempt=json.loads((report/'report.json').read_text())['members'][0]['result']['attempt_id']
assert attempt==json.loads((out/'status.json').read_text())['members'][0]['result']['attempt_id']
assert json.loads((out/'integrity.json').read_text())['integrity']=='ok'
if w.name=='container':
    comparison=json.loads((out/'comparison.json').read_text())
    assert comparison['agreement'] and comparison['attempt_ids'][1]==attempt
(out/'verified_attempt.txt').write_text(attempt+'\n')
PY
native report --manifest "$p/$target/batch.json" --out "$p/$target/report_moved"
process_case native "$p" threshold
python submission/check_results.py "$p" > "$out/threshold_results.json"
echo "Verified results: $out"
