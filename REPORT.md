# Research report: The Coupon Paradox
**Adar Doğru | DSA210 | December 2026 | Version 2 (coupon-specific)**

## Abstract

Discounted orders can appear to provide larger baskets at lower checkout costs, but receipt-based evidence is observational. I analyzed 287 unique personal Yemeksepeti order confirmations. Of 236 eligible restaurant orders, 181 contained a separately displayed coupon and 55 did not. In the 103-order same-seller-quarter overlap, coupon redemption was associated with a +17.37% listed-subtotal contrast and a −9.92% quoted-checkout contrast on the weighted geometric scale. Same-month and close-date contrasts are smaller. Strictly comparing coupon-only orders against orders with no displayed discount yields +17.25% on the quarter specification, with a seller-level sign-flip sensitivity p = 0.125. Findings describe association, not the causal effect of coupon offers.

## 1. Research question and hypotheses

**Question:** Among my observed restaurant orders, is recorded coupon redemption associated with larger listed baskets, and how sensitive is the relationship to the time window, seller overlap, and other discounts?

Primary outcome = natural log of the listed priced-product subtotal before separately displayed receipt-level reductions (item prices may already include item-specific reductions). Secondary outcome = log quoted final total, including separately shown fees and discounts. This total is not independently verified bank settlement; it does not measure all future savings, purchase frequency or lifetime spend.

Exposure = coupon line with a positive explicit coupon amount. The comparison group includes any receipt without a separately displayed coupon, including 19 other-discount-only orders. A stricter contrast restricts the data to coupon-only vs no explicit discount, excluding mixed and other-only orders. A third all-discount contrast reproduces the original pilot.

H0: the weighted mean within-seller-quarter difference in mean log subtotal between the exposed and comparison orders is zero. H1: it is nonzero. The permutation test uses a conditional exchangeability null, not a randomized experimental null. The research question and main specification were refined after an exploratory pilot, not preregistered.

## 2. Data provenance, integrity and inclusion

Source: personal Gmail receipt history, queried 23 December 2026. 1,005 Yemeksepeti messages comprise 287 confirmations, 135 invoices, 14 refund notices, four cancellation notices, 377 promotional-message candidates and 188 other messages. Order confirmations extend from 25 May 2024 to 19 December 2026. The receipt identifier and source key are unique for all 287. The enriched orders CSV separates coupon from other discount magnitudes. The previous private CSV and the enriched CSV match across all 287 dates/times, subtotal, quoted total, total discount, category, reconciliation flags, probable cancellation flags and priced line counts.

| Stage | n |
|---|---:|
| Unique receipt confirmations | 287 |
| Restaurants | 240 |
| Markets excluded | 47 |
| Reconciled restaurant receipts | 240 |
| Probable cancellations excluded | 4 |
| Eligible restaurant orders | 236 |
| Coupon / no coupon | 181 / 55 |
| Same-seller-quarter overlap | 103 |

All 1,056 priced product rows agree with the extracted listed subtotals; all 1,549 ledger rows agree with the extracted ledger totals. 29 market receipts show a nonzero reconciliation gap; we do not manufacture fee categories. All restaurant receipts reconcile. Four probable cancellation candidates were found by merchant and subsequent time window, not verified order identifier. As a sensitivity, retaining them leaves the primary quarter effect unchanged. No assertion is made that all orders, all coupons or actual bank settlement are captured.

Invoices have a different scope: only 47 of 135 match a specific order by identifier, and service invoices may not represent the whole basket. All 14 refund records lack confirmed order links; campaign messages may be reminders or general promotions. None of these is treated as an additional purchase or used to infer precise coupon assignment. The official personal-data request is pending and optional for this analysis.

## 3. Descriptive analysis

| Group | n | Gross median | Gross Q1–Q3 (if reported) | Checkout median |
|---|---:|---:|---:|---:|
| Any coupon | 181 | 456.00 | 352.00–510.00 | 309.90 |
| No coupon | 55 | 390.00 | 300.00–587.50 | 353.99 |

