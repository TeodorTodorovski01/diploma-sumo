"""TLS sanity metrics + PNGs. usage: check.py <label> <net.xml> <map.osm> [--png outdir]"""
import sys, math, itertools, re
import xml.etree.ElementTree as ET
import sumolib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

label, netf, osmf = sys.argv[1:4]
png = sys.argv[5] if len(sys.argv) > 5 else None
net = sumolib.net.readNet(netf, withInternal=False, withPrograms=False)
tls = net.getTrafficLights()
def nodes_of(t):
    return list({c[0].getFromNode().getID() if False else None for c in []})
# tls -> junction nodes (via node.getType == traffic_light and node.getID in tls id or cluster)
tl_nodes = {}
for t in tls:
    ns = {l[0].getEdge().getToNode() for l in [c[0] and (c[0],) for c in t.getConnections() if c[0]]}
    tl_nodes[t.getID()] = list(ns)
# crossing nodes from OSM
cross = []
for _, el in ET.iterparse(osmf):
    if el.tag == "node":
        tg = {c.get("k"): c.get("v") for c in el.findall("tag")}
        if tg.get("highway") == "crossing" or "crossing" in tg:
            cross.append(net.convertLonLat2XY(float(el.get("lon")), float(el.get("lat"))))
    if el.tag in ("node", "way"): el.clear()
def d(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
cen = {k: tuple(sum(c)/len(c) for c in zip(*[n.getCoord() for n in v])) for k, v in tl_nodes.items() if v}
# pairs of different TLS closer than 40 m (min distance between their junction nodes)
pairs = 0
ids = list(cen)
import bisect
for a, b in itertools.combinations(ids, 2):
    if abs(cen[a][0]-cen[b][0]) > 200 or abs(cen[a][1]-cen[b][1]) > 200: continue
    if min(d(n1.getCoord(), n2.getCoord()) for n1 in tl_nodes[a] for n2 in tl_nodes[b]) < 40: pairs += 1
# TLS nodes linked directly by a short edge (<40 m): "one intersection split into several signals"
tlnode = {n.getID(): k for k, v in tl_nodes.items() for n in v}
short = sum(1 for e in net.getEdges() if e.getFromNode().getID() in tlnode and e.getToNode().getID() in tlnode
            and tlnode[e.getFromNode().getID()] != tlnode[e.getToNode().getID()] and e.getLength() < 40)
joined = sum(1 for v in tl_nodes.values() if len(v) > 1 or any("cluster" in n.getID() for n in v))
# mid-block: <=2 distinct incoming neighbour nodes
mid = mid_cross = 0
for k, v in tl_nodes.items():
    inc = {e.getFromNode().getID() for n in v for e in n.getIncoming()}
    out = {e.getToNode().getID() for n in v for e in n.getOutgoing()}
    if len(inc | out) <= 2:
        mid += 1
        c = cen[k]
        if any(d(c, x) < 25 for x in cross): mid_cross += 1
print(f"{label}: tlLogic={len(tls)} pairs<40m={pairs} short-edge-links(<40m)={short} joined-clusters={joined} midblock={mid} midblock_with_osm_crossing={mid_cross} (osm crossing nodes {len(cross)})")
if png:
    # 6 busiest: most incoming lanes
    def lanes(k): return sum(e.getLaneNumber() for n in tl_nodes[k] for e in n.getIncoming())
    import json, os
    cf = f"{png}/areas.json"  # same 6 places (lon/lat) for old and new: chosen on the first run (new)
    if not os.path.exists(cf):
        top = sorted(cen, key=lanes, reverse=True)[:6]
        json.dump([net.convertXY2LonLat(*cen[k]) for k in top], open(cf, "w"))
    for i, (lon, lat) in enumerate(json.load(open(cf))):
        k = f"{lon:.4f},{lat:.4f}"
        fig, ax = plt.subplots(figsize=(7, 7)); cx, cy = net.convertLonLat2XY(lon, lat); R = 150
        for e in net.getNeighboringEdges(cx, cy, R):
            pass
        for e in net.getEdges():
            for l in e.getLanes():
                sh = l.getShape()
                if any(abs(x-cx) < R+50 and abs(y-cy) < R+50 for x, y in sh):
                    ax.plot(*zip(*sh), color="0.35", lw=1.2)
        for t2, c2 in cen.items():
            if abs(c2[0]-cx) < R and abs(c2[1]-cy) < R: ax.plot(*c2, "r*", ms=14)
        ax.set_xlim(cx-R, cx+R); ax.set_ylim(cy-R, cy+R); ax.set_aspect("equal")
        ax.set_title(f"{label} #{i+1} at {k}; red star = TLS"); fig.savefig(f"{png}/{label}-{i+1}.png", dpi=80); plt.close(fig)
