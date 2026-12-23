"""Generate publication-ready SVG charts from aggregate output only."""
import json, html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C={"indigo":"#305caa","teal":"#087e8d","ink":"#172842","muted":"#536581","line":"#dce4ef","white":"#ffffff","orange":"#bd601d"}
def text(x,y,s,size=16,fill=None,anchor="start",weight="normal"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill or C["ink"]}" text-anchor="{anchor}" font-weight="{weight}">{html.escape(str(s))}</text>'
def rect(x,y,w,h,fill,rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>'
def line(x1,y1,x2,y2,color=None,sw=1,dash=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color or C["line"]}" stroke-width="{sw}" stroke-dasharray="{dash}"/>'
def write(name,parts,w=860,h=430):
    path=ROOT/"figures"/name;path.parent.mkdir(exist_ok=True)
    path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial, sans-serif" role="img">'+rect(0,0,w,h,C["white"])+''.join(parts)+'</svg>',encoding="utf-8")
def generate(r):
    a=r["audit"];d=r["descriptive"];q=r["stratified"]["quarter"]
    p=[text(28,35,"From receipts to analyzable restaurant orders",23,weight="bold"),
       text(28,59,"Personal confirmation emails | data quality and eligibility",14,C["muted"])]
    nums=[(a["total"],"Unique confirmations",C["indigo"]),(a["restaurant"],"Restaurant records",C["teal"]),(a["primary_n"],"Eligible, reconciled",C["teal"]),(q["n"],"Matched-quarter overlap",C["orange"])]
    for i,(n,lab,col) in enumerate(nums):
        x=28+i*208;p+=[rect(x,96,195,135,"#f1f5fa",10),text(x+15,149,n,39,col,weight="bold"),text(x+15,179,lab,13),text(x+15,207,f"{n/a['total']:.0%} of all receipts",12,C["muted"])]
    p+=[text(28,262,"Excluded: 47 market orders; 4 probable restaurant cancellations.",16),
        text(28,290,"Primary restaurants: 200 discounted vs 36 without a displayed order-level discount.",15),
        text(28,318,"Overlap subset: 61 discounted vs 25 without discount; 13 seller-quarter strata.",15)]
    write("01_data_funnel.svg",p,h=350)
    p=[text(28,35,"Bigger listed baskets, slightly lower quoted totals",23,weight="bold"),
       text(28,59,"Unadjusted medians and interquartile ranges | nominal TRY",14,C["muted"])]
    x0=250; scale=1.02
    for tick in range(0,551,100):
        x=x0+tick*scale;p+=[line(x,95,x,339),text(x,361,tick,13,C["muted"],"middle")]
    for k,(label,key,group,c) in enumerate([("Listed basket • no discount","gross","no_discount",C["indigo"]),("Listed basket • discount","gross","discount",C["teal"]),("Quoted total • no discount","net","no_discount",C["indigo"]),("Quoted total • discount","net","discount",C["teal"])]):
        y=115+k*58;v=d[group][key];m=v["median"];lo=v["q1"];hi=v["q3"]
        p += [text(28,y+6,label,14),line(x0+lo*scale,y,x0+hi*scale,y,c,7),f'<circle cx="{x0+m*scale}" cy="{y}" r="7" fill="{c}" stroke="#fff" stroke-width="2"/>',text(x0+hi*scale+10,y+5,f"{m:.1f}",14,c,weight="bold")]
    p += [text(28,395,"Discount n=200; no discount n=36. Differences are descriptive, not causal.",14,C["muted"])]
    write("02_basket_and_checkout.svg",p,h=425)
    p=[text(28,35,"A tighter comparison weakens the basket association",23,weight="bold"),
       text(28,59,"Within-seller weighted log contrast, converted to percent | different overlap subsets",14,C["muted"])]
    x0=460;scale=10
    for t in (-20,-10,0,10,20,30):
        x=x0+t*scale;p+=[line(x,91,x,320,C["ink"] if t==0 else C["line"],2 if t==0 else 1),text(x,342,f"{t:+d}%" if t else "0%",13,C["muted"],"middle")]
    for i,period in enumerate(("year","quarter","month")):
        z=r["stratified"][period]; y=120+i*76; v=z["gross_pct"]; lo,hi=z["naive_bootstrap_95"]
        p += [text(28,y-9,f"Same seller / {period}",16,weight="bold"),text(28,y+12,f"n={z['n']}; {z['strata']} strata",13,C["muted"]),
              line(x0+lo*scale,y-8,x0+hi*scale,y-8,C["teal"],3),
              f'<circle cx="{x0+v*scale}" cy="{y-8}" r="6" fill="{C["teal"]}"/>',text(x0+max(v,hi)*scale+9,y-4,f"{v:+.1f}%",15,C["teal"],weight="bold")]
        nv=z["net_pct"];p += [line(x0,y+14,x0+nv*scale,y+14,C["indigo"],4),f'<circle cx="{x0+nv*scale}" cy="{y+14}" r="5" fill="{C["indigo"]}"/>',text(x0+nv*scale-8,y+19,f"{nv:+.1f}%",12,C["indigo"],"end")]
    p += [text(28,376,"Teal: basket with naive 95% bootstrap interval. Blue: quoted total (point estimate).",14,C["muted"]),
          text(28,398,"Intervals are not cluster-robust; seller-level sign-flip p=0.125 for the quarter model.",14,C["muted"])]
    write("03_adjustment_sensitivity.svg",p,h=430)
    p=[text(28,35,"Near-date matches tell a more cautious story",23,weight="bold"),
       text(28,59,"Greedy non-reused pairs, same seller | basket contrast (%)",14,C["muted"])]
    x0=310;scale=18
    for t in (-5,0,5,10,15,20,25):
        x=x0+t*scale;p += [line(x,91,x,313,C["ink"] if t==0 else C["line"],2 if t==0 else 1),text(x,334,f"{t}%",13,C["muted"],"middle")]
    for i,z in enumerate(r["nearest_date"]):
        y=116+53*i;v=z["gross_pct"];x=x0+v*scale
        p += [text(28,y+5,f"≤ {z['days']} days | {z['pairs']} pairs",15),line(x0,y,x,y,C["teal"],8),
              f'<circle cx="{x}" cy="{y}" r="5" fill="{C["teal"]}"/>',text(x+10,y+5,f"{v:+.1f}%",15,C["teal"],weight="bold")]
    p += [text(28,375,"Each window changes pair composition; small samples do not establish a causal effect.",14,C["muted"])]
    write("04_nearest_date.svg",p,h=400)
if __name__=="__main__":generate(json.loads((ROOT/"results"/"summary.json").read_text()))
