# Category yield for dry-cured meats (evaluation 2026-12-08)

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

recipe-estimator-metrics, declared percents and declared quantities hidden. Paired difference against main (`dc7d14c`) with a
95% bootstrap CI.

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

Water loss can only apply to ingredients with a CIQUAL water content. `en:pork` and `en:beef` have no CIQUAL code, so the
17 processed meats whose first ingredient is one of them are unchanged (error 78.9 → 77.3 g). Other processed meats (cooked hams,
sausages) are not included. Their remaining error comes from the share of meat (75 g estimated, 108 g declared), not from water loss.

Other categories evaluated and not included:

- jams (110 g): the error on declared fruit quantities gets worse (13.5 → 16.7 g);
- crisps (320 g, from a dry-matter balance): the raw potato quantities become physically consistent, but the agreement with label
  percents gets worse (+7.6 pp). Crisp labels declare the composition of the finished product (79% of potato crisps declare 50-75%
  potato).

Full evaluation, including the evaporation cost sweep and PRs #139/#170/#175: recipe-estimator-metrics
`docs/water-loss-evaluation.md`.
