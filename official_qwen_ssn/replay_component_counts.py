"""Standalone replay of the 54 comparisons per service and 72 cross-service contrasts."""
import csv, json
from pathlib import Path
from itertools import product
import numpy as np

TEMPS=("0","0.7")
CONTROLS=("SC3","FE3","G3")
ENDPOINTS=("accuracy","balanced_accuracy","fixed_error_AUROC","fixed_error_capture")
CELLS=tuple(product((*CONTROLS,"M3"),TEMPS))

def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def divide(a,b):
    a,b=np.broadcast_arrays(a,b)
    return np.divide(a,b,out=np.full(a.shape,np.nan),where=b!=0)

def main():
    root=Path(__file__).resolve().parent
    data=np.load(root/"ssn_relation_component_counts.npz",allow_pickle=False)
    plan=json.loads((root/"ORIGINAL_STATISTICAL_PROTOCOL.json").read_bytes())
    B=plan["inference"]
    w=np.random.Generator(np.random.PCG64(B["seed"])).multinomial(191,np.full(191,1/191),size=B["draws"]).astype(float)
    def series(b,tag):
        out={}
        for a,t in CELLS:
            z=data[f"{b}|{tag}|{a}|{t}"]
            assert z.shape==(191,8)
            n,p,q,tp,tn,e,hits,h=np.vstack((z.sum(0),w@z)).T
            k=(18*n+99)//100
            above=np.divide(np.minimum(hits,k),hits,out=np.zeros_like(hits),where=hits>0)
            below=np.divide(np.maximum(k-hits,0),n-hits,out=np.zeros_like(hits),where=n>hits)
            out[a,t]=dict(zip(ENDPOINTS,(divide(tp+tn,n),(divide(tp,p)+divide(tn,q))/2,
                       (1+divide(h,e)-divide(hits-h,n-e))/2,divide(above*h+below*(e-h),e)),strict=True))
        return out
    def check(delta,r,size):
        valid=delta[1:][np.isfinite(delta[1:])]
        lo,hi=np.quantile(valid,[.025/size,1-.025/size],method="linear")
        rlo,rhi=np.quantile(valid,[.025,.975],method="linear")
        observed=[float(r[k]) for k in ("estimate","simultaneous_ci95_low","simultaneous_ci95_high","raw_ci95_low","raw_ci95_high")]
        assert np.allclose((delta[0],lo,hi,rlo,rhi),observed,atol=1e-12,rtol=0),r
        assert len(valid)==int(r["finite_draws"])
    primary={(r["backbone"],r["id"]):r for r in read(root/"DUAL_BACKBONE_PRIMARY_COMPARISONS.csv")}
    for b in ("DeepSeek","Qwen"):
        for family in B["families"]:
            v=series(b,"same" if family["id"]=="same_temperature_fixed_error_sensitivity" else "within_backbone")
            for c in family["contrasts"]:
                delta=sum(s*v[a,str(t)][c["endpoint"]] for a,t,s in c["terms"])
                check(delta,primary[b,c["id"]],family["size"])
    cross=read(root/"CROSS_BACKBONE_INTERACTIONS.csv")
    for target in dict.fromkeys(r["target"] for r in cross):
        q,d=series("Qwen",target),series("DeepSeek",target)
        for r in (r for r in cross if r["target"]==target):
            t,c,m=(r[k] for k in ("temperature","control","endpoint"))
            delta=(q["M3",t][m]-q[c,t][m])-(d["M3",t][m]-d[c,t][m])
            check(delta,r,int(r["family_size"]))
    print(f"Reproduced {len(primary)} within-service estimates and {len(cross)} cross-service estimates and intervals (1e-12 tolerance).")

if __name__=="__main__":
    main()
