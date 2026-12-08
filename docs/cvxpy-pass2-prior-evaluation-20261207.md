# CVXPY Pass 2: degenerate solutions, Pass 1 prior term and fallback (evaluation 2026-12-07)

## Problem

Pass 2 of the CVXPY estimator minimises the weighted squared nutrient error (plus an evaporation cost), with no term keeping
the solution close to the Pass 1 solution (power-law prior + constraints). When ingredients have similar nutrient profiles,
the nutrients do not identify the recipe and the solver returns extreme solutions: mixed berries 25/25/20/15/15 → 100/0/0/0/0,
red/yellow lentils 50/50 → 100/0, ratatouille 25/25/21/13... → 82.6 then seven ingredients pinned at 2.25 (ordering constraints tight).

## Detector (evaluated, then removed)

The detector compared the two solutions on the top level recipe shares and rejected Pass 2 (keeping the Pass 1 solution, with
the reason in `recipe_estimator.pass2_rejected_reason`) when:

- `pass2_removed_ingredient`: a top level ingredient with at least 5% in Pass 1 gets less than 0.1% in Pass 2 (a listed ingredient
  cannot be absent from the recipe);
- `pass2_weak_nutrient_gain`: Pass 2 moves the top level shares by at least 40 pp in total (sum of absolute differences) but
  reduces the nutrient variance by less than 50% (large move, weakly supported by the nutrients).

It was implemented and evaluated, but not kept (see the decision at the end): the pass 1 prior term gives better
results, and the fallback makes them worse when combined with it.

### Signals tried

Signals were computed for all products where Pass 2 is used (diagnostics run `cvxpy_fallback_diag_20261207`, identical results to
`cvxpy_20261207`), and detectors simulated by replacing the Pass 2 error with the Pass 1 error (`cvxpy_pass1_20261207`) when they fire:

| Signal (fallback when...) | Mean change of the error per product, average of the 5 test sets (pp) | Comment |
|---|---|---|
| ≥ 1 new tight ordering constraint in Pass 2 (ingredient = previous one) | worse on fr-mostly (+1.6) | ties found by Pass 2 are more often right than wrong: rejected |
| ≥ 2 leaf ingredients (≥ 1% in Pass 1) driven to < 0.1% | −0.39 | helps mostly on fr-mostly-specified |
| top level ingredient ≥ 5% in Pass 1 driven to < 0.1% | −0.72 | negative on all 5 sets |
| move ≥ 40 pp and nutrient variance gain < 50% | −0.54 | negative on all 5 sets |
| relative nutrient variance gain alone (≤ 0.5 … 0.95) | −0.2 … −0.5 | inconsistent across sets |
| **top level ingredient removed OR (move ≥ 40 pp and gain < 50%)** | **−0.89** | **negative on all 5 sets, chosen** |

A per-pair nutrient similarity signal was not needed: the "removed ingredient" and "weak nutrient gain" signals are its consequences
and are more directly explainable. Thresholds were chosen on the same test sets (in-sample), with coarse values; the chosen rule is
negative on each of the 5 sets.

## Results

Error per product = sum over declared percents (recipe share basis) of |estimated − declared|, in pp. Paired differences on the same
products, 95% bootstrap CI (scripts/summary_table.py). `cvxpy_prior<w>_20261207` = Pass 2 with a Pass 1 prior term of weight w
(alternative fix tested in another session).

