#!/bin/sh
# Build newskopje.net.xml from map.osm (run ./fetch.sh first to refresh map.osm).
set -e
cd "$(dirname "$0")"
V=/home/ttodorovski/diploma-sumo/venv
TYP=$(ls $V/lib/python*/site-packages/sumo_data/data/typemap/osmNetconvert.typ.xml | head -1)
$V/bin/netconvert --osm-files map.osm -o newskopje.net.xml \
  --type-files "$TYP",types.typ.xml \
  --keep-edges.by-type highway.motorway,highway.motorway_link,highway.primary,highway.secondary,highway.secondary_link,highway.tertiary,highway.tertiary_link,highway.unclassified,highway.residential,highway.living_street \
  --keep-edges.by-vclass passenger,emergency \
  --junctions.join --junctions.join-dist 15 \
  --tls.join --tls.join-dist 30 \
  --tls.guess-signals --tls.guess-signals.dist 25 \
  --tls.discard-simple --tls.uncontrolled-within \
  --osm.turn-lanes --roundabouts.guess --ramps.guess \
  --remove-edges.isolated --geometry.remove \
  --no-warnings --junctions.corner-detail 5 --junctions.limit-turn-speed 5.5 \
  --output.street-names false
