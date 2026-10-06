# Final TCES Data Schema

The frozen release is under
`data/releases/instancebench_final_v1_1_20260925/`. Its primary dataset file is a
single UTF-8 JSON Lines manifest, `tces.jsonl`, with one final accepted
target-centric expression set (TCES) per line. Source images are referenced, not
redistributed.

## `tces.jsonl`

Each record contains exactly five top-level fields:

- `tces_id`: stable identifier for the fixed target and its expressions.
- `split_memberships`: the record's single benchmark split, represented as a
  one-element list for schema compatibility.
- `image`: `image_uid` plus the source-image path reconstructed by the downloader.
- `target`: final category, stable source annotation ID, and extracted target-mask path.
- `expressions`: all retained expressions for this target.

Each expression contains only:

- `expression_id`: stable prediction/evaluation key.
- `text`: final human-verified referring expression.
- `role`: `minimal`, `same_target_variant`, or `paraphrase`.
- `canonical_category`: one of the nine paper taxonomy categories.
- `core`: `true` for the two leaderboard expressions and `false` for optional
  dense diagnostic expressions.

The release deliberately omits reviewer identities, timestamps, review
decisions, generated drafts, manual/source-type flags, raw generation subtypes,
duplicated target/image fields, and intermediate workflow metadata.

## `retrieval_manifest.jsonl`

One record per unique source image provides `image_uid`, source dataset/split and
image identifiers, safe relative path, upstream download URL, byte size, SHA-256
digest, and upstream terms/license-information URL. The downloader rejects
absolute paths and parent-directory traversal.

## Splits and masks

Each `splits/{train,validation,test}/tces_ids.txt` freezes the mutually exclusive
TCES membership of that split. `masks.tar.gz` contains exactly one PNG target mask per
TCES using the paths in `tces.jsonl`. `checksums.sha256` covers every released
file except itself.

`identity/candidate_inventory.jsonl` contains the evaluator-side same-class
instance inventory for the test set. COCO candidates retain source polygons;
OpenImages candidate masks are stored under `identity_masks/` after extracting
`candidate_masks.tar.gz`. These annotations are evaluation inputs only and are
not model inputs.

## Prediction format

One prediction record contains `benchmark_version`, `model_id`, `expression_id`,
a relative mask reference, `run_id`, and `seed` when inference is stochastic.
Predictions are not part of the current frozen dataset snapshot.
