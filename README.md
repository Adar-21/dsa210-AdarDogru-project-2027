# The Coupon Paradox
## Bigger baskets, lower checkouts?

**Adar Doğru · DSA210 Introduction to Data Science · Fall 2026**

**Question:** Within my Yemeksepeti restaurant-order confirmations, is a separately displayed coupon redemption associated with higher listed product subtotals and lower quoted checkout totals? Does that association persist when I compare orders from the same seller and similar periods?

The enriched personal receipt export now separates coupons from other discounts. This version supersedes the pilot that grouped all explicit order-level discounts together.

## 30-second takeaway

181 of 236 eligible restaurant orders had a recorded coupon; 55 did not (19 of the latter had another discount). The comparison is between observed orders, not randomized coupon offers.

| Same-seller comparison | Orders | Listed basket contrast | Quoted checkout contrast |
|---|---:|---:|---:|
| Year | 136 | +10.39% | −16.85% |
| **Quarter (main)** | **103** | **+17.37%** | **−9.92%** |
| Month | 32 | +4.05% | −16.60% |

The quarter row-permutation p ≈ 0.00015, whereas month p ≈ 0.503. The quarter seller sign-flip sensitivity p = 0.03125 with seven sellers; the stricter coupon-only vs no-discount contrast has p = 0.125 with six sellers. These conditional, assumption-dependent tests do **not** establish a stable causal effect. Different windows contain different samples.

![Time comparison](figures/03_time_sensitivity.svg)

## Data

My existing personal confirmation archive contains 287 unique orders (May 2024–December 2026), 240 restaurant and 47 market. All 240 restaurant receipts reconcile; four probable cancellations are excluded. The separate private product and receipt ledger tables contain 1,056 and 1,549 rows respectively. Both verify against the order-level sums without discrepancies.

![Coupon exposure groups](figures/01_coupon_groups.svg)

| Exposure group | n | Listed subtotal median (TRY) | Quoted total median (TRY) |
|---|---:|---:|---:|
| Coupon only | 129 | 475.00 | 325.00 |
| Coupon plus other discount | 52 | 442.00 | 270.51 |
| Other discount only | 19 | 440.00 | 379.90 |
| No separately displayed discount | 36 | 325.00 | 336.50 |

These are nominal currency values and descriptive medians across different orders.

![Medians by exposure](figures/02_coupon_medians.svg)

## Robustness

![Exposure comparison](figures/04_exposure_sensitivity.svg)

The stricter coupon-only comparison and the original all-discount comparison are documented, rather than silently discarding the pilot. The tighter-date comparisons have small samples and the estimated basket contrast weakens.

![Nearest-date comparison](figures/05_nearest_date.svg)

## Read and reproduce

- [Analysis notebook](analysis.ipynb), with actual public-data computation and figures
- [Research report](REPORT.md)
- [Data provenance and dictionary](DATA_DICTIONARY.md)
- [Presentation and defense](PRESENTATION.md)
- [Turkish run guide](HOW_TO_RUN_TR.md)
- [Project roadmap](ROADMAP.md)
- [Verification record](VERIFICATION.md)
- [Machine-readable aggregate results](results/summary.json)
- [Pseudonymized restaurant analysis data](data/restaurant_orders.csv)
- [Ranked time-window candidates](data/nearest_pair_candidates.csv)
- [Market aggregate and historical source audit](data/source_manifest.json)

The analysis uses Python 3.10+ standard library only; no API, external dataset or paid software is required. Jupyter is optional. The [reproduction workflow](.github/workflows/reproduce.yml) runs the public-data tests on GitHub Actions.

```sh
python3 -m unittest discover -s tests -v
python3 src/coupon_analysis.py
python3 src/figures.py
```

**Independent replication:** the bundled data are real analysis-required records, not synthetic: 240 pseudonymized restaurant orders (including four flagged cancellations), 232 eligible exposure-discordant candidate pairs with ordinal gap ranks and window membership, and aggregate information for 47 excluded market orders. All published numerical results and sensitivity checks regenerate exactly from these files. Year/month and numeric monetary values are retained; names, exact timestamps, product descriptions, payment details, original receipt and email identifiers are not. The public rows are pseudonymized personal order observations, not anonymous population data. Original raw receipts and companion ledgers remain private; the manifest preserves their historical audit counts, which cannot be independently revalidated from the minimized release. An optional private-source rerun uses `python3 src/coupon_analysis.py --input /path/to/private/orders.csv`.

**Limitations:** The receipt only tells us that a coupon was redeemed, not whether one was available or what would have happened without it. Unknown eligibility, selection, inflation, restaurant preferences, other discounts, shared meals, missing/failed orders, serial dependence and imperfect cancellation linkage limit inference. The request for official account data is pending, but is not necessary for this question.

Official [course instructions](https://sucourse.sabanciuniv.edu/plus/mod/resource/view.php?id=390635) permit personal data. No external datasets are used; contextual literature only.
