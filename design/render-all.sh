#!/usr/bin/env bash
# Full-quality renders of every picture. Set PYTHON to use a different Python.
set -e
cd "$(dirname "$0")"; export FINAL=1; P="${PYTHON:-python}"
"$P" labels.py
"$P" bottle.py 100 320 lay-0c lay-0m lay-0a lay-1a lay-2a lay-3a lay-4a lay-5a
"$P" bottle.py 85 320 sun-0 sun-1 sun-2 sun-3 sun-4 sun-5 cap-0 open-2 foot-2 vials-0
"$P" bottle.py 90 300 group one near
"$P" bottle.py 100 260 wide-2 tall-2 bed-3 long-0 row-0 mid-1 box-0 top-5
