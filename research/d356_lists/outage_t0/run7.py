import sys, csv
import search as S
for seed in [int(a) for a in sys.argv[1:]]:
    P=S.prep(seed); hi=S.RUN-S.D-S.POST
    rows=[S.evaluate(seed,P,i*S.STEP) for i in range(int(hi/S.STEP)+1)]
    with open("table_s%d.csv"%seed,"w") as f:
        w=csv.writer(f); w.writerow(["t0","Q","over_limit_asks"])
        for r in rows: w.writerow([r["t0"],r["Q"],r["over"]])
    ok=[r for r in rows if r["over"]==0]; best=max(r["Q"] for r in ok)
    pl=[r for r in ok if r["Q"]==best]; ch=min(pl,key=lambda r:r["t0"])
    um=max(r["Q"] for r in rows); utop=[r["t0"] for r in rows if r["Q"]==um]
    ol=[r["t0"] for r in rows if r["Q"]==best and r["over"]>0]
    print("seed",seed,"n",len(rows),"maxQ_ok",best,"chosen",ch["t0"],"R",ch["R"],"ties",len(pl),[r["t0"] for r in pl],"over@chosen",ch["over"],"t0_with_overany",sum(1 for r in rows if r["over"]),"unconstrained maxQ",um,utop[:12],"same-Q-but-overlimit t0s",ol[:10],"max_t0",rows[-1]["t0"],flush=True)
