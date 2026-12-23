"""Charts from aggregates; no receipt rows are rendered."""
import json
from svg_helpers import ROOT, text, rect, line, write, C
def generate(r):
    groups=r["subtypes"]; p=r["primary_coupon_any_vs_no_coupon"]
    colors=[C["teal"],"#4798a5",C["orange"],C["indigo"]]
    names=["Coupon only","Coupon + other","Other discount only","No displayed discount"]
    p1=[text(28,35,"Coupon redemption can now be distinguished from other discounts",22,weight="bold"),
        text(28,59,"Eligible restaurant receipts (n=236); explicit receipt-level discounts",14,C["muted"])]
    for i,(name,z,c) in enumerate(zip(names,groups.values(),colors)):
        y=105+i*62;p1 += [text(28,y+20,name,16),rect(260,y,z["n"]*3.7,28,c,4),text(270+z["n"]*3.7,y+20,z["n"],16,c,weight="bold")]
    p1 += [text(28,384,"129 coupon only + 52 mixed = 181 coupon receipts; 55 no coupon.",15,C["muted"])]
    write("01_coupon_groups.svg",p1,h=415)
    pt=[text(28,35,"Coupon-only receipts have a larger median listed basket",23,weight="bold"),
        text(28,59,"Four receipt groups; nominal TRY, descriptive medians",14,C["muted"])]
    x0=245;scale=0.98
    for tick in range(0,551,100):
        x=x0+tick*scale;pt +=[line(x,86,x,347),text(x,370,tick,13,C["muted"],"middle")]
    for i,(name,z,c) in enumerate(zip(names,groups.values(),colors)):
        y=100+i*63
        pt += [text(28,y+20,name,15),text(28,y+40,f"n={z['n']}",12,C["muted"]),
               rect(x0,y,z["gross_median"]*scale,17,c,3),text(x0+z["gross_median"]*scale+8,y+13,f"{z['gross_median']:.1f}",13,c,weight="bold"),
               rect(x0,y+23,z["net_median"]*scale,17,"#8292a7",3),text(x0+z["net_median"]*scale+8,y+36,f"{z['net_median']:.1f}",13,C["muted"])]
    pt += [text(28,404,"Colored: listed subtotal. Gray: quoted checkout after displayed discounts and fees.",14,C["muted"])]
    write("02_coupon_medians.svg",pt,h=430)
    q=[text(28,35,"The same-month comparison weakens the basket contrast",23,weight="bold"),
       text(28,59,"Coupon vs no coupon; within-seller weighted log contrast (%)",14,C["muted"])]
    x0=455;scale=11
    for t in (-20,-10,0,10,20,30):
        x=x0+t*scale;q += [line(x,90,x,320,C["ink"] if t==0 else C["line"],2 if t==0 else 1),text(x,342,f"{t}%",13,C["muted"],"middle")]
    for i,k in enumerate(("year","quarter","month")):
        z=p["stratified"][k]; y=120+i*76;v=z["gross_pct"];lo,hi=z["naive_bootstrap_95"];nv=z["net_pct"]
        q += [text(28,y-9,f"Same seller / {k}",16,weight="bold"),text(28,y+12,f"n={z['n']}; {z['strata']} strata",13,C["muted"]),
              line(x0+lo*scale,y-8,x0+hi*scale,y-8,C["teal"],3),f'<circle cx="{x0+v*scale}" cy="{y-8}" r="6" fill="{C["teal"]}"/>',
              text(x0+max(v,hi)*scale+7,y-4,f"{v:+.1f}%",14,C["teal"],weight="bold"),
              line(x0,y+14,x0+nv*scale,y+14,C["indigo"],4),f'<circle cx="{x0+nv*scale}" cy="{y+14}" r="5" fill="{C["indigo"]}"/>',text(x0+nv*scale-8,y+19,f"{nv:+.1f}%",13,C["indigo"],"end")]
    q += [text(28,376,"Teal: listed basket + naive 95% bootstrap interval. Blue: quoted checkout.",14,C["muted"]),
          text(28,398,"The intervals ignore seller-level and serial dependence; this is observational.",14,C["muted"])]
    write("03_time_sensitivity.svg",q,h=430)
    s=[text(28,35,"The result is sensitive to both design and comparison window",23,weight="bold"),
       text(28,59,"Quarter estimates across exposure definitions; nominal amounts, log-scale contrast",14,C["muted"])]
    x0=500;scale=14
    for t in (-20,-10,0,10,20):
        x=x0+t*scale;s +=[line(x,91,x,310,C["ink"] if t==0 else C["line"],2 if t==0 else 1),text(x,332,f"{t}%",13,C["muted"],"middle")]
    keys=("primary_coupon_any_vs_no_coupon","strict_coupon_only_vs_no_discount","original_all_discount_vs_no_discount")
    labels=("Any coupon vs no coupon","Coupon only vs no discount","Any explicit discount vs none")
    for i,(k,label) in enumerate(zip(keys,labels)):
        z=r[k]["stratified"]["quarter"]; y=120+i*75
        s += [text(28,y-4,label,15,weight="bold"),text(28,y+15,f"n={z['n']}",13,C["muted"])]
        for j,(v,col) in enumerate(((z["gross_pct"],C["teal"]),(z["net_pct"],C["indigo"]))):
            yy=y-10+j*24;x=x0+v*scale
            s += [line(x0,yy,x,yy,col,6),text(x+(7 if v>0 else -7),yy+5,f"{v:+.1f}%",13,col,"start" if v>0 else "end",weight="bold")]
    s +=[text(28,370,"Teal: basket value. Blue: quoted checkout. Different exposure groups have different overlap.",14,C["muted"])]
    # use wider viewbox to guarantee the long positive annotation fits.
    write("04_exposure_sensitivity.svg",s,w=920,h=400)
    m=[text(28,35,"Closest-date pairs are a separate robustness check",23,weight="bold"),
       text(28,59,"Greedy pairs, same seller, no reused order within a window",14,C["muted"])]
    x0=350;scale=16
    for t in (-10,0,10,20,30):
        x=x0+t*scale;m +=[line(x,92,x,310,C["ink"] if t==0 else C["line"],2 if t==0 else 1),text(x,334,f"{t}%",13,C["muted"],"middle")]
    for i,z in enumerate(p["nearest_date"]):
        y=115+53*i;v=z["gross_pct"];x=x0+v*scale
        m +=[text(28,y+5,f"≤ {z['days']} days | {z['pairs']} pairs",15),line(x0,y,x,y,C["teal"],7),text(x+8,y+5,f"{v:+.1f}%",15,C["teal"],weight="bold")]
    m+=[text(28,375,"Narrower windows change pair composition and sample size; not a causal estimate.",14,C["muted"])]
    write("05_nearest_date.svg",m,w=900,h=400)
if __name__=="__main__":generate(json.loads((ROOT/"results"/"summary.json").read_text()))