| Test set | Model | Mean error per product (pp) [95% CI] | Median | P90 | Diff. vs current CVXPY (pp) [95% CI] | Diff. vs Pass 1 (pp) [95% CI] |
|---|---|---|---|---|---|---|
| fr-2026-specified | CVXPY (current) | 20.0 [19.0, 21.1] | 15.2 | 43.5 | (baseline) | -0.2 [-1.0, +0.6] |
| fr-2026-specified | CVXPY Pass 1 | 20.2 [19.3, 21.2] | 17.0 | 41.4 | +0.2 [-0.6, +1.1] | (baseline) |
| fr-2026-specified | **CVXPY fallback** | 19.6 [18.6, 20.6] | 15.1 | 40.8 | -0.4 [-0.9, +0.0] | -0.6 [-1.3, +0.1] |
| fr-2026-specified | CVXPY prior 0.01 | 18.3 [17.3, 19.2] | 14.1 | 40.3 | -1.7 [-2.2, -1.3] | -2.0 [-2.6, -1.3] |
| fr-2026-specified | CVXPY prior 0.1 | 17.9 [17.0, 18.8] | 13.9 | 39.2 | -2.1 [-2.8, -1.5] | -2.4 [-2.8, -1.9] |
| fr-2026-specified | CVXPY prior 1 | 18.6 [17.7, 19.5] | 14.9 | 38.9 | -1.5 [-2.3, -0.6] | -1.7 [-2.0, -1.4] |
| en-2026-specified | CVXPY (current) | 17.9 [17.0, 18.8] | 13.2 | 39.2 | (baseline) | +0.4 [-0.3, +1.0] |
| en-2026-specified | CVXPY Pass 1 | 17.5 [16.7, 18.3] | 13.5 | 38.2 | -0.4 [-1.0, +0.3] | (baseline) |
| en-2026-specified | **CVXPY fallback** | 17.4 [16.5, 18.3] | 12.9 | 37.7 | -0.5 [-0.7, -0.2] | -0.1 [-0.7, +0.5] |
| en-2026-specified | CVXPY prior 0.01 | 17.0 [16.1, 17.8] | 12.3 | 38.1 | -0.9 [-1.2, -0.7] | -0.6 [-1.1, -0.0] |
| en-2026-specified | CVXPY prior 0.1 | 16.4 [15.5, 17.3] | 11.6 | 37.4 | -1.5 [-1.9, -1.1] | -1.2 [-1.6, -0.7] |
| en-2026-specified | CVXPY prior 1 | 16.5 [15.7, 17.3] | 12.1 | 37.1 | -1.4 [-2.0, -0.9] | -1.0 [-1.3, -0.8] |
| fr-2026-mostly-specified | CVXPY (current) | 32.0 [30.3, 33.6] | 29.0 | 64.8 | (baseline) | -1.7 [-3.3, -0.2] |
| fr-2026-mostly-specified | CVXPY Pass 1 | 33.7 [32.2, 35.2] | 33.0 | 63.1 | +1.7 [+0.2, +3.3] | (baseline) |
| fr-2026-mostly-specified | **CVXPY fallback** | 31.1 [29.6, 32.6] | 28.4 | 62.2 | -0.9 [-1.9, +0.0] | -2.6 [-3.9, -1.4] |
| fr-2026-mostly-specified | CVXPY prior 0.01 | 30.1 [28.7, 31.7] | 26.9 | 61.2 | -1.8 [-2.6, -1.0] | -3.6 [-4.8, -2.3] |
| fr-2026-mostly-specified | CVXPY prior 0.1 | 29.9 [28.5, 31.5] | 27.6 | 59.9 | -2.1 [-3.2, -0.8] | -3.8 [-4.7, -2.8] |
| fr-2026-mostly-specified | CVXPY prior 1 | 30.9 [29.5, 32.3] | 27.9 | 60.4 | -1.1 [-2.5, +0.3] | -2.8 [-3.4, -2.2] |
| en-2026-mostly-specified | CVXPY (current) | 32.8 [30.5, 35.1] | 30.6 | 61.5 | (baseline) | -2.7 [-4.9, -0.5] |
| en-2026-mostly-specified | CVXPY Pass 1 | 35.5 [33.5, 37.4] | 36.3 | 63.0 | +2.7 [+0.6, +4.9] | (baseline) |
| en-2026-mostly-specified | **CVXPY fallback** | 31.8 [29.7, 33.9] | 30.9 | 60.0 | -1.0 [-2.2, +0.2] | -3.7 [-5.5, -1.9] |
| en-2026-mostly-specified | CVXPY prior 0.01 | 31.7 [29.6, 33.8] | 30.1 | 58.7 | -1.1 [-2.1, -0.1] | -3.8 [-5.6, -1.9] |
| en-2026-mostly-specified | CVXPY prior 0.1 | 32.0 [30.0, 34.0] | 31.1 | 58.8 | -0.9 [-2.2, +0.5] | -3.5 [-5.1, -2.1] |
| en-2026-mostly-specified | CVXPY prior 1 | 32.8 [30.9, 34.7] | 32.8 | 59.0 | -0.0 [-1.8, +1.8] | -2.7 [-3.6, -1.8] |
| other-2026-mostly-specified | CVXPY (current) | 35.5 [33.8, 37.3] | 30.0 | 74.2 | (baseline) | -1.8 [-3.5, -0.2] |
| other-2026-mostly-specified | CVXPY Pass 1 | 37.3 [35.7, 38.9] | 34.5 | 69.7 | +1.8 [+0.3, +3.4] | (baseline) |
| other-2026-mostly-specified | **CVXPY fallback** | 33.9 [32.2, 35.6] | 28.4 | 70.6 | -1.6 [-2.3, -0.9] | -3.4 [-4.9, -2.0] |
| other-2026-mostly-specified | CVXPY prior 0.01 | 33.7 [32.0, 35.4] | 29.5 | 69.7 | -1.8 [-2.6, -1.0] | -3.6 [-5.0, -2.4] |
| other-2026-mostly-specified | CVXPY prior 0.1 | 33.5 [31.9, 35.1] | 29.2 | 68.1 | -1.9 [-3.0, -0.9] | -3.8 [-4.8, -2.7] |
| other-2026-mostly-specified | CVXPY prior 1 | 34.5 [32.9, 36.0] | 31.8 | 67.3 | -1.0 [-2.3, +0.4] | -2.9 [-3.5, -2.2] |

