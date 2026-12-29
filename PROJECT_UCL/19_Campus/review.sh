#!/bin/bash
set -eu
cd "$(dirname "$0")"
PY=../../.venv/bin/python
v=$1;mod=$2;focus=$3;views=$4;ww=${5:-640};ss=${6:-3}
"$PY" build_campus.py "$v" --modules "$mod" --draft --start "${views%%,*}" --focus "$focus" >logs/"$v".log 2>&1
"$PY" audit_walk.py "$v" >logs/"${v}_walk.log" 2>&1
"$PY" make_plates.py "$v" "$views" --width "$ww" --spp "$ss" >>logs/"$v".log 2>&1
"$PY" tools/index_sheet.py "tests/$v.jpg" 394 3 tests/"${v}"_*.png