Raw coupon median gross difference: +16.92%; quoted-total median difference: −12.46%. These are unordered populations across differing time periods and restaurants, not counterfactual savings. The checkout median is not the gross median minus median discounts.

| Exposure subtype | n | Gross median (TRY) | Checkout median (TRY) |
|---|---:|---:|---:|
| Coupon only | 129 | 475.00 | 325.00 |
| Coupon and other | 52 | 442.00 | 270.51 |
| Other only | 19 | 440.00 | 379.90 |
| Neither | 36 | 325.00 | 336.50 |

## 4. Methods

For each seller-period stratum with at least one order per exposure arm, compute mean log subtotal difference (exposed minus comparison). Use overlap weight w = n_exposed × n_comparison / (n_exposed + n_comparison). Aggregate weighted differences; convert beta to 100 × (exp(beta) − 1). This is the discount-indicator coefficient from an unweighted order-level linear regression with stratum fixed effects, expressed as a geometric-scale contrast. It is not an arithmetic difference of per-order means. The main period is a calendar quarter; year and month are sensitivity choices. Within-seller and calendar matching mitigates but cannot eliminate changes in pricing, menus or consumer decisions.

For each period the conditional permutation test shuffles pooled log-subtotals inside each stratum, holding exposure counts fixed (20,000 trials, fixed seed, two sides, plus-one p-value). A 4,000-draw within-arm bootstrap interval is **naive**: it omits dependence between orders, seller-level correlation and selection. No confirmatory significance is claimed. The seller-level sign-flip test enumerates sign changes of weighted seller contributions; it relies on sign symmetry and few independent clusters. It is a sensitivity check, not a causal remedy. For matching, greedy same-seller opposite-exposure pairs select closest dates first without reusing orders within each window.

## 5. Results

| Period | Orders | Coupon / noncoupon | Strata | Gross % | Net % | Permutation p |
|---|---:|---:|---:|---:|---:|---:|
| Year | 136 | 94 / 42 | 13 | +10.39 | −16.85 | 0.01400 |
| Quarter | 103 | 71 / 32 | 16 | +17.37 | −9.92 | 0.00015 |
| Month | 32 | 18 / 14 | 10 | +4.05 | −16.60 | 0.50322 |

- Quarter naive bootstrap 95% interval for basket contrast: +11.89% to +23.80%, not dependence-robust.
- Seven seller clusters, sign-flip p = 0.03125. This suggests a direction across those clusters under symmetry assumptions, but with seven sellers the test is coarse and selection, targeting and serial dependence remain.
- Leave-one-seller-out effect range: +13.83% to +18.97%.
- Restrict quarters to at least two orders per arm: 48 orders, five strata, +13.34%.
- Reinclude four probable cancellations: 240 eligible restaurant confirmations before flag exclusion, unchanged quarter estimate.
- Quarter priced line count difference +0.57; a receipt line is not necessarily an individual item quantity.

### Alternative exposure definitions

| Exposure (quarter) | n | Gross % | Net % | Cluster sign-flip p |
|---|---:|---:|---:|---:|
| Any coupon vs no coupon | 103 | +17.37 | −9.92 | 0.03125 |
| Coupon only vs no explicit discount | 86 | +17.25 | −11.45 | 0.125 |
| Any explicit discount vs none (original pilot) | 86 | +17.25 | −11.45 | 0.125 |

The stricter quarter sample happens to have the same effective overlap as the original pilot; it is not a new independent replication. Mixed/other-only orders do not contribute to the original quarter overlap. The new comparison includes other-discount-only baselines and therefore offers additional overlap. This is a different comparison population; none of these estimates isolates randomized assignment.

### Temporal sensitivity, main exposure

| Maximum gap | Pairs | Gross contrast (%) | Net contrast (%) |
|---|---:|---:|---:|
| 7 days | 9 | +5.99 | −15.23 |
| 14 days | 14 | +5.22 | −16.28 |
| 30 days | 24 | +14.40 | −11.09 |
| 60 days | 30 | +18.69 | −9.66 |

