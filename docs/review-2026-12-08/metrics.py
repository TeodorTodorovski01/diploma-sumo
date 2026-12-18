import sys, re, glob, os, statistics as st, xml.etree.ElementTree as ET
from collections import defaultdict
root = sys.argv[1]
rows = defaultdict(dict)
for d in glob.glob(f"{root}/*/s*"):
    arm, seed = d.split('/')[-2], int(d.split('/')[-1][1:])
    ti = f"{d}/tripinfo.xml"
    if not os.path.exists(ti): continue
    try: r = ET.parse(ti).getroot()
    except ET.ParseError: continue
    amb = None; dur=[]; tl=[]
    for t in r.iter('tripinfo'):
        if t.get('id') == 'amb0':
            if float(t.get('arrival')) >= 0: amb = float(t.get('duration'))  # arrival -1 = unfinished
        else: dur.append(float(t.get('duration'))); tl.append(float(t.get('timeLoss')))
    log = open(f"{d}/log", errors='ignore').read()
    rows[arm][seed] = dict(amb=amb, pdur=st.mean(dur), ploss=st.mean(tl), n=len(dur),
        tele=len(re.findall(r"Teleporting vehicle", log)), ambtele=len(re.findall(r"Teleporting vehicle 'amb0'", log)),
        coll=len(re.findall(r"[Cc]ollision", log)), ebrake=len(re.findall(r"emergency braking|braking", log)))
arms = sorted(rows)
print(f"{'arm':11} {'N':>3} {'amb mean':>8} {'amb med':>7} {'amb DNF':>7} {'pass dur':>8} {'pass loss':>9} {'arrived':>7} {'tele':>5} {'coll':>5} {'brake':>5}")
for a in arms:
    v = rows[a].values(); am=[x['amb'] for x in v if x['amb'] is not None]
    print(f"{a:11} {len(v):3} {st.mean(am) if am else float('nan'):8.1f} {st.median(am) if am else float('nan'):7.1f} {sum(x['amb'] is None for x in v):7} "
          f"{st.mean(x['pdur'] for x in v):8.1f} {st.mean(x['ploss'] for x in v):9.1f} {st.mean(x['n'] for x in v):7.0f} "
          f"{st.mean(x['tele'] for x in v):5.1f} {st.mean(x['coll'] for x in v):5.1f} {st.mean(x['ebrake'] for x in v):5.1f}")
def tq(n):
    from scipy.stats import t; return t.ppf(0.975, n - 1)
def paired(a, b, key):
    s = sorted(set(rows[a]) & set(rows[b]))
    d = [rows[b][k][key]-rows[a][k][key] for k in s if rows[a][k][key] is not None and rows[b][k][key] is not None]
    if len(d) < 2: return
    m, sd = st.mean(d), st.stdev(d); se = sd/len(d)**.5
    try:
        from scipy.stats import wilcoxon; p = wilcoxon(d).pvalue if any(d) else 1.0
    except Exception: p = float('nan')
    print(f"{b:>10} - {a:<10} [{key:5}] n={len(d):2} mean={m:+7.1f} 95%CI=[{m-tq(len(d))*se:+.1f},{m+tq(len(d))*se:+.1f}] wins={sum(x<0 for x in d)}/{len(d)} ties={d.count(0)} p={p:.3g}")
pairs = [("regular","bubble_sumo"),("bubble_sumo","bubble"),("regular","f140"),("regular","f170"),("regular","f210"),("regular","f260"),("fixed","f140"),("fixed","f170"),("fixed","f210"),("fixed","f260"),("bubble","l3d0"),("bubble","l3d2"),("bubble","l3d3"),("bubble","l1d1"),("bubble","l2d1"),("bubble","l4d1"),("bubble","l6d1"),("regular","bubble"),("fixed","bubble"),("stuck","bubble_plain"),("fixed_plain","bubble_plain"),("stuck","regular"),("stuck","fixed"),("stuck","fixed_plain"),("regular","fixed"),("fixed_plain","fixed"),("sumo_orig","own_orig"),("sumo_orig","sumo_pre"),("sumo_orig","own_pre"),("sumo_pre","own_pre"),("own_orig","own_pre"),("own_orig","repo_nopre"),("sumo_orig","sumo_50"),("repo_nopre","own_pre")]
for k in ("amb","ploss"):
    for a,b in pairs:
        if a in rows and b in rows: paired(a,b,k)
if '-v' in sys.argv:
    for a in arms: print(a, [rows[a][s]['amb'] for s in sorted(rows[a])])
