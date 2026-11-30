import sys,os,json,glob,re,csv
sys.path.insert(0,'/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/blockscore')
sys.argv=['x']
import block_score as B
B.ensure_code(); FD=B.load_modules(); E=FD.C.E
from collections import defaultdict,Counter
cells={}
for f in sorted(glob.glob(B.HERE+'/*.cells.txt')):
    for l in open(f):
        l=l.split('#')[0].strip()
        if not l: continue
        lab,br,name,role=[x.strip() for x in l.split('|')]
        cells.setdefault(name,(lab,br,role))
OUT='covex-v6-fair-final-cand-tl_n20_s4_1200s_h27_3t_c3-11-2_L3_epg_rq30_out-k14-d300_evid-t6220_link_qp_d356'
cells[OUT]=('cand-tl (COVEX) outage','main','covex')
def cond(name):
    m=re.search(r'_n(\d+)_s(\d+)_1200s_h27_3t_(.*?)L3_epg_rq30(.*)$',name)
    n,s,tag,suf=m.groups()[0],m.groups()[1],m.group(3),m.group(4)
    if 'out-' in suf: return f'n{n}_s{s}_outage'
    if any(x in suf for x in ('rerun','rep2','_off','gpuB')): return None
    t='half' if 'kv0.5r' in tag else ('c3' if 'c3-11-2' in tag else '1x')
    return f'n{n}_s{s}_{t}'
C=defaultdict(list);OUTC=defaultdict(list)
for name,(lab,br,role) in cells.items():
    c=cond(name)
    if c is None: continue
    p=B.fetch_cell(br,name)
    if not p: print('MISSING',name); continue
    (OUTC if c.endswith('_outage') else C)[c].append((name,lab,role,p))
S='/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad'
corr=E.ss2_correctness()
rows=[];summ=[]
fair=json.load(open('/tmp/claude-1001/-home-pragya-Desktop-FM-switching/8ab3f7e8-2a5d-4e65-8ff9-c6ae1f12519b/scratchpad/a2_ceiling/fv2.json'))['table']
Arc=fair['recall|cloud|WITH_HISTORY']['acc'];CR=fair['recall|device|NA']['acc'];Asc=fair['single_shot|cloud|COLD']['acc'];Asd=fair['single_shot|device|NA']['acc']
for c,lst in sorted(C.items()):
    outl=OUTC.get(c.replace('_c3','_outage'),[]) if c.endswith('_c3') else []
    lst=lst+outl
    rob_cl=defaultdict(int);rob_dev={};ssq={};setsig=set();ss_sets=[];rob_sets=[]
    percell={}
    for name,lab,role,p in lst:
        cell=E.load_cell(p); over=FD.C.over32k_oids(p)
        rr=[r for r in cell['score']['score']['robot_rows'] if r.get('opportunity_id') not in over]
        rob_sets.append(frozenset(r['opportunity_id'] for r in rr))
        for r in rr:
            o=r['opportunity_id']
            rob_cl[o]|=1 if r.get('cloud_correct') else 0
            rob_dev[o]=1 if (r.get('device_correct') and (r.get('device_latency_s') or 1e9)<=3.0) else 0
        qs=[o['question_id'] for o in E.read_jsonl_gz(os.path.join(p,'outcomes.jsonl')) if str(o.get('device_id','')).startswith('asst') and o.get('question_id') in corr]
        ss_sets.append(tuple(sorted(qs))); 
        core,dev=B.score_cell(FD,p,name)
        percell[name]=(core,dev,sum(1 for r in rr if r.get('cloud_correct')))
    same_r=len(set(rob_sets))==1; same_s=len(set(ss_sets))==1
    rset=sorted(set().union(*rob_sets)) if not same_r else sorted(rob_sets[0])
    sset=list(max(ss_sets,key=len))
    nss=len(sset); nrob=len(rset)
    # mult: SS qids may repeat? count outcomes rows not qids
    floors=Counter(v[1]['pooled_correct'] for v in percell.values())
    floor=floors.most_common(1)[0][0]
    ssA=sum(1 for q in sset if corr[q].get('cloud')); ssB=sum(1 for q in sset if corr[q].get('cloud') or corr[q].get('device')); ssD=sum(1 for q in sset if corr[q].get('device'))
    rA=sum(rob_cl[o] for o in rset); rB=sum(1 for o in rset if rob_cl[o] or rob_dev[o])
    rAmax=max(v[2] for v in percell.values())
    cA=ssA+rA; cB=ssB+rB
    ncell_units=Counter(v[0]['pooled_n'] for v in percell.values())
    fairabs=nrob*Arc+nss*Asc; fairgain=nrob*(Arc-CR)+nss*(Asc-Asd)
    summ.append(dict(cond=c,ncells=len(lst),units=f'{nrob}+{nss}={nrob+nss}',cell_pooled_n=dict(ncell_units),sets_same=(same_r,same_s),floor=floor,floors=dict(floors),ssA=ssA,ssB=ssB,ssDev=ssD,robA_union=rA,robA_maxcell=rAmax,robB_union=rB,ceilA=cA,ceilB=cB,fair_gain=round(fairgain,2),fair_abs=round(fairabs,1)))
    for name,lab,role,p in lst:
        core,dev,_=percell[name]; pool=core['pooled_correct']
        def cap(ce): return (pool-floor)/(ce-floor) if ce!=floor else None
        rows.append(dict(cond=(c.replace('_c3','_outage') if 'out-k' in name else c),cell=name,arm=lab,role=role,pooled=pool,floor=floor,cell_dev=dev['pooled_correct'],ceilA=cA,ceilB=cB,capA=cap(cA),capB=cap(cB),capFAIR=(pool-floor)/fairgain,gain=pool-floor,above_ceilA=pool>cA))
w=csv.DictWriter(open(S+'/a2_ceiling/captured_fraction.csv','w'),fieldnames=list(rows[0]));w.writeheader()
for r in rows: w.writerow({k:(round(v,4) if isinstance(v,float) else v) for k,v in r.items()})
json.dump(summ,open(S+'/a2_ceiling/summary.json','w'),indent=1,default=str)
for s in summ: print(s)
