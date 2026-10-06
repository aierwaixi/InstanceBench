# Evaluation Protocol

## Evaluation views and units

A **target-centric expression set (TCES)** fixes one image and one ground-truth
target mask while associating multiple valid expressions with that same target.
Within `tces.jsonl`, the core view contains the two expressions marked
`core: true`: one minimal expression and one same-target variant per TCES. All
entries in the `expressions` list form the retained dense view, including
optional variants and paraphrases for the corresponding diagnostic analyses.
The two views must never be merged into an unlabeled denominator.

The frozen test membership contains 2,000 unique images, 2,918 complete TCESs,
5,836 core expressions, and 7,370 retained dense-view expressions.

## Mask and whole-TCES accuracy

For expression `k` in TCES `t`, let `q[t,k]` be the IoU between its predicted
mask and the fixed target mask.

- **mIoU**: macro-average of per-expression IoU.
- **oIoU**: intersection and union accumulated over the stated evaluation set.
- **Precision@tau**: fraction of expressions with `q[t,k] >= tau`.
- **WorstPathIoU**: mean over TCESs of the minimum `q[t,k]` within each TCES.
- **All@tau**: fraction of TCESs for which every evaluated expression satisfies
  `q[t,k] >= tau`.

The paper uses `tau` in `{0.5, 0.7, 0.8, 0.9}` and reports expression-level
mIoU, TCES-level All@0.7, and All-target-ID as the three headline metrics.
Missing or invalid predictions receive zero IoU and unresolved identity.

## Target-identity assignment

For a predicted binary mask `P` and an annotated same-category instance mask
`G_i`, the assignment score is:

`s(P, G_i) = |P intersection G_i| / sqrt(|P| * |G_i|)`.

Let `s1` and `s2` be the largest and second-largest candidate scores. The best
match is accepted only when `s1 >= 0.10` and `s1 - s2 >= 0.05`; otherwise the
identity is unresolved. Assignment to the TCES target gives `A[t,k] = 1`;
assignment to another instance or an unresolved result gives `A[t,k] = 0`.
Candidate masks are evaluator-only inputs and are never provided to the model.

Identity metrics are restricted to TCESs with a complete same-class candidate
inventory, and every report must give the eligible expression and TCES counts.

## Correct identity preservation and failure localization

- **All-target-ID**: fraction of identity-eligible TCESs for which every
  evaluated expression is assigned to the annotated target.
- **IDRet**: probability that a companion expression is assigned to the target,
  conditioned on correct target assignment for the minimal expression.
- **TM@tau**: probability that the companion has correct target assignment and
  IoU at least `tau`, conditioned on the same conditions for the minimal expression.
- **Conditional mask IoU**: overlap between the minimal and companion predictions,
  computed only when both are assigned to the annotated target.

At threshold `tau`, failures are partitioned into identity errors (`A[t,k] = 0`)
and correct-ID/poor-mask errors (`A[t,k] = 1`). Confirmed switches to another
same-category instance are a strict subset of identity errors.

## Stochastic inference

Result packages for stochastic systems must record model/checkpoint identity,
run identifiers, seeds, number of runs, preprocessing, and aggregation rule.
The paper averages three full-test runs for X2SAM and X-SAM on the main
leaderboard; their dense identity, matched-logic, and intervention analyses use
the pre-specified seed-0 run. All other reported checkpoints are deterministic
in the paper setup. Model-result packages are not included in the current frozen
dataset snapshot.

## Public evaluator

The release includes `scripts/validate_predictions.py` and
`scripts/evaluate_masks.py`. They validate prediction records and compute the
public mask metrics for either the core or dense view on any frozen split.
Predictions use the schema in `docs/DATA_SCHEMA.md`; the evaluator accepts
binary PNG masks referenced relative to `--mask-root`. Missing predictions are
assigned zero IoU, as specified above. On the test split, the evaluator also
computes All-target-ID from the released same-class candidate inventory using
the score and margin thresholds defined above. Candidate masks are evaluator
inputs only and are never provided to the model.
