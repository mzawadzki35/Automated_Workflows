#!/usr/bin/env bash
set -euo pipefail
: "${RUNNER_TEMP:?}"
cd "$RUNNER_TEMP"
df -h .
free -h
file=esa-snap_sentinel_linux-14.0.0.sh
curl -fsSL --retry 2 --max-time 420 "https://download.esa.int/step/snap/14.0/installers/$file" -o snap.sh ||
  curl -fsSL --retry 2 --max-time 420 "https://step.esa.int/downloads/14.0/installers/$file" -o snap.sh
sh snap.sh -q -dir "$PWD/esa"
rm snap.sh
curl -fsSL --retry 3 https://web.stanford.edu/group/radar/softwareandlinks/sw/snaphu/snaphu-v2.0.7.tar.gz -o snaphu.tar.gz
echo 'c03ac126f9a964321bb5d6fb5b4004728368da268d7cb8407bb295a8abe5b262  snaphu.tar.gz' | sha256sum -c -
tar xzf snaphu.tar.gz
make -C snaphu-v2.0.7/src CFLAGS=-O3
echo "$PWD/esa/bin" >> "$GITHUB_PATH"
echo "$PWD/snaphu-v2.0.7/bin" >> "$GITHUB_PATH"