### When the fallback fires (cvxpy_fallback_20261207 vs cvxpy_20261207)

| Test set | Products | Pass 2 solution used by current CVXPY | Fallback fires | removed_ingredient | weak_nutrient_gain | Better vs current (>0.5 pp) | Worse vs current | Mean change on fired products (pp) | Fired products identical to Pass 1 |
|---|---|---|---|---|---|---|---|---|---|
| fr-2026-specified | 1284 | 805 | 105 | 79 | 26 | 54 | 51 | -5.0 | 105 |
| en-2026-specified | 1271 | 642 | 62 | 48 | 14 | 40 | 21 | -9.6 | 62 |
| fr-2026-mostly-specified | 928 | 670 | 153 | 107 | 46 | 83 | 68 | -5.5 | 153 |
| en-2026-mostly-specified | 436 | 264 | 70 | 54 | 16 | 32 | 35 | -6.1 | 70 |
| other-2026-mostly-specified | 905 | 596 | 108 | 81 | 27 | 73 | 33 | -13.3 | 108 |

Examples from the task (error per product in pp: Pass 1 / current CVXPY / fallback / prior 0.1):

- fixed, all by `pass2_removed_ingredient`: mixed berries 3564700683460 (73 / 150 / 73 / 84), 3596710276097 (65 / 142 / 65 / 71),
  3596710468669 (62 / 125 / 62 / 67), broccoli/cauliflower/romanesco 3560070463428 (69 / 132 / 69 / 68), 3184032846342
  (49 / 122 / 49 / 54), 3270160680481 (47 / 110 / 47 / 53), red/yellow lentils 3760278861853 (53 / 100 / 53 / 58),
  EN 5055540028842 (78 / 150 / 78 / 83), 5056215600820 (73 / 155 / 73 / 125), mixed nuts 4088600272689 (78 / 99 / 78 / 80);
- not fixed: muesli 3111900350359 (11 / 100 / 100 / 81) and 3548870420155 (37 / 103 / 103 / 58), where only sub-ingredients are
  zeroed and the nutrient variance gain is ~100%; ratatouille 3083680973939 (73 / 177 / 177 / 71), nutrient variance gain 98%:
  the nutrients strongly favour the wrong solution (likely ingredient nutrient data issue, e.g. fried aubergine). The prior term
  fixes the ratatouille and partly the muesli.

### Fallback on top of the prior term

Replacing `cvxpy_prior0.1_20261207` by Pass 1 for the products where the fallback fires makes the error worse
(+0.31, −0.09, +0.51, +0.45, −0.06 pp on fr-specified, en-specified, fr-mostly, en-mostly, other-mostly): with the prior term,
the same products get a better compromise than the Pass 1 solution. (Approximation: the detector signals were computed on the Pass 2
solution without prior.)

## Recommendation

- The fallback is a safe improvement over current CVXPY (−0.4 to −1.6 pp, better on all 5 sets, significant on en-specified and
  other-mostly) and keeps the gain of Pass 2 on almost complete recipes, but it is a binary choice that throws away the nutrient
  information for the flagged products (about half of the fired products get worse).
