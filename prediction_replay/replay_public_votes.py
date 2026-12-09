import argparse
import csv
import hashlib
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def load_source(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Source release mismatch: {path}")
    return json.loads(raw)

def prediction(votes):
    return int(votes.count("1") >= 2)

def main():
    parser = argparse.ArgumentParser(description="Replay external complete-panel binary outcomes.")
    parser.add_argument("--averitec-dev", type=Path, required=True)
    parser.add_argument("--factcheck-gt", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    sources = json.loads((ROOT/"PUBLIC_ID_PROVENANCE.json").read_text(encoding="utf-8"))["sources"]
    av = load_source(args.averitec_dev, sources["averitec"]["sha256"])
    kg = load_source(args.factcheck_gt, sources["kg"]["gt_sha256"])
    panels = defaultdict(dict)
    with (ROOT/"AVeriTeC_KG600_PUBLIC_ID_VOTES.csv").open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            ds, model, temp, arm, key, votes = (row[key] for key in ("dataset","backbone","temperature","method","public_id","votes"))
            panel = panels[ds,model,temp,arm]
            if key in panel or len(votes)!=3 or set(votes)-{"0","1"}:
                raise ValueError(f"Invalid votes: {ds}/{model}/{temp}/{arm}/{key}")
            panel[key]=votes
    output=[]
    for (ds,model,temp,arm), votes in sorted(panels.items()):
        baseline=panels[ds,model,"0.7","SC3"]
        if set(baseline)!=set(votes) or len(votes)!={"AVeriTeC":425,"KG600":600}[ds]:
            raise ValueError(f"Incomplete panel: {ds}/{model}/{temp}/{arm}")
        if ds=="AVeriTeC":
            ref={key:{"Supported":0,"Refuted":1}[av[int(key)]["label"]] for key in votes}
        else:
            ref={key:1-int(kg[key]) for key in votes}
        errors=[key for key in votes if prediction(baseline[key])!=ref[key]]
        correct=[key for key in votes if key not in set(errors)]
        split={key for key,v in votes.items() if v not in ("000","111")}
        true_positive=len(split.intersection(errors))
        false_positive=len(split.intersection(correct))
        auc=(1+Fraction(true_positive,len(errors))-Fraction(false_positive,len(correct)))/2
        capacity=(18*len(votes)+99)//100
        if capacity<=len(split):
            captured=Fraction(capacity*true_positive,len(split))
        else:
            captured=true_positive+Fraction((capacity-len(split))*(len(errors)-true_positive),len(votes)-len(split))
        accuracy=Fraction(sum(prediction(v)==ref[key] for key,v in votes.items()),len(votes))
        output.append((ds,model,temp,arm,len(votes),len(errors),capacity,float(accuracy),float(auc),float(captured/len(errors))))
    with args.out.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(("dataset","backbone","temperature","method","n","fixed_errors","K","accuracy","fixed_auroc","fixed_capture"))
        writer.writerows(output)
    print(f"Recalculated {len(output)} complete-panel arm summaries.")

if __name__ == "__main__":
    main()
