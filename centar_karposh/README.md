# Centar + Karpoš

Cut from `skopje/skopjelite.net.xml` along the Centar and Karpoš municipal borders
(OSM boundaries in `skopje/demand/municipalities.geojson`, buffered ~150 m), so edge IDs
and traffic lights match the city net. 185 traffic-light controllers, about 450 km of road.

Rebuild (polygon printed by the snippet in the commit/PR notes):

    netconvert -s ../skopje/skopjelite.net.xml --keep-edges.in-geo-boundary "<lon,lat,...>" \
      --keep-edges.components 1 -o net.net.xml

Traffic: `--demand census` routes city-wide census trips on Skopje Lite and cuts them to
this area (`demand.cut_city_demand`), so through-traffic is included.
