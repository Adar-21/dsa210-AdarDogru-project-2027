"""Assemble notebook and capture actual aggregate outputs via Python, without Jupyter dependency."""
import os,sys,json,contextlib,io
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];os.chdir(ROOT)
cells=[]; ns={}
def md(s):cells.append({"cell_type":"markdown","metadata":{},"source":s.splitlines(keepends=True)})
def code(s):
    cap=io.StringIO()
    with contextlib.redirect_stdout(cap):exec(compile(s,"analysis.ipynb","exec"),ns)
    cells.append({"cell_type":"code","execution_count":1+sum(c["cell_type"]=="code" for c in cells),
             "metadata":{},"source":s.splitlines(keepends=True),"outputs":[{"output_type":"stream","name":"stdout","text":cap.getvalue().splitlines(keepends=True)}]})
md("""# The Coupon Paradox — coupon-specific, publicly reproducible
**Adar Doğru · DSA210 · Fall 2026**

Question: Among my restaurant receipts, is separately displayed coupon redemption associated with higher listed subtotal and lower quoted checkout total? Are the results stable after controlling for seller and calendar period?

This is exploratory, observational research. Offer availability and unused coupons are not fully observed. The earlier all-discount exposure is retained as a sensitivity; it is not the new primary question.
""")
code("""import os, sys, json
from pathlib import Path
sys.path.insert(0,str(Path("src").resolve()))
import coupon_analysis as analysis
private_input=Path(os.environ.get("DSA210_PRIVATE_INPUT","private/orders.csv"))
if private_input.is_file():
    res=analysis.run(private_input)
    print("Mode: actual private-input computation.")
else:
    res=analysis.run_public()
    print("Mode: actual computation from bundled pseudonymized public analysis data.")
p=res["primary_coupon_any_vs_no_coupon"]
print("Exposure:",p["exposure_definition"])
""")
md("""## 1. Source and eligibility
My receipt archive provides 287 unique confirmations. Exclude 47 market orders (29 unreconciled receipts) and four probable restaurant cancellations. The enriched source separately records coupon and other order-level discount amounts. Historical audit checked 1,056 product and 1,549 ledger rows against receipt aggregates. The public input has 240 pseudonymized restaurant rows, market aggregates, and ranked time-window candidates; it reproduces the analysis without releasing receipt timestamps or private ledgers.
""")
code("""for k,v in res["source_audit"].items():print(k,":",v)
print("Primary audit:",p["audit"])
""")
md("![Coupon exposure](figures/01_coupon_groups.svg)")
md("""## 2. Exploratory analysis
Four subtypes make the distinction between coupon redemption and other discounts explicit. Any coupon is the primary exposure; the no-coupon group may have a noncoupon discount. Raw medians describe different orders and are not adjusted for time, seller or selection.
""")
code("""for key,z in res["subtypes"].items():
    print(f"{key:19s} n={z['n']:3d} gross={z['gross_median']:7.2f} checkout={z['net_median']:7.2f}")
for k,z in p["descriptive"].items():
    print(k,"gross IQR:",z["gross"]["q1"],"to",z["gross"]["q3"])
""")
md("![Raw medians](figures/02_coupon_medians.svg)")
md("""## 3. Conditional hypothesis and sensitivity
H0: weighted difference in mean log listed subtotals between exposed and comparison in same seller-quarter is zero. H1: nonzero. Weights n1*n0/(n1+n0); convert beta to percent via exp(beta)-1. Only strata with both groups enter. A conditional within-stratum permutation test uses 20,000 shuffles; exchangeability is not guaranteed. A 4,000-draw bootstrap interval ignores repeated seller/temporal dependence.
""")
code("""for period,z in p["stratified"].items():
    print(f"{period:8s} n={z['n']:3d} coupon={z['n_exposed']:3d} no-coupon={z['n_comparison']:3d} strata={z['strata']:2d} basket={z['gross_pct']:+6.2f}% checkout={z['net_pct']:+6.2f}% p={z['permutation_p']:.5f}")
print("Quarter naive 95% interval:",p["stratified"]["quarter"]["naive_bootstrap_95"])
print("Seller sign-flip p:",p["seller_cluster_sign_flip_p"])
print("Leave-one-seller-out:",p["leave_one_seller_out_range"])
print("Min two per arm:",p["min_two_per_arm"])
print("Cancellation sensitivity:",p["including_flagged_cancellations"])
""")
md("![Time window comparison](figures/03_time_sensitivity.svg)")
md("""## 4. Change the exposure
The strict coupon-only analysis excludes mixed/other-only discounts. The original all-discount exposure provides continuity with the pilot. Compare estimates and overlap; these are not independent experiments.
""")
code("""for key in ("primary_coupon_any_vs_no_coupon","strict_coupon_only_vs_no_discount","original_all_discount_vs_no_discount"):
    x=res[key];q=x["stratified"]["quarter"]
    print(key,"n=",q["n"],"gross=",round(q["gross_pct"],2),"net=",round(q["net_pct"],2),"seller p=",x["seller_cluster_sign_flip_p"])
""")
md("![Alternative exposures](figures/04_exposure_sensitivity.svg)")
md("""## 5. Nearest-date pairing
Match same seller, opposite coupon exposure, greedily choose nearest time without reuse. Public inputs supply ordinal gap ranks and the minimum eligible window, not exact timestamps; the ordering and window membership are preserved. Tight windows improve comparability but have very few pairs and different composition.
""")
code("""for z in p["nearest_date"]:
    print(f"≤{z['days']:2d} days; {z['pairs']:2d} pairs; basket={z['gross_pct']:+.2f}% checkout={z['net_pct']:+.2f}%")
""")
md("![Close dates](figures/05_nearest_date.svg)")
md("""## 6. Conclusion
Coupon redemption is associated with larger listed baskets and lower quoted checkout totals in the quarter comparison. Shorter dates and stricter exposures weaken the evidence for a stable coupon-basket relationship. Offer availability, eligibility, unplaced orders, price changes, menu choices, serial dependence, cancellation and payment status remain unobserved. No causal claim; no population generalization. The analysis can be independently rerun from the public data without awaiting official account data. Original receipt extraction and ledger validation remain private source audits. See [report](REPORT.md) and [data dictionary](DATA_DICTIONARY.md).
""")
for i,x in enumerate(cells):x["id"]=f"coupon-v3-{i:02d}"
nb={"cells":cells,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python","version":sys.version.split()[0],"file_extension":".py"}},"nbformat":4,"nbformat_minor":5}
(ROOT/"analysis.ipynb").write_text(json.dumps(nb,ensure_ascii=False,indent=1)+"\n")
print("Notebook cells:",len(cells),"executed:",sum(c["cell_type"]=="code" for c in cells))
