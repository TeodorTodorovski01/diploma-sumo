#!/bin/sh
# usage: smoke.sh <label> <net.xml> <outdir>  -- seed 1, ~6000 cars over 1800 s on the given net
V=/home/ttodorovski/diploma-sumo/venv; L=$1; NET=$2; S=$3; mkdir -p "$S"
RT=$(ls $V/lib*/python*/site-packages/sumo/tools/randomTrips.py | head -1)
$V/bin/python "$RT" -n "$NET" -b 0 -e 1800 -p 0.3 --seed 1 --vclass passenger --prefix v --min-distance 1000 --validate -r "$S/$L.rou.xml" -o "$S/$L.trips.xml"
$V/bin/sumo -n "$NET" -r "$S/$L.rou.xml" --end 1800 --seed 1 --no-step-log --no-warnings --tripinfo-output "$S/$L.tripinfo.xml" --statistic-output "$S/$L.stats.xml" --time-to-teleport 300
