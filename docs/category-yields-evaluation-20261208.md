# Category yield for dry-cured meats (evaluations 2026-12-08 and 2026-12-10)

## Problem

The cvxpy estimator estimates almost no water loss for most products:

- the pass 1 power-law prior sums to 100 g;
- pass 2 stays close to pass 1 (prior term), or is not used, e.g. when the main ingredient has no nutrient data;
- the evaporation cost (`EVAPORATION_COST = 0.01`) has little effect. Between 0 and 1, the share error changes by at most 0.5 pp on
  the fr/en/other test sets, and the processed meats total stays at 100 g of ingredients for 100 g of product.

Dry-cured meats lose 30-40% of their weight when dried, and their labels often say so (EU regulation 1169/2011 Annex VIII 4(a),
"100 g of product made from 145 g of pork"). On the water-loss-processed-meat test set, the estimated meat quantity of dry-cured
meats has a median of 73 g, against 146 g declared.

## Change

For products in a dry-cured meats category (`category_yields.py`: `en:dry-sausages`, `en:cured-sausages`, `en:salami`,
`en:chorizo`, `en:dried-meats`, `en:dried-hams`, `en:cured-hams`), the expected total quantity of ingredients is 150 g for
100 g of product. Three things use it:

- the pass 1 power-law prior sums to 150 g. The extra 50 g is water that is lost, added to the ingredients in proportion to their
  prior quantity × water content;
- the evaporation cost is centred on 150 g instead of 100 g;
- the total is bounded between 120 and 250 g, if feasible with the other constraints (bounds skipped for 24 of 209 products).

It is not used when the label gives quantities for 100 g of product: specified percents on the per 100 g basis, or
`specific_ingredients` quantities.

The value comes from Open Food Facts labels of products outside the test sets that state the quantity of meat used for 100 g of
product. The medians are 153 g for dry sausages (171 products), 144 g for cured hams (13) and 152 g for dried hams (7), consistent
with drying yields of 60-70%.

## Results

recipe-estimator-metrics, declared percents and declared quantities hidden. Paired difference with a 95% bootstrap CI.

### Baseline: main + #189 (taxonomy refreshed with the CIQUAL 2025 codes), run 2026-12-10

Baseline: `7742a49` (#189 on main `dc7d14c`). This PR: `938fc61`, a local merge of this PR and #189. With #189, `en:pork` has the
CIQUAL proxy of raw pork shoulder (28001) and `en:beef` of raw beef round (6102), so they contain water and can lose it.

| Test set | Metric | main + #189 | This PR + #189 | Difference |
|---|---|---:|---:|---:|
| water-loss-processed-meat | quantities declared for 100 g of product, mean error per product (g, 114 products) | 45.3 | 38.9 | −6.4 [−9.0, −3.8] |
| water-loss-processed-meat | of which dry-cured meats (55 products), estimated / declared median (g) | 94 / 146 | 108 / 146 | error 49.8 → 36.5 |
| water-loss-dried | quantities declared for 100 g of product (g, 328 products) | 36.1 | 32.8 | −3.2 [−4.6, −2.0] |
| water-loss-dried | of which dry-cured meats (66 products), estimated / declared median (g) | 83 / 146 | 106 / 146 | error 53.8 → 37.8 |
| water-loss-processed-meat | declared percents of moisture-loss products, as recipe share (pp, 385) | 17.2 | 16.9 | −0.3 [−0.6, −0.0] |
| water-loss-processed-meat | the same percents, as quantity for 100 g (pp, 385) | 19.6 | 20.1 | +0.5 [+0.1, +0.9] |
| fr-2026-specified | share error (pp, 1284) | 17.8 | 17.8 | −0.0 [−0.0, +0.0] |
| en-2026-specified | share error (pp, 1271) | 16.0 | 16.0 | −0.0 [−0.0, +0.0] |
| fr-2026-mostly-specified | share error (pp, 928) | 29.7 | 29.7 | −0.0 [−0.0, +0.0] |
| en-2026-mostly-specified | share error (pp, 436) | 30.7 | 30.7 | +0.0 [+0.0, +0.0] |
| other-2026-mostly-specified | share error (pp, 905) | 32.4 | 32.4 | −0.0 [−0.1, +0.1] |

The category yield is used for 209 products. Its bounds are skipped for 2 of them (24 before #189, when pork and beef could not
lose water).

#189 alone already reduces the error on declared quantities (processed meats 57.8 → 45.3 g, dried 42.6 → 36.1 g): products whose
main ingredient is pork or beef now get nutrient data for it. The gain of this PR is smaller on top of #189 (−6.4 g instead of
−11.3 g on processed meats), but the two add up: 57.8 → 38.9 g on processed meats, 42.6 → 32.8 g on dried products.

