#!/usr/bin/env python3
"""A2 empirical ceiling (option A, fixed cell sets). Read-only on the repo (git show). No GPU. Run: python3 -I ceiling_final.py"""
import sys, os, json, re, csv, subprocess
from collections import defaultdict, Counter
SC = '/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad'
OUTD = SC + '/a2_final'
sys.path.insert(0, SC + '/blockscore'); sys.argv = ['x']
import block_score as B
B.ensure_code(); FD = B.load_modules(); E = FD.C.E
REUSED = {
 'mooncake-v3_n16_s4_1200s_h27_3t_L3_epg_rq30', 'mooncake-v2-dedup_n16_s4_1200s_h27_3t_L3_epg_rq30',
 'eco-llm-slo_n16_s4_1200s_h27_3t_L3_epg_rq30', 'attentionstore-prefetch-livefix_n16_s4_1200s_h27_3t_L3_epg_rq30',
 'covex-v6-fair-final-cand-tl_n16_s4_1200s_h27_3t_L3_epg_rq30_qp_actionfix'}
BR = ['main', 'overnight-results-b', 'overnight-results']
dirs = {}
for b in BR:
    r = B.git('ls-tree', '--name-only', f'origin/{b}', B.RUNS + '/')
    for l in r.stdout.split():
        n = os.path.basename(l)
        if re.search(r'_s[45]_', n) and ('_d356' in n or n in REUSED) and not n.endswith('.stdout'):
            dirs.setdefault(n, []).append(b)
RX = re.compile(r'^(?P<arm>.+?)_n(?P<n>\d+)_s(?P<s>\d+)_1200s_h27_3t_(?P<tag>.*?)L(?P<L>[\d.]+)_epg_rq30(?P<suf>.*)$')
def classify(name):
    m = RX.match(name); g = m.groupdict(); n = int(g['n']); s = int(g['s']); tag = g['tag']; suf = g['suf']
    if g['L'] != '3': return None, 'unlisted condition (link L%s)' % g['L']
    out = 'out-' in suf
    if tag == '' and not out: c = f'n{n}_1x'
    elif tag.startswith('kv0.5r_h0.5'): c = f'n{n}_half'
    elif tag.startswith('c3-11-2') and out: c = f'n{n}_c3-11-2_outage'
    elif tag.startswith('c3-11-2'): c = f'n{n}_c3-11-2'
    elif re.match(r'c\d-\d-\d_$', tag): c = f'n{n}_{tag[:-1]}'
    else: return None, 'unlisted condition tag ' + tag
    if s == 5 and n == 16 and c.startswith('n16_c'): return None, 'seed 5 composition not in ruling list'
    return (s, c), None
def armname(name):
    g = RX.match(name).groupdict(); a = g['arm']; suf = g['suf']
    for k in ('aa', 'loo-nq', 'gpuB'):
        if k in suf: a += '+' + k
    if 'actionfix' in suf: a += '+actionfix'
    return a
def is_covex(name):
    g = RX.match(name).groupdict()
    return g['arm'] == 'covex-v6-fair-final-cand-tl' and not any(k in g['suf'] for k in ('aa', 'loo-nq', 'gpuB'))
def is_family(name):
    return RX.match(name).groupdict()['arm'].startswith('covex-v6')
sets = defaultdict(list); excluded = []
for name, bs in sorted(dirs.items()):
    key, why = classify(name)
    if key is None: excluded.append((name, why)); continue
    br = next((b for b in BR if b in bs), None)
    p = B.fetch_cell(br, name)
    if not p: excluded.append((name, 'no cell.json on origin')); continue
    v = B.validity(p)
    sets[key].append(dict(name=name, branch=br, path=p, v=v, reused=name in REUSED))
corr = E.ss2_correctness()
def pool(d):
    pc = d.get('pooled_correct')
    if pc is not None: return pc
    parts = [d.get('robot_correct')] + [d.get('ss_correct') if (d.get('ss_n') or 0) > 0 else None]
    parts = [x for x in parts if x is not None]
    return sum(parts) if parts else None
