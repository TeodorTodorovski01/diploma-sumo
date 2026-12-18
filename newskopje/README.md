# newskopje: Skopje network with merged traffic lights

Replacement for `skopje/skopjelite.net.xml`, which had 339 traffic-light systems
(one per OSM `highway=traffic_signals` approach node, never merged), so one real
intersection became several signals, some inside the crossing. Skopje's traffic
centre controls roughly 90-120 intersections. No official open road network exists,
so this is OSM, rebuilt with signal merging.

## Source
- OpenStreetMap via Overpass API (`fetch.sh`), downloaded 2026-12-18 (osm_base 2026-12-18T22:22:20Z).
- Bbox lon 21.30-21.55, lat 41.90-42.10 (same as the old map). Roads only, no footways/service/tracks.
- Licence: map data (c) OpenStreetMap contributors, ODbL, https://www.openstreetmap.org/copyright

## Build
`./fetch.sh` (optional, refreshes `map.osm`), then `./build.sh` (about 8 s). The 81 MB
`newskopje.net.xml` is git-ignored; run `build.sh` after checkout.

```
netconvert --osm-files map.osm -o newskopje.net.xml --type-files <osmNetconvert.typ.xml>,types.typ.xml \
  --keep-edges.by-type highway.motorway,highway.motorway_link,highway.primary,highway.secondary,highway.secondary_link,highway.tertiary,highway.tertiary_link,highway.unclassified,highway.residential,highway.living_street \
  --keep-edges.by-vclass passenger,emergency --junctions.join --junctions.join-dist 15 \
  --tls.join --tls.join-dist 30 --tls.guess-signals --tls.guess-signals.dist 25 \
  --tls.discard-simple --tls.uncontrolled-within --osm.turn-lanes --roundabouts.guess --ramps.guess \
  --remove-edges.isolated --geometry.remove --junctions.corner-detail 5 --junctions.limit-turn-speed 5.5
```
Road classes = those in the old Lite map (its 2 `service` edges dropped). `types.typ.xml`
sets urban default speeds (60 primary, 50 secondary/tertiary/residential, 20 living street, 90 motorway)
where OSM has no `maxspeed`. Distances were not tuned beyond the given start values.
Turn-restriction relations were not downloaded.

## Check numbers (old = skopjelite, new = this map) -- `check.py`
| metric | old | new |
|---|---|---|
| tlLogic | 339 | 123 |
| TLS pairs closer than 40 m | 354 | 2 |
| TLS joined from several nodes/clusters | 132 | 84 |
| TLS joined by an edge < 40 m to another TLS | 121 | 2 |
| mid-block TLS (<=2 neighbours) | 189 (187 near an OSM crossing node, but crossings are everywhere, 25 m test is weak) | 0 |

Smoke test (`smoke.sh`, randomTrips seed 1, -p 0.3, 1800 s, 6001 trips, passenger, teleport 300 s).
Different networks give different random routes, so this is a rough comparison. Trip stats cover only
vehicles that arrived within 1800 s (old 2314, new 2592):
| | old | new |
|---|---|---|
| teleports | 168 (81 jam, 82 yield, 5 wrong lane) | 2 |
| mean speed of arrived (m/s) | 11.84 | 11.82 |
| mean waiting time of arrived (s) | 113.6 | 85.3 |
| still running at t=1800 | 3665 | 3404 |
| mean route length (m) | 7828 | 8853 |

PNGs of the same 6 busiest signalised areas (most incoming lanes in new) in `check/old-N.png`
and `check/new-N.png`; red star = TLS.

## Demand
`python centar/scenario.py --map newskopje --demand census ...` works unchanged (verified, 500 vehicles,
400 s): census demand (`centar/demand.py`) places zones by lon/lat and edge speed/length,
not by edge id. Not checked: `centar_karposh` cut (`CUT_FROM`) is tied to skopjelite.