The smaller short-window estimates and weak month test are important. Changing windows also changes composition and precision. Neither result alone proves or disproves a causal effect. The stricter comparison's seven-day estimate is −0.83% (six pairs); fourteen-day +1.83% (nine pairs).

## 6. Limitations and interpretation

- Only orders with confirmations are observed. Unused coupons, eligibility gates, minimum order conditions, offer windows and abandoned carts are not known for this complete period. A coupon that was available but not redeemed is not necessarily visible.
- Coupon redemption and basket selection occur together; a minimum-spend threshold, restaurant choices or targeted offers can induce selection and reverse timing. We cannot estimate purchase probability on days with/without offers using this input.
- Time bands only partially mitigate long-run nominal TRY price changes; no external price index is included and no inflation-adjusted or real-spending claim is made. Item preferences and food composition may vary.
- Other discounts remain in the main comparison; the stricter analysis changes this definition and also the overlap. It is not a randomized isolated coupon effect.
- Repeated purchases from a few sellers and serial dependence may violate conditional exchangeability. The sign-flip check relies on symmetry. The quarter result was refined after a pilot; p-values should not be interpreted as confirmatory and multiple comparisons are exploratory.
- Confirmed orders are not necessarily delivered, paid or settled. Refund/charge reversal and missing receipt coverage are uncertain. Restaurant results are not market or entire-account results.
- A final quoted total mechanically subtracts coupons while other factors fixed. This does not establish savings compared with what I would otherwise buy or total spending over time.
- This is a single personal history, not a representative survey or population estimate.

If official data provide coupon availability, dates, thresholds and non-redemption, a separate analysis could investigate coupon eligibility and order opportunities or bunching near thresholds. Even then, targeting and confounding would remain unless the design provided a credible causal comparison. This is optional; the present project is complete without waiting for that reply.

## 7. Conclusion

In my observed restaurant receipts, coupon redemption is associated with larger listed product subtotals and smaller quoted checkout totals in raw summaries and the same-seller-quarter comparison. Shorter matching windows yield smaller basket contrasts; sensitivity also varies under stricter exposure definitions. This is a study of a real personal marketing pattern and its robustness, not a claim that coupons caused me to spend more or saved money overall.

## 8. Reproducibility and data privacy

Independent reviewers can now rerun the full numerical analysis directly from the publicly bundled pseudonymized inputs: 240 restaurant records, 232 candidate pair records (ordinal gap rank and minimum eligible window), and market aggregate counts/totals for the 47 excluded market observations. The published numerical results regenerate exactly. Month/year and required monetary/count/flag features are retained. Exact dates, time-of-day, seller names, original receipt IDs, products, payment methods and email records are omitted. Candidate ranks preserve the original greedy pairing decisions without releasing exact timestamps or gap values. The original receipt extraction and companion ledger integrity checks are historical private-source audit results, not independently reconstructible from the public data; the owner can rerun them with the original files. Pseudonymization reduces unnecessary disclosure but does not make an identified individual's purchase values anonymous.

Machine learning is not a requirement in the course instructions and would not address the inferential question or targeting bias. The project uses personal data, data cleaning, descriptive visualization, explicit hypotheses and sensitivity tests. The repository must retain the already submitted URL and be public at evaluation; commits should document genuine progress.

## References

- DSA210 [Course Project Instructions](https://sucourse.sabanciuniv.edu/plus/mod/resource/view.php?id=390635).
- Montazeri, S., Tamaddoni, A., Stakhovych, S., & Ewing, M. (2021). Empirical decomposition of customer responses to discount coupons in online FMCG retailing. *Journal of Retailing and Consumer Services, 58*, 102340. https://doi.org/10.1016/j.jretconser.2020.102340
- Hernán, M. A., & Robins, J. M. (2020). *Causal Inference: What If*. Chapman & Hall/CRC. https://miguelhernan.org/whatifbook

Literature is conceptual context only; no external observations enter this analysis.
