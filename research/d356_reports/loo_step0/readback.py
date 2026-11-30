import sys
W=sys.argv[1]; L=W+"/experiments/orchestration/live2"
sys.path.insert(0,L)
import run_live2_real as RL
import arms as A, arms_v6ablate as AB, arms_v6c5 as VC, arms_v6cf as VCF, arms_v6shares as VSH, arms_v6state as VS
import arms_final_ladder as FL, share_admission as SA
try: FL.register()
except Exception as e: pass
P="covex-v6-fair-final"
names=[P,P+"-cand-tl",P+"-noplan",P+"-p0b"]+[P+x for x in ("-loo-noplan","-loo-noadm","-loo-nobook","-loo-nobelief")]
rows={}
for n in names:
    try:
        a=A.make_arm(n); s=AB.read_switches(a); s["share_admission"]=SA.arm_enables(a); s["la_standalone"]=vars(a).get("live2_la_standalone",False); rows[n]=s
    except Exception as e: rows[n]=repr(e)[:200]
ref=rows[P+"-cand-tl"]
for n,s in rows.items():
    if isinstance(s,str): print(n,"ERR",s); continue
    print(n.replace(P,"R3"),"differs from cand-tl on:",{k:s[k] for k in s if s[k]!=ref[k]})
print("cand-tl share_admission",ref["share_admission"])
