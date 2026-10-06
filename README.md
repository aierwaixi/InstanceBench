# InstanceBench

InstanceBench is a benchmark for instance-level referring segmentation and
diagnostic evaluation. This repository contains the frozen dataset release,
evaluation protocol, taxonomy documentation, and public evaluation tools.
Private review records, local filesystem paths, access tokens, and model
weights are not included. Bulk source-image collections are not redistributed;
the small preview below contains three representative third-party images for
format illustration.

**Authors:** Yuchen Li, Shaoyang Zhou, Yiran Wang, Ruiyi Deng, Haoyu Wang,
Ziru Wei, Zhen Zhao, and Luping Zhou.

![InstanceBench diagnostic taxonomy](assets/instancebench_taxonomy.png)

**Referential-logic taxonomy.** InstanceBench organizes nine canonical
categories into five evidence families. `G`, `D`, and `A/B` denote the target,
same-class distractors, and anchors; joint constraints, nested anchor resolution,
and exclusion are shown explicitly. The [vector PDF](assets/instancebench_reasoning_taxonomy_v1.pdf)
is byte-identical to the figure used in the paper.

![Representative frozen test samples](assets/instancebench_test_samples_preview.png)

**Representative frozen test samples.** The red overlays show the released
target masks. The corresponding TCES records, masks, retrieval metadata, and a
reproducible local renderer are under `data/samples/test/`. The source images
shown here remain subject to their upstream COCO/Open Images terms.

## Release contents

| Component | Current status |
|---|---|
| Frozen benchmark version and count ledger | Available |
| Minimal final-TCES manifest and immutable split-ID manifests | Available |
| Complete accepted-target mask archive and checksums | Available |
| Source-image retrieval metadata and downloader | Available |
| Public data schema and artificial examples | Available |
| Evaluation protocol and diagnostic thresholds | Available |
| Paper-aligned taxonomy guide and V2.2 generation prompts | Available |
| Public evaluation tools | Available |

The frozen release is under
`data/releases/instancebench_final_v1_1_20260925/`. Files under `data/examples/`
remain artificial schema examples and are not benchmark samples.
Three verbatim test-set examples with their target masks and retrieval records
are provided under `data/samples/test/`.

The primary file is `tces.jsonl`: one accepted TCES per line containing its
image reference, final target-mask path, and all retained expression texts. Core
expressions are marked with `core: true`; no join across target and expression
tables is required.

## Frozen benchmark ledger

The frozen benchmark version is `instancebench_final_v1_1_20260925`. Its audited
full-release counts are:

- 6,194 unique images and 9,264 target instances / target-centric expression sets (TCESs);
- 18,528 core expressions (two per TCES);
- 25,077 retained human-verified expressions in the dense diagnostic view;
- 221 target categories;
- 2,147 images sourced from the COCO/RefCOCO family and 4,047 from Open Images.

The frozen test split contains 2,000 images, 2,918 TCESs, 5,836 core
expressions, and 7,370 retained expressions. All physical images are assigned to
exactly one split. See the frozen `summary.json` for train and validation counts.

This directory is the frozen public release; the manifests, masks, counts, and
checksums in this snapshot are the authoritative dataset artifacts.

## Repository map

- `DATASET_CARD.md`: scope, construction, provenance, limitations, and release status.
- `docs/DATA_SCHEMA.md`: public manifest definitions and forbidden private fields.
- `docs/TAXONOMY.md`: the five-family, nine-category referential-logic taxonomy.
- `docs/EVALUATION_PROTOCOL.md`: metrics, units, and diagnostic protocol.
- `data/samples/test/`: three verbatim frozen test-set examples with masks and a local preview renderer.
- `configs/evaluation.json`: machine-readable evaluation defaults.
- `scripts/validate_release.py`: schema and count-ledger validation.
- `scripts/download_source_images.py`: reconstruct source images from a sanitized retrieval manifest.
- `scripts/validate_predictions.py`: validate prediction JSONL records and mask paths.
- `scripts/evaluate_masks.py`: compute public core/dense mask metrics and TCES aggregates.
- `prompts/`: the paper's frozen OpenImages V2.2 analysis and generation prompts.

## Quick checks

```bash
python3 scripts/validate_release.py --root .
```

To evaluate binary-PNG predictions after extracting `masks.tar.gz`:

```bash
python3 scripts/validate_predictions.py \
  --release-root data/releases/instancebench_final_v1_1_20260925 \
  --predictions predictions.jsonl \
  --mask-root predictions/
python3 scripts/evaluate_masks.py \
  --release-root data/releases/instancebench_final_v1_1_20260925 \
  --predictions predictions.jsonl \
  --mask-root predictions/ --split test --view core
```

The public evaluator computes mask metrics (mIoU, oIoU, Precision@threshold,
WorstPathIoU, and All@threshold) and test-set All-target-ID. The released
same-class candidate inventory is used only by the evaluator and is never
provided to the evaluated model.

Source images can be reconstructed without redistributing third-party assets:

```bash
python3 scripts/download_source_images.py \
  --manifest data/releases/instancebench_final_v1_1_20260925/retrieval_manifest.jsonl \
  --output data/releases/instancebench_final_v1_1_20260925

tar -xzf data/releases/instancebench_final_v1_1_20260925/masks.tar.gz \
  -C data/releases/instancebench_final_v1_1_20260925
tar -xzf data/releases/instancebench_final_v1_1_20260925/candidate_masks.tar.gz \
  -C data/releases/instancebench_final_v1_1_20260925
```

## Access

The canonical public repository for this release is:
https://github.com/aierwaixi/InstanceBench

Version `v1` corresponds to frozen benchmark package
`instancebench_final_v1_1_20260925`.

## Licenses

- Source code is licensed under the MIT License; see `LICENSE-CODE`.
- Newly authored InstanceBench annotations, expression text, taxonomy,
  documentation, and release metadata are licensed under CC BY 4.0; see
  `LICENSE-ANNOTATIONS`.
- Third-party source images and upstream annotations are not relicensed by this
  repository and remain governed by their original COCO, RefCOCO-family, and
  Open Images terms. Source images are not redistributed here.
