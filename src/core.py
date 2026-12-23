"""Reproducible analysis of personal restaurant receipt confirmations. Python 3.10+."""
from __future__ import annotations
import argparse, csv, hashlib, itertools, json, math, random, statistics as st
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "private" / "yemeksepeti_orders.csv"
NUM = ("quoted_total_try", "listed_items_subtotal_try", "discount_try",
       "identified_fee_try", "unexplained_residual_try", "priced_line_count")
REQUIRED = {"order_alias", "date", "time_local", "seller_alias", "category",
            "possible_cancelled", "reconciled", *NUM}
SEED = 2102027

def read_orders(path=INPUT):
    path = Path(path)
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if not REQUIRED.issubset(reader.fieldnames or []):
            raise ValueError("Missing required columns")
        rows = []
        seen = set()
        for raw in reader:
            r = dict(raw)
            r["order_alias"] = int(r["order_alias"])
            if r["order_alias"] in seen:
                raise ValueError("Duplicate order alias")
            seen.add(r["order_alias"])
            r["date"] = date.fromisoformat(r["date"])
            r["timestamp"] = datetime.fromisoformat(f'{r["date"]}T{r["time_local"]}')
            for k in NUM:
                r[k] = float(r[k])
                if not math.isfinite(r[k]):
                    raise ValueError(f"Non-finite value in {k}")
            for k in ("possible_cancelled", "reconciled"):
                if r[k].lower() not in ("true", "false"):
                    raise ValueError(f"Invalid boolean: {k}")
                r[k] = r[k].lower() == "true"
            if not r["seller_alias"] or r["category"] not in ("restaurant", "market"):
                raise ValueError("Invalid seller or category")
            if r["discount_try"] < 0 or any(r[k] <= 0 for k in NUM[:2]):
                raise ValueError("Invalid amounts for log analysis")
            residual = r["quoted_total_try"] - (r["listed_items_subtotal_try"] -
                r["discount_try"] + r["identified_fee_try"])
            if abs(residual-r["unexplained_residual_try"]) > .021:
                raise ValueError("Residual inconsistent with receipt fields")
            if r["reconciled"] != (abs(residual) <= .021):
                raise ValueError("Reconciliation flag inconsistent")
            r["discounted"] = r["discount_try"] > 0
            rows.append(r)
    return rows

def primary(rows):
    return [r for r in rows if r["category"] == "restaurant"
            and r["reconciled"] and not r["possible_cancelled"]]

def gross(r): return math.log(r["listed_items_subtotal_try"])
def net(r): return math.log(r["quoted_total_try"])
def pct(x): return 100*math.expm1(x)

