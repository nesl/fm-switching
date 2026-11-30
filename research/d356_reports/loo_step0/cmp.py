import json,sys
D="dout/"
def L(n): return json.load(open(D+n+".json"))
ref=L("candtl_qp")
KEYS=["touch_guard_p_consulted","touch_guard_p_allowed","touch_guard_p_kept_cold","submitted_touch"]
def rowkey(r): return json.dumps(r,sort_keys=True,default=float)
def cmp(n):
    a=L(n); r=ref
    ra,rr=a["rows"],r["rows"]
    diff=[i for i in range(max(len(ra),len(rr))) if i>=len(ra) or i>=len(rr) or rowkey(ra[i])!=rowkey(rr[i])]
    first=None
    if diff:
        i=diff[0]; x=ra[i] if i<len(ra) else None; y=rr[i] if i<len(rr) else None
        ks=[k for k in set((x or {}) )|set(y or {}) if (x or {}).get(k)!=(y or {}).get(k)]
        first=(i,{k:((y or {}).get(k),(x or {}).get(k)) for k in ks[:4]})
    ups=sum(1 for d in a["ups"] if a["ups"][d]!=r["ups"].get(d))
    return a["res"]["digest"],len(ra),len(diff),first,ups
for n in sys.argv[1:]:
    print(n,cmp(n))
