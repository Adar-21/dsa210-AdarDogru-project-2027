"""Analyze the enriched personal receipt dataset without publishing receipt rows."""
from __future__ import annotations
import argparse, csv, json, math, statistics as st
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime
from decimal import Decimal
import core

ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/"private"/"orders.csv"
PUBLIC=ROOT/"data"
D=Decimal
REQUIRED={"order_key","source_key","order_datetime_tr","merchant","category",
"priced_item_subtotal_try","confirmed_order_total_try","coupon_line_present",
"coupon_discount_try","other_discount_try","delivery_fee_line_try","platform_fee_line_try",
"bag_fee_line_try","door_payment_fee_line_try","extracted_components_total_try",
"reconciliation_gap_try","reconciles","priced_item_rows","cancel_candidate_count","status"}

def read_csv(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f); return set(r.fieldnames or []),list(r)

def require(condition,msg):
    if not condition: raise ValueError(msg)

def load_receipts(path):
    fields,raw=read_csv(path)
    require(REQUIRED<=fields,"Missing fields in enriched orders.csv")
    require(bool(raw),"Empty input")
    for col in ("order_key","source_key","order_datetime_tr"):
        require(len({r[col] for r in raw})==len(raw),f"Duplicate {col}")
    merchants={m:i+1 for i,m in enumerate(sorted({r["merchant"] for r in raw}))}
    rows=[]
    for r in raw:
        timestamp=datetime.fromisoformat(r["order_datetime_tr"])
        require(r["category"] in {"restaurant","market"},"Unknown category")
        gross=D(r["priced_item_subtotal_try"]); net=D(r["confirmed_order_total_try"])
        coupon=D(r["coupon_discount_try"]); other=D(r["other_discount_try"])
        fees=sum(D(r[k]) for k in ("delivery_fee_line_try","platform_fee_line_try","bag_fee_line_try","door_payment_fee_line_try"))
        nums=(gross,net,coupon,other,fees)
        require(all(x.is_finite() for x in nums),"Nonfinite amount")
        require(gross>0 and net>0 and coupon>=0 and other>=0,"Invalid monetary value")
        require(r["coupon_line_present"] in {"0","1"},"Invalid coupon flag")
        require((r["coupon_line_present"]=="1")==(coupon>0),"Coupon flag amount inconsistent")
        require(r["reconciles"] in {"0","1"},"Invalid reconciliation flag")
        gap=D(r["reconciliation_gap_try"])
        require(abs(net-D(r["extracted_components_total_try"])-gap)<=D(".02"),"Extracted ledger total mismatch")
        require((r["reconciles"]=="1")==(abs(gap)<=D(".02")),"Reconciliation flag mismatch")
        # Some non-restaurant receipts contain unidentified components; use declared ledger gap.
        cancel_count=int(r["cancel_candidate_count"])
        require(cancel_count>=0 and int(r["priced_item_rows"])>0,"Invalid row/cancellation count")
        rows.append({"order_alias":len(rows)+1,"date":timestamp.date(),"timestamp":timestamp,
            "seller_alias":f"S{merchants[r['merchant']]}","category":r["category"],
            "quoted_total_try":float(net),"listed_items_subtotal_try":float(gross),
            "discount_try":float(coupon+other),"coupon_try":float(coupon),"other_try":float(other),
            "identified_fee_try":float(fees),"unexplained_residual_try":float(gap),
            "priced_line_count":int(r["priced_item_rows"]),"possible_cancelled":cancel_count>0,
            "reconciled":r["reconciles"]=="1","discounted":coupon>0})
    return raw,rows

def subtype(r):
    if r["coupon_try"]>0:
        return "coupon_and_other" if r["other_try"]>0 else "coupon_only"
    return "other_only" if r["other_try"]>0 else "no_discount"

def validate_companions(path,raw):
    """Audit optional private item & ledger files; only aggregate integrity counts escape."""
    p=Path(path).parent
    keys={r["order_key"] for r in raw}; out={}
    for filename,amount,field in (("priced_items_PRIVATE.csv","line_amount_try","priced_item_subtotal_try"),
                                    ("receipt_ledger_PRIVATE.csv","line_amount_try","extracted_components_total_try")):
        f=p/filename
        if not f.is_file():
            out[filename]={"status":"not_supplied"};continue
        _, rr=read_csv(f); sums=defaultdict(lambda:D(0))
        for r in rr:sums[r["order_key"]]+=D(r[amount])
        orphan=len(set(sums)-keys)
        diff=sum(abs(sums[r["order_key"]]-D(r[field]))>D(".02") for r in raw)
        require(orphan==0 and diff==0,"Companion arithmetic or linkage failure")
        out[filename]={"status":"verified","rows":len(rr),"orphan_order_keys":orphan,"amount_mismatches":diff}
    return out

