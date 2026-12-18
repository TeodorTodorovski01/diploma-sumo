# forbidden/ - old maps, do not use for results

Moved here (not deleted) so nothing picks them up by accident:

- `skopje/` - first OSM Skopje net, `skopjelite.net.xml`, sumocfgs, gui-check, old README.
  (`skopje/demand/` stays in place: `centar/demand.py` reads census data from it.)
- `skopje_lite.net.xml` - older copy of Skopje Lite.
- `centar/` - old Centar map, routes, trips, tripinfo files.
- `centar_karposh/` - cut of Skopje Lite.

Why: their traffic signals are broken. Skopje Lite has 339 signals where the real city has
about 90-120, and many signals sit inside crossings. All training and testing now uses
maps derived from `newskopje/` (123 merged signals): `newskopje`, `newcentar`,
`newcentar_karposh`.

Do not use anything here for results. `scenario.py --map` no longer accepts these maps.
