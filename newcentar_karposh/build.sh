#!/bin/sh
# Cut newskopje along the municipal border(s): Centar,Karposh (OSM boundary buffered ~150 m).
set -e
cd "$(dirname "$0")"
V=/home/ttodorovski/diploma-sumo/venv/bin
POLY=$($V/python -I - <<'PY'
import json
from shapely.geometry import shape
from shapely.ops import unary_union
d = json.load(open("../skopje/demand/municipalities.geojson"))
names = "Centar,Karposh".split(",")
g = unary_union([shape(f["geometry"]) for f in d["features"] if f["properties"]["name"] in names])
g = g.buffer(0.0015).simplify(0.0002)
print(",".join(f"{x:.5f},{y:.5f}" for x, y in g.exterior.coords))
PY
)
$V/netconvert -s ../newskopje/newskopje.net.xml --keep-edges.in-geo-boundary "$POLY" \
  --keep-edges.components 1 --no-warnings -o net.net.xml