def label_exposure(result, exposed, comparison):
    """The inherited statistical core uses discount labels internally; rename to the actual exposure."""
    d=result["descriptive"]
    result["descriptive"]={"comparison":d["no_discount"],"exposed":d["discount"]}
    for a in result["descriptive"].values():
        a["total_explicit_discount"]=a.pop("discount")
    for a in result["stratified"].values():
        a["n_exposed"]=a.pop("n_discount");a["n_comparison"]=a.pop("n_no_discount")
    result["exposure_definition"]={"exposed":exposed,"comparison":comparison}
    return result

def analyze_rows(rows,source_audit,trials=20000,candidate_edges=None,market=None):
    eligible=core.primary(rows)
    main=label_exposure(core.analyze(rows,trials=trials,candidate_edges=candidate_edges),"Any displayed coupon","No displayed coupon (may include other discount)")
    strict=[r for r in rows if subtype(r) in ("coupon_only","no_discount")]
    strict_res=label_exposure(core.analyze(strict,trials=trials,candidate_edges=candidate_edges),"Coupon only","No explicit discount")
    all_discount=[{**r,"discounted":r["discount_try"]>0} for r in rows]
    general=label_exposure(core.analyze(all_discount,trials=trials,candidate_edges=candidate_edges),"Any explicit discount","No explicit discount")
    if market is not None:
        def add_market(result, groups):
            a=result["audit"]
            for k in groups:
                g=market[k]
                a["total"]+=g["n"];a["market"]+=g["n"];a["reconciled"]+=g["reconciled"]
                if g["n"]:
                    a["period_years"]=[min(a["period_years"][0],g["min_year"]),max(a["period_years"][1],g["max_year"])]
        add_market(main,market)
        add_market(general,market)
        add_market(strict_res,["coupon_only","no_discount"])
    groups={}
    for name in ("coupon_only","coupon_and_other","other_only","no_discount"):
        sub=[r for r in eligible if subtype(r)==name]
        groups[name]={"n":len(sub),"gross_median":st.median(r["listed_items_subtotal_try"] for r in sub),
                      "net_median":st.median(r["quoted_total_try"] for r in sub)}
    return {"source_audit":source_audit,"subtypes":groups,
            "primary_coupon_any_vs_no_coupon":main,
            "strict_coupon_only_vs_no_discount":strict_res,
            "original_all_discount_vs_no_discount":general}

def run(path=DEFAULT, trials=20000):
    raw,rows=load_receipts(path)
    audit={"orders":len(raw),"unique_order_keys":len({r["order_key"] for r in raw}),
           "all_coupon_orders":sum(r["coupon_try"]>0 for r in rows),
           "all_no_coupon_orders":sum(r["coupon_try"]==0 for r in rows),
           "total_coupon_discount_try":round(sum(r["coupon_try"] for r in rows),2),
           "total_quoted_try":round(sum(r["quoted_total_try"] for r in rows),2),
           "companion_integrity":validate_companions(path,raw)}
    return analyze_rows(rows,audit,trials=trials)

def run_public(folder=PUBLIC,trials=20000):
    from public_data import load_public
    rows,edges,manifest=load_public(folder)
    market=manifest["market_aggregate_by_subtype"]
    n=len(rows)+sum(x["n"] for x in market.values())
    coupon_n=sum(r["coupon_try"]>0 for r in rows)+sum(market[k]["n"] for k in ("coupon_only","coupon_and_other"))
    audit={"orders":n,"unique_order_keys":n,"all_coupon_orders":coupon_n,"all_no_coupon_orders":n-coupon_n,
           "total_coupon_discount_try":round(sum(r["coupon_try"] for r in rows)+sum(x["total_coupon_try"] for x in market.values()),2),
           "total_quoted_try":round(sum(r["quoted_total_try"] for r in rows)+sum(x["total_quoted_try"] for x in market.values()),2),
           "companion_integrity":manifest["historical_private_companion_audit"]}
    return analyze_rows(rows,audit,trials=trials,candidate_edges=edges,market=market)

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--input",type=Path,default=None,help="Optional private enriched source; defaults to bundled public data")
    p.add_argument("--output",type=Path,default=ROOT/"results"/"summary.json")
    a=p.parse_args()
    if a.input is not None and not a.input.is_file():p.error("Private input not found")
    r=run(a.input) if a.input else run_public();a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2,allow_nan=False)+"\n")
    print("Wrote aggregate results:",a.output)
