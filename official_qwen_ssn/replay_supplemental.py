"""Verify the five reference layers, missing-case bounds and capacity tables from released counts."""
import csv
from fractions import Fraction as F
from itertools import groupby
from collections import defaultdict
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def read(name):
    with (ROOT/name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def same(actual,expected):
    assert math.isclose(float(actual),float(expected),abs_tol=1e-12,rel_tol=0),(actual,expected)

def warned(v):
    return v not in ("000","111")

def capture(n,e,w,h,k):
    return F(k*h,w) if w and k<=w else F(h)+F((k-w)*(e-h),n-w)

def event_counts(c,kind):
    flags={"fixed":lambda z:int(z[4]),"same_temp_fixed":lambda z:int(z[5]),
           "invalid":lambda z:int(z[3]),"own":lambda z:int(z[:3].count("1")>=2)!=int(z[3])}
    f=flags[kind]
    return (sum(v*f(z) for z,v in c.items()),
            sum(v*f(z) for z,v in c.items() if warned(z[:3])))

def five_layers(counts):
    result={}
    table=read("DUAL_BACKBONE_REFERENCE_SENSITIVITY.csv")
    for r in table:
        key="|".join(r[k] for k in ("reference","backbone","arm","temperature"))
        c=counts[key]
        n=sum(c.values())
        assert n==1799==int(r["n"])
        w=sum(v for z,v in c.items() if warned(z[:3]))
        tp,tn,fp,fn=tuple(sum(v for z,v in c.items() if (z[:3].count("1")>=2)==p and int(z[3])==y)
                       for p,y in ((1,1),(0,0),(1,0),(0,1)))
        for k,v in dict(tp=tp,tn=tn,fp=fp,fn=fn,accuracy=(tp+tn)/n,
                        balanced_accuracy=(tp/(tp+fn)+tn/(tn+fp))/2,
                        precision_invalid=tp/(tp+fp),recall_invalid=tp/(tp+fn),
                        F1_invalid=2*tp/(2*tp+fp+fn),valid_false_rejection=fp/(tn+fp),
                        invalid_false_acceptance=fn/(tp+fn),ZER=1-w/n).items():
            same(v,r[k])
        for pattern in (f"{i:03b}" for i in range(8)):
            assert int(r["pattern_"+pattern])==sum(v for z,v in c.items() if z[:3]==pattern)
        k=(18*n+99)//100
        assert k==int(r["review_capacity"])==int(r["k324_actual"])
        for event in ("own","fixed","same_temp_fixed","invalid","fixed_k324"):
            e,h=event_counts(c,"fixed" if event=="fixed_k324" else event)
            cap=capture(n,e,w,h,k)
            lo=e-h
            aurc=(lo+sum((lo+j*h/w)/(n-w+j) for j in range(1,w+1)))/n
            for label,value in dict(errors=e,wur=lo/e,AUROC=(1+h/e-(w-h)/(n-e))/2,
               AURC=aurc,capture=cap/e,expected_captured=cap,random_capture=k/n,random_captured=e*k/n).items():
                same(value,r[event+"_"+label])
            if event=="fixed":
                result[r["reference"],r["backbone"],r["arm"],r["temperature"]]=(n,e,w,h)
    assert len(result)==len(counts)==80
    return result

def missing_case(s,counts):
    n=s["n"]
    slots={tuple(key.split("|")):v for key,v in s["slots"].items()}
    y=s["construction_label"]
    assert n==1800 and s["planned_slots"]==43200 and s["strict_valid"]==43199
    assert sum(v.count("?") for v in slots.values())==1
    for r in read("MISSING_OUTPUT_SENSITIVITY.csv"):
        a,t=r["arm"],r["temperature"]
        c=counts["|".join(("original","Qwen",a,t))]
        v=slots[a,t]
        use_missing=r["stratum"]=="all" or int(r["level"])==y
        if r["stratum"]=="class":
            c={z:f for z,f in c.items() if z[3]==r["level"]}
        valid=3*sum(c.values())+(3-v.count("?") if use_missing else 0)
        good=sum(f for z,f in c.items() if (z[:3].count("1")>=2)==int(z[3]))
        bad=sum(c.values())-good
        if use_missing:
            good+=v.count(str(y))>=2
            bad+=v.count(str(1-y))>=2
        total=sum(c.values())+use_missing
        assert (total,valid,3*total-valid,sum(c.values()),total-int(use_missing and "?" in v))==tuple(
            int(r[k]) for k in ("n","valid_slots","missing_slots","common_complete","own_complete"))
        same(good/total,r["accuracy_identification_lower"])
        same(1-bad/total,r["accuracy_identification_upper"])
    for r in read("FULL_COHORT_CAPTURE_BOUNDS.csv"):
        a,t=r["arm"],r["temperature"]
        c=counts["|".join(("original","Qwen",a,t))]
        v=slots[a,t]
        anchor=slots["SC3","0.7" if r["target"]=="primary" else t]
        e,h=event_counts(c,"fixed" if r["target"]=="primary" else "same_temp_fixed")
        w=sum(f for z,f in c.items() if warned(z[:3]))
        lo_w=int("0" in v and "1" in v)
        hi_w=int("?" in v or lo_w)
        lo_e=int(anchor.count(str(1-y))>=2)
        hi_e=int(anchor.count(str(y))<2)
        w0,w1,e0,e1,h0,h1=(w+lo_w,w+hi_w,e+lo_e,e+hi_e,h+lo_w*lo_e,h+hi_w*hi_e)
        assert (w0,w1,e0,e1,h0,h1)==tuple(int(r[k]) for k in ("min_warnings","max_warnings","min_anchor_errors",
            "max_anchor_errors","min_warned_anchor_errors","max_warned_anchor_errors"))
        k=int(r["review_capacity"])
        def share(w,frac):
            a=min(1,k/w) if w else 1
            b=max(0,(k-w)/(n-w)) if w<n else 0
            return a*frac+b*(1-frac)
        same(share(w1,h0/e1),r["capture_conservative_lower"])
        same(share(w0,min(1,h1/max(1,e0))),r["capture_conservative_upper"])

def crossovers(nums,targets,descriptions):
    for r in targets:
        n,e,w,h,n2,e2,W,H=nums(r)
        assert n==n2 and e==e2
        def delta(k):
            return capture(n,e,w,h,k)-capture(n,e,W,H,k)
        assert delta(324)==F(r[descriptions[0]])
        zones=[]
        for sign,keys in groupby(range(1,n+1),lambda k:(delta(k)>0)-(delta(k)<0)):
            a=list(keys)
            zones.append(f"{a[0]}:{a[-1]}:{sign:+d}")
        assert " ".join(zones)==r[descriptions[1]]
        roots=set()
        ties=[]
        knots=sorted({0,n,w,W})
        for a,b in zip(knots,knots[1:]):
            l,u=delta(a),delta(b)
            if l==u==0:
                ties.append(f"{a}:{b}")
            elif l*u<=0:
                roots.add(F(a)-l*(b-a)/(u-l))
        assert " ".join(str(x) for x in sorted(roots))==r[descriptions[2]]
        assert " ".join(ties)==r[descriptions[3]]

def capacity(five):
    def q(r):
        layer="scaleup_certified" if r["reference"]=="eleven_certified" else r["reference"]
        return five[layer,r["backbone"],"M3",r["temperature"]]+five[layer,r["backbone"],r["control"],r["temperature"]]
    cr=read("QWEN_DUAL_CAPACITY_CROSSOVERS.csv")
    assert len(cr)==60
    crossovers(q,cr,("expected_difference_324","integer_intervals","exact_crossovers","continuous_ties"))
    hist=defaultdict(set)
    path=ROOT.parent/"ssn_evidence_addenda"
    curves=read(path/"REVIEW_CAPACITY_CURVES.csv")
    assert len(curves)==162000
    for r in curves:
        key=tuple(r[k] for k in ("experiment","temperature","reference","arm"))
        k,e,w,h=tuple(int(r[t]) for t in ("capacity","fixed_errors","alert_count","alert_errors"))
        ans=capture(1800,e,w,h,k)
        assert ans==F(r["expected_exact"])
        same(ans,r["expected"])
        same(ans/e,r["capture_rate"])
        hist[key].add((1800,e,w,h))
    hist={k:v.pop() for k,v in hist.items() if len(v)==1}
    def h(r):
        key=tuple(r[k] for k in ("experiment","temperature","reference"))
        return hist[(*key,r["arm"])]+hist[(*key,r["comparator"])]
    rows=read(path/"CAPACITY_CROSSOVER_POINTS.csv")
    assert len(rows)==165
    crossovers(h,rows,("expected_difference_at_324","integer_intervals_first_last_sign","exact_point_ties","continuous_tie_intervals"))
    for exp,first in (("R3",341),("factorial",340)):
        a,e,w,h=hist[exp,"0.7","original","M3"]
        _,_,W,H=hist[exp,"0.7","original","SC3"]
        assert next(k for k in range(1,1801) if capture(a,e,w,h,k)>capture(a,e,W,H,k))==first
    for layer in ("original","scaleup"):
        a,e,w,h=hist["factorial","0.7",layer,"M3"]
        for arm in ("FE3","G3"):
            _,_,W,H=hist["factorial","0.7",layer,arm]
            assert all(capture(a,e,w,h,k)<capture(a,e,W,H,k) for k in range(1,1800))
    return len(curves),len(rows),len(cr)

def public_subset():
    rows=read("QWEN_SSN_PUBLIC_VOTES.csv")
    groups=defaultdict(dict)
    for r in rows:
        key=r["public_split_and_line"]
        v=r["votes"]
        assert len(v)==3 and set(v)<={"0","1","?"}
        a,t=r["arm"],r["temperature"]
        assert (a,t) not in groups[key]
        groups[key][a,t]=int(r["construction_label"]),v
    assert len(groups)==1017 and len(rows)==8136
    assert all(len(v)==8 and len({x[0] for x in v.values()})==1 for v in groups.values())
    complete=[v for v in groups.values() if not any("?" in x[1] for x in v.values())]
    result=[]
    for a,t in next(iter(groups.values())):
        n=len(complete)
        e=w=h=g=0
        for panel in complete:
            y,v=panel[a,t]
            anchor=panel["SC3","0.7"][1]
            error=int(anchor.count("1")>=2)!=y
            e+=error
            w+=warned(v)
            h+=warned(v) and error
            g+=int(v.count("1")>=2)==y
        k=(18*n+99)//100
        result.append(dict(arm=a,temperature=t,n=n,capacity=k,fixed_sc3_errors=e,
            accuracy=g/n,fixed_error_AUROC=(1+h/e-(w-h)/(n-e))/2,capture_share=float(capture(n,e,w,h,k)/e)))
    print("Public Qwen subset:",len(groups),"positions,",len(complete),"complete,",len(rows),"case-configurations")
    return result

def main():
    a=json.loads((ROOT/"SUPPLEMENTAL_SUFFICIENT_COUNTS.json").read_bytes())
    five=five_layers(a["counts"])
    missing_case(a["missing"],a["counts"])
    hist,pairs,dual=capacity(five)
    subset=public_subset()
    with (ROOT/"QWEN_PUBLIC_SUBSET_RECALCULATED.csv").open("w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(subset[0]))
        w.writeheader()
        w.writerows(subset)
    print(f"Verified {len(five)} arm-layer rows, one missing case, {hist} historical capacity points, {pairs} historical crossovers and {dual} common-panel crossovers.")

if __name__=="__main__":
    main()
