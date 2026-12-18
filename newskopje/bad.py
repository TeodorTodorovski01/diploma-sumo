"""Render worst old TLS clusters (old vs new), the 2 close pairs in new, and list old mid-block TLS near hospitals/boulevards."""
import sys, math, json, itertools
import sumolib, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OLD, NEW = sys.argv[1:3]; OUT = sys.argv[3]; HOSP = sys.argv[4]
def load(f):
    n = sumolib.net.readNet(f, withInternal=False, withPrograms=False)
    info = {}
    for t in n.getTrafficLights():
        nodes = {c[0].getEdge().getToNode() for c in t.getConnections()}
        pts = [x.getCoord() for x in nodes]
        info[t.getID()] = dict(nodes=nodes, c=tuple(sum(v)/len(v) for v in zip(*pts)), conns=t.getConnections())
    return n, info
def close(info):
    ids = list(info); res = {k: set() for k in ids}
    for a, b in itertools.combinations(ids, 2):
        if abs(info[a]["c"][0]-info[b]["c"][0]) > 250 or abs(info[a]["c"][1]-info[b]["c"][1]) > 250: continue
        if min(math.dist(x.getCoord(), y.getCoord()) for x in info[a]["nodes"] for y in info[b]["nodes"]) < 40:
            res[a].add(b); res[b].add(a)
    return res
def render(net, info, lon, lat, title, fn, R=130):
    cx, cy = net.convertLonLat2XY(lon, lat)
    fig, ax = plt.subplots(figsize=(7, 7))
    for e in net.getEdges():
        for l in e.getLanes():
            sh = l.getShape()
            if any(abs(x-cx) < R+60 and abs(y-cy) < R+60 for x, y in sh): ax.plot(*zip(*sh), color="0.4", lw=1.2)
    for k, v in info.items():
        c = v["c"]
        if abs(c[0]-cx) < R and abs(c[1]-cy) < R: ax.plot(*c, "r*", ms=15, zorder=5)
        for il, ol, _ in v["conns"]:
            (x1, y1), (x2, y2) = il.getShape()[-2], il.getShape()[-1]
            if abs(x2-cx) > R or abs(y2-cy) > R: continue
            L = math.hypot(x2-x1, y2-y1) or 1; nx, ny = -(y2-y1)/L*1.8, (x2-x1)/L*1.8
            ax.plot([x2-nx, x2+nx], [y2-ny, y2+ny], color="red", lw=2.5, zorder=4)
    ax.set_xlim(cx-R, cx+R); ax.set_ylim(cy-R, cy+R); ax.set_aspect("equal"); ax.set_title(title, fontsize=9)
    fig.savefig(fn, dpi=80); plt.close(fig)
old, oi = load(OLD); new, ni = load(NEW)
oc = close(oi)
def blv(i): return max([e.getLaneNumber() for n in oi[i]["nodes"] for e in n.getIncoming()] + [0])
score = {k: (len(v) * 10 + blv(k) * 3) for k, v in oc.items() if v}
picked = []
for k in sorted(score, key=score.get, reverse=True):
    if all(math.dist(oi[k]["c"], oi[p]["c"]) > 300 for p in picked): picked.append(k)
    if len(picked) == 6: break
for i, k in enumerate(picked, 1):
    lon, lat = old.convertXY2LonLat(*oi[k]["c"])
    print(f"bad {i}: {lon:.5f},{lat:.5f} close-TLS={len(oc[k])} max in-lanes={blv(k)}")
    render(old, oi, lon, lat, f"OLD bad #{i} ({lon:.4f},{lat:.4f}); star=TLS, red tick=stop line", f"{OUT}/bad-old-{i}.png")
    render(new, ni, lon, lat, f"NEW bad #{i} same view", f"{OUT}/bad-new-{i}.png")
nc = close(ni); seen = set(); j = 0
for a, bs in nc.items():
    for b in bs:
        if (b, a) in seen: continue
        seen.add((a, b)); j += 1
        c = tuple((p+q)/2 for p, q in zip(ni[a]["c"], ni[b]["c"])); lon, lat = new.convertXY2LonLat(*c)
        d = min(math.dist(x.getCoord(), y.getCoord()) for x in ni[a]["nodes"] for y in ni[b]["nodes"])
        print(f"pair {j}: {lon:.5f},{lat:.5f} dist={d:.0f} m")
        render(new, ni, lon, lat, f"NEW close pair #{j} ({lon:.4f},{lat:.4f}) dist {d:.0f} m", f"{OUT}/pair-new-{j}.png")
# mid-block old near hospital / boulevard
H = [(e.get("lon", e.get("center", {}).get("lon")), e.get("lat", e.get("center", {}).get("lat"))) for e in json.load(open(HOSP))["elements"]]
H = [old.convertLonLat2XY(float(a), float(b)) for a, b in H if a]
mid = []
for k, v in oi.items():
    nb = {e.getFromNode().getID() for n in v["nodes"] for e in n.getIncoming()} | {e.getToNode().getID() for n in v["nodes"] for e in n.getOutgoing()}
    if len(nb) <= 2: mid.append(k)
hosp = [k for k in mid if any(math.dist(oi[k]["c"], h) < 300 for h in H)]
bl = [k for k in mid if blv(k) >= 2]
print(f"hospitals in OSM: {len(H)}; old midblock {len(mid)}; near hospital(<300m) {len(hosp)}; on 2+ lane road {len(bl)}; either {len(set(hosp)|set(bl))}")
for k in (hosp[:2] + [x for x in bl if x not in hosp][:3])[:3]:
    lon, lat = old.convertXY2LonLat(*oi[k]["c"]); print("example", f"{lon:.5f},{lat:.5f}", "hospital" if k in hosp else "boulevard")