summ = []; rows = []; listing = []; warns = []
for key in sorted(sets):
    s, c = key; lst = sets[key]
    val = [x for x in lst if x['v']['valid']]
    for x in lst: listing.append((s, c, x['name'], armname(x['name']), x['branch'], x['v']['valid'], x['v']['env_ok'], x['v']['n_errors'], x['reused']))
    if not val: continue
    rob_cl = defaultdict(int); rob_dev = {}; devflag_var = set(); rob_sets = []; ss_sets = []; per = {}
    for x in val:
        p = x['path']; cell = E.load_cell(p); over = FD.C.over32k_oids(p)
        rr = [r for r in cell['score']['score']['robot_rows'] if r.get('opportunity_id') not in over]
        rob_sets.append(frozenset(r['opportunity_id'] for r in rr))
        for r in rr:
            o = r['opportunity_id']; rob_cl[o] |= 1 if r.get('cloud_correct') else 0
            d = 1 if (r.get('device_correct') and (r.get('device_latency_s') or 1e9) <= 3.0) else 0
            if o in rob_dev and rob_dev[o] != d: devflag_var.add(o)
            rob_dev[o] = rob_dev.get(o, 0) | d
        qs = [o['question_id'] for o in E.read_jsonl_gz(os.path.join(p, 'outcomes.jsonl'))
              if str(o.get('device_id', '')).startswith('asst') and o.get('question_id') in corr]
        ss_sets.append(tuple(sorted(qs)))
        core, dev = B.score_cell(FD, p, x['name']); dev = dict(dev); dev['pooled_correct'] = pool(dev)
        per[x['name']] = (pool(core), dev['pooled_correct'], core)
    same_r = len(set(rob_sets)) == 1; same_s = len(set(ss_sets)) == 1
    rset = sorted(set().union(*rob_sets)); sset = list(max(ss_sets, key=len))
    if not same_r: warns.append(f'{s} {c}: robot opportunity sets differ across cells ({len(set(rob_sets))} variants); union used')
    if not same_s: warns.append(f'{s} {c}: SS outcome-row sets differ across cells; longest used')
    fl = Counter(v[1] for v in per.values()); floor = fl.most_common(1)[0][0]
    if len(fl) > 1: warns.append(f'{s} {c}: device floor not unique across cells {dict(fl)}; mode used')
    ssC = sum(1 for q in sset if corr[q].get('cloud')); ssD = sum(1 for q in sset if corr[q].get('device'))
    ssCD = sum(1 for q in sset if corr[q].get('cloud') and corr[q].get('device'))
    ssDwrong = sum(1 for q in sset if corr[q].get('device') and not corr[q].get('cloud'))
    rC = sum(rob_cl[o] for o in rset); rD = sum(rob_dev[o] for o in rset)
    rCD = sum(1 for o in rset if rob_cl[o] and rob_dev[o]); rDwrong = sum(1 for o in rset if rob_dev[o] and not rob_cl[o])
    ceil = rC + ssC
    chk = rD + ssD
    summ.append(dict(seed=s, cond=c, ncells=len(lst), nvalid=len(val), robot_units=len(rset), ss_units=len(sset), units=len(rset) + len(sset),
        floor=floor, floor_vs_unitdev=f'{chk}', robot_cloud=rC, ss_cloud=ssC, ceiling=ceil, rob_dev=rD, ss_dev=ssD,
        cloud_and_dev=rCD + ssCD, rob_cloud_and_dev=rCD, ss_cloud_and_dev=ssCD, dev_cloud_wrong=rDwrong + ssDwrong,
        rob_dev_cloud_wrong=rDwrong, ss_dev_cloud_wrong=ssDwrong, dev_flag_varies=len(devflag_var)))
    for x in val:
        pl, dv, core = per[x['name']]
        cap = (pl - floor) / (ceil - floor) if (pl is not None and ceil != floor) else None
        rows.append(dict(seed=s, cond=c, cell=x['name'], arm=armname(x['name']), role='covex' if is_covex(x['name']) else ('covex_family' if is_family(x['name']) else 'baseline'),
            pooled=pl, floor=floor, ceiling=ceil, gain=None if pl is None else pl - floor, captured_fraction=cap, above_ceiling=(pl is not None and pl > ceil)))
for r in rows:
    pass
with open(OUTD + '/captured_fraction_final.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader()
    for r in rows: w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
json.dump(dict(summary=summ, listing=listing, excluded=excluded, warns=warns), open(OUTD + '/final.json', 'w'), indent=1, default=str)
for s in summ: print(s)
print(warns); print(len(excluded), 'excluded'); print(Counter(w for *_, w, _, _, _ in [(0,)*0 or l for l in listing]) if False else '')
