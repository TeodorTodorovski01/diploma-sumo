#!/bin/sh
# Fetch OSM roads for the Skopje bbox (lat 41.90-42.10, lon 21.30-21.55) from Overpass.
cd "$(dirname "$0")"
curl -sS -A "sumo-map-builder/1.0" -H "Accept: */*" --fail -m 900 -o map.osm --data-urlencode 'data=[out:xml][timeout:600][bbox:41.90,21.30,42.10,21.55];
(way["highway"]["highway"!~"footway|path|pedestrian|steps|cycleway|bridleway|corridor|proposed|construction|platform|elevator|track|raceway"];);
(._;>;);
out meta;' https://overpass-api.de/api/interpreter