- The Pass 1 prior term (weight 0.1; 0.03 was chosen later, see below) is better on every test set (−0.9 to −2.1 pp vs current, −1.2 to −3.8 pp vs Pass 1) and
  adding the fallback on top of it does not help. **Prefer the prior term**; do not enable the fallback together with it.
- The comparison signals remain useful as an estimation warning: `pass2_removed_ingredient` (a listed ingredient estimated at ~0)
  could be reported without falling back, after re-checking it on the prior-term solution.

## Prior weight tuning and decision

Pass 2 with the pass 1 prior term `prior_weighting × Σ (quantity − pass 1 quantity)²` and the cap of the percent unknown
(ingredients without nutrients that have a maximum quantity in ingredient_limits.py count at most for that maximum when deciding
whether to run pass 2). Mean error per product (pp); 0.01 and 1 were run without the cap and the vitamin/mineral limits.

The cap only matters when the maximum quantity constraint was skipped because it was infeasible, since the percent unknown is
computed on the pass 1 solution, which respects the maximums otherwise. On en-2026-specified and en-2026-mostly-specified it changes
3 products out of 1973 (flavoured olive oils, where the oil can't exceed the fat of the product), each improved by about 20 pp.
The differences in the number of products using pass 2 between `cvxpy_prior0.1_20261207` and `cvxpy_prior0.1_cap_20261207` mostly
come from the vitamin and mineral maximum quantities added at the same time.

| Weight | fr-2026-specified | en-2026-specified | fr-2026-mostly | en-2026-mostly | other-2026-mostly |
|---|---|---|---|---|---|
| current (no prior) | 20.0 | 17.9 | 32.0 | 32.8 | 35.5 |
| Pass 1 only | 20.2 | 17.5 | 33.7 | 35.5 | 37.3 |
| 0.01 | 18.3 | 17.0 | 30.1 | 31.7 | 33.7 |
| **0.03 + cap** | 17.9 | 16.5 | 29.7 | 31.4 | 33.3 |
| 0.1 + cap | 17.8 | 16.3 | 29.9 | 31.6 | 33.5 |
| 0.3 + cap | 18.0 | 16.2 | 30.3 | 32.0 | 33.8 |
| 1 | 18.6 | 16.5 | 30.9 | 32.8 | 34.5 |

Paired differences vs 0.1 + cap: 0.03 + cap +0.1, +0.2, −0.2, −0.2, −0.1 pp (tie on average); 0.3 + cap +0.2, −0.1, +0.4, +0.4,
+0.3 pp. 0.1 + cap vs current: −2.2, −1.6, −2.1, −1.2, −2.0 pp.

0.03 + cap vs current: −2.1 [−2.6, −1.5], −1.3 [−1.7, −1.0], −2.3 [−3.3, −1.4], −1.4 [−2.6, −0.1], −2.2 [−3.1, −1.2] pp.

### EFSA RPC test set

`recipe-estimator-metrics/test-sets/input/efsa-rpc-commercial`: 1,634 commercial recipes from the EFSA RPC model 2, with nutrients
computed from each recipe with the estimator's CIQUAL 2025 profiles ("oracle" nutrients), and a variant with each nutrient
multiplied by U(0.9, 1.1). The nutrients match the ingredients, so pure nutrient fitting is favoured, unlike on real labels. Mean
error per product (pp), 1,609 products scored, CIQUAL 2025 ingredient profiles for all runs:

| Weight | Exact nutrients | ±10 % nutrients | Mean of the 5 real-label sets |
|---|---:|---:|---:|
| current (no prior) | 14.8 | 20.8 | 27.6 |
| 0.01 | 19.3 | 21.7 | 26.2 (no cap) |
| **0.03** | 21.3 | 22.9 | 25.8 |
| 0.1 | 23.6 | 24.5 | 25.8 |

Any prior weight makes the EFSA results worse, more so with a stronger prior. With ±10 % noise, 0.03 is 2.1 pp worse than no
prior, and 0.1 is 3.7 pp worse.

Decision: PRIOR_WEIGHTING = 0.03 (API option `prior_weighting` to override it) with the cap of the percent unknown and the vitamin
and mineral maximum quantities. 0.03 ties 0.1 on the real-label sets and does less harm on the EFSA set. The fallback is removed:
it mostly gives worse results with the prior term, and would only add complexity.

A single fixed weight can't be best both for nutrients that closely match the ingredients and for real labels. A weight that
depends on how well pass 2 fits the nutrients was not tried.
