# newcentar_karposh

newskopje cut along the Centar + Karposh municipal border (OSM boundaries in
`skopje/demand/municipalities.geojson`, buffered ~150 m). Signals are newskopje's own,
unchanged (only the cut). 66 traffic-light controllers, 5147 edges (without internal lanes).

Rebuild: `./build.sh` (needs `newskopje/newskopje.net.xml`, built by `newskopje/build.sh`).
It runs `netconvert -s ../newskopje/newskopje.net.xml --keep-edges.in-geo-boundary "<polygon>" --keep-edges.components 1 -o net.net.xml`.
`net.net.xml` is git-ignored.

Traffic: `--demand census` routes city trips on newskopje and cuts them to this map
(`demand.cut_city_demand`). `--vehicles N` random demand also works.
