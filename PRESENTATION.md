# The Coupon Paradox — two-minute walkthrough

## 1. I studied my own receipts

287 personal order confirmations → 240 restaurant orders → 236 eligible orders. 181 coupon vs 55 no coupon. Every restaurant receipt reconciles. I distinguish coupons from other explicit discounts rather than treating them as the same.

![Exposure groups](figures/01_coupon_groups.svg)

## 2. The raw pattern

![Medians](figures/02_coupon_medians.svg)

Coupon-only receipts have a median listed basket of 475 TRY, vs 325 without any explicit discount. This does not establish a causal comparison.

## 3. A more careful comparison

![Within-seller time controls](figures/03_time_sensitivity.svg)

Among same-seller-quarter overlap, coupon vs no coupon: basket +17.37%, quoted total −9.92%, n=103. Same-month basket difference +4.05%, p≈0.503. The permutation p≈0.00015 for quarter relies on exchangeability; the seven-seller sign test p=0.03125 is assumption-dependent and not causal.

![Alternative exposure definitions](figures/04_exposure_sensitivity.svg)

Coupon-only vs no-discount: +17.25%, seller-sign p=0.125. Different exposure definitions and time windows produce different overlaps.

![Near-date matching](figures/05_nearest_date.svg)

Closest-date pairs yield a smaller basket contrast. My contribution is to test whether the attractive raw marketing story is stable, rather than equating a small p-value with proof.

## 4. Defense questions

- Why this question? Personal consumer behavior and economics; interesting potential difference between listed basket and checkout.
- Are receipts purchases actually settled? No. They are confirmations with quoted totals; refunds and cancellations are not fully linked.
- What's the comparator? Coupon not displayed, including other-only discounts. Pure coupon/no-discount is a stricter sensitivity.
- Why quarter? Same seller and calendar window improve comparability while preserving overlap; month/year and nearby dates reveal limitations. No complete inflation adjustment.
- Why p-values are not conclusive? No randomized assignment, clustering, selection, exploratory model; seller-level and shorter-time checks matter.
- Can you estimate the probability of ordering after receiving a coupon? Not with confirmation-only data. Need coupon availability and no-order opportunities.
- Why not use all 1,005 messages as orders? Confirmation, invoice, refund and promotion notices are different event types; adding them would duplicate or invent purchases.
- Can the teacher rerun? Yes. The public analytic dataset and ranked pair table reproduce all numerical results with Python. Original receipts and ledgers stay private; the extraction/ledger audit cannot be recreated from the minimized release.