Dry-cured meats whose first ingredient is `en:pork` or `en:beef` (4 products in water-loss-processed-meat): 69.2 g of error on main,
59.4 g with #189, 26.1 g with this PR and #189. Without #189, this PR did not change them (70.9 g), as the meat had no water content.

The total quantity of ingredients of dry-cured meats is now close to the target (median 144 g for 150 g), and 150 g matches the
labels (median 153 g of meat for 100 g of dry sausage). The yield target does not need to be changed. The remaining error (108 g of
meat estimated, 146 g declared) comes from the share of meat in the total: 75% estimated, against about 95% on the labels.
Other processed meats (cooked hams, sausages) are not included. Their remaining error also comes from the share of meat (87 g
estimated, 108 g declared), not from water loss.

### Baseline: main before #189, run 2026-12-08

Baseline: main `dc7d14c`. This PR: `bd7fd27`.

| Test set | Metric | main | This PR | Difference |
|---|---|---:|---:|---:|
| water-loss-processed-meat | quantities declared for 100 g of product, mean error per product (g, 114 products) | 57.8 | 46.5 | −11.3 [−14.3, −8.3] |
| water-loss-processed-meat | of which dry-cured meats (55 products), estimated / declared median (g) | 73 / 146 | 103 / 146 | error 71.2 → 47.7 |
| water-loss-dried | quantities declared for 100 g of product (g, 328 products) | 42.6 | 37.6 | −5.0 [−6.4, −3.7] |
| water-loss-processed-meat | declared percents of moisture-loss products, as recipe share (pp, 385) | 18.6 | 18.6 | +0.1 [−0.3, +0.4] |
| water-loss-processed-meat | the same percents, as quantity for 100 g (pp, 385) | 19.0 | 19.7 | +0.7 [+0.3, +1.2] |
| fr-2026-specified | share error (pp, 1284) | 17.9 | 17.9 | −0.0 [−0.0, +0.0] |
| en-2026-specified | share error (pp, 1271) | 16.5 | 16.5 | +0.0 [+0.0, +0.0] |
| fr-2026-mostly-specified | share error (pp, 928) | 29.7 | 29.7 | +0.0 [+0.0, +0.0] |
| en-2026-mostly-specified | share error (pp, 436) | 31.4 | 31.4 | +0.0 [+0.0, +0.0] |
| other-2026-mostly-specified | share error (pp, 905) | 33.3 | 33.2 | −0.2 [−0.4, −0.0] |

Category yield used for 209 products, bounds skipped for 24.

Other categories evaluated (2026-12-08, before #189) and not included:

- jams (110 g): the error on declared fruit quantities gets worse (13.5 → 16.7 g);
- crisps (320 g, from a dry-matter balance): the raw potato quantities become physically consistent, but the agreement with label
  percents gets worse (+7.6 pp). Crisp labels declare the composition of the finished product (79% of potato crisps declare 50-75%
  potato).

Full evaluation, including the evaporation cost sweep and PRs #139/#170/#175: recipe-estimator-metrics
`docs/water-loss-evaluation.md`.