def group_rows(rows, period):
    groups = defaultdict(lambda: ([], []))
    for r in rows:
        d = r["date"]
        p = (d.year,) if period == "year" else (
            (d.year, (d.month-1)//3+1) if period == "quarter" else (d.year, d.month))
        groups[(r["seller_alias"], *p)][int(r["discounted"])].append(r)
    return dict(sorted((k,v) for k,v in groups.items() if all(v)))

def arms(groups, outcome):
    return [(key, [outcome(r) for r in a], [outcome(r) for r in b])
            for key,(a,b) in groups.items()]

def statistic(aa):
    weighted, weights = 0., 0.
    for _, a, b in aa:
        w = len(a)*len(b)/(len(a)+len(b))
        weighted += w*(st.mean(b)-st.mean(a))
        weights += w
    return weighted/weights if weights else float("nan")

def permutation(aa, trials=20000, seed=SEED):
    """Two-sided Monte Carlo test, conditional on within-stratum arm counts."""
    rng = random.Random(seed)
    observed = abs(statistic(aa))
    ge = 0
    for _ in range(trials):
        shuffled = []
        for key,a,b in aa:
            pooled = a+b
            rng.shuffle(pooled)
            shuffled.append((key, pooled[:len(a)], pooled[len(a):]))
        ge += abs(statistic(shuffled)) >= observed-1e-12
    return (ge+1)/(trials+1)

def percentile(xs, p):
    ys = sorted(xs); k = (len(ys)-1)*p
    i = int(k)
    return ys[i] + (ys[min(i+1,len(ys)-1)]-ys[i])*(k-i)

def bootstrap(aa, trials=4000, seed=SEED):
    """Naive within-arm interval; not adjusted for serial/seller dependence."""
    rng = random.Random(seed)
    sims = [statistic([(k,rng.choices(a,k=len(a)),rng.choices(b,k=len(b)))
                       for k,a,b in aa]) for _ in range(trials)]
    return [pct(percentile(sims,.025)), pct(percentile(sims,.975))]

def cluster_sign_flip(aa):
    contributions = defaultdict(float)
    for k,a,b in aa:
        w=len(a)*len(b)/(len(a)+len(b))
        contributions[k[0]] += w*(st.mean(b)-st.mean(a))
    c=list(contributions.values())
    observed=abs(sum(c))
    return sum(abs(sum(x*s for x,s in zip(c, signs))) >= observed-1e-12
               for signs in itertools.product((-1,1),repeat=len(c)))/2**len(c)

def describe(rows):
    result={}
    for label,flag in (("no_discount",False),("discount",True)):
        selected=[r for r in rows if r["discounted"] == flag]
        result[label]={"n":len(selected)}
        for name,key in (("gross","listed_items_subtotal_try"),("net","quoted_total_try"),
                         ("discount","discount_try"),("priced_lines","priced_line_count")):
            x=[r[key] for r in selected]
            result[label][name]={"median":st.median(x),"q1":percentile(x,.25),"q3":percentile(x,.75)}
    return result

def nearest_pairs(rows, days, candidate_edges=None):
    pairs=[]
    if candidate_edges is not None:
        indexed={r["order_alias"]:r for r in rows}
        for edge in candidate_edges:
            i,j,rank,minimum=edge
            if minimum>days or i not in indexed or j not in indexed:continue
            a,b=indexed[i],indexed[j]
            if a["discounted"]==b["discounted"]:continue
            if a["discounted"]:a,b=b,a
            pairs.append((rank,a["order_alias"],b["order_alias"],a,b))
    else:
        for a in rows:
            if a["discounted"]: continue
            for b in rows:
                if not b["discounted"] or a["seller_alias"] != b["seller_alias"]: continue
                gap=abs((a["timestamp"]-b["timestamp"]).total_seconds())/86400
                if gap<=days: pairs.append((gap,a["order_alias"],b["order_alias"],a,b))
    used=set(); selected=[]
    for _, i,j,a,b in sorted(pairs,key=lambda x:x[:3]):
        if i not in used and j not in used:
            selected.append((a,b)); used.update((i,j))
    return {"days":days,"pairs":len(selected),
            "gross_pct":pct(st.mean(gross(b)-gross(a) for a,b in selected)) if selected else None,
            "net_pct":pct(st.mean(net(b)-net(a) for a,b in selected)) if selected else None}

def analyze(rows, trials=20000, candidate_edges=None):
    p=primary(rows)
    result={"audit":{"total":len(rows),"restaurant":sum(r["category"]=="restaurant" for r in rows),
                     "market":sum(r["category"]=="market" for r in rows),
                     "reconciled":sum(r["reconciled"] for r in rows),
                     "restaurant_reconciled":sum(r["reconciled"] and r["category"]=="restaurant" for r in rows),
                     "possible_cancelled_restaurant":sum(r["possible_cancelled"] and r["category"]=="restaurant" for r in rows),
                     "primary_n":len(p),"period_years":[min(r["date"].year for r in rows),max(r["date"].year for r in rows)]},
             "descriptive":describe(p),"stratified":{}}
    for period in ("year","quarter","month"):
        g=group_rows(p,period); aa=arms(g,gross)
        n0=sum(len(a) for a,b in g.values()); n1=sum(len(b) for a,b in g.values ())
        result["stratified"][period]={"n":n0+n1,"n_discount":n1,"n_no_discount":n0,
            "strata":len(g),"sellers":len({k[0] for k in g}),
            "gross_pct":pct(statistic(aa)),"net_pct":pct(statistic(arms(g,net))),
            "priced_line_diff":statistic(arms(g,lambda r:r["priced_line_count"])),
            "permutation_p":permutation(aa,trials=trials),
            "naive_bootstrap_95":bootstrap(aa)}
    q=group_rows(p,"quarter"); qa=arms(q,gross)
    result["seller_cluster_sign_flip_p"]=cluster_sign_flip(qa)
    effects=[pct(statistic([x for x in qa if x[0][0]!=seller])) for seller in {k[0] for k in q}]
    result["leave_one_seller_out_range"]=[min(effects),max(effects)]
    thick={k:v for k,v in q.items() if min(map(len,v))>=2}
    result["min_two_per_arm"]={"n":sum(len(a)+len(b) for a,b in thick.values()),
                                "strata":len(thick),"gross_pct":pct(statistic(arms(thick,gross)))}
    result["nearest_date"]=[nearest_pairs(p,d,candidate_edges) for d in (7,14,30,60)]
    result["including_flagged_cancellations"]={"n":len([r for r in rows if r["category"]=="restaurant" and r["reconciled"]]),
        "quarter_gross_pct":pct(statistic(arms(group_rows([r for r in rows if r["category"]=="restaurant" and r["reconciled"]],"quarter"),gross)))}
    result["settings"]={"seed":SEED,"permutation_trials":trials,"bootstrap_trials":4000}
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,default=INPUT);p.add_argument("--output",type=Path,default=ROOT/"results"/"summary.json")
    args=p.parse_args()
    if not args.input.is_file():
        p.error("Private input not found. Extract private/yemeksepeti_orders.csv from the original personal data archive.")
    result=analyze(read_orders(args.input))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
