# InstanceBench Dataset Release

Release version: `instancebench_final_v1_1_20260925`

This is the frozen InstanceBench dataset release. It contains 6,194 unique
images, 9,264 accepted target-centric
expression sets (TCESs), 18,528 core expressions, and 25,077 retained
expressions. Source images are not redistributed.

## Contents

- `tces.jsonl`: one final record per TCES, with its image reference, target mask,
  and all retained expressions; `core` marks the two leaderboard expressions.
- `retrieval_manifest.jsonl`: upstream image URLs, relative paths, and checksums.
- `splits/`: immutable TCES-ID manifests under the exclusive image-level split policy.
- `masks.tar.gz`: 9,264 target masks using paths referenced by `tces.jsonl`.
- `identity/candidate_inventory.jsonl` and `candidate_masks.tar.gz`: evaluator-side
  same-class candidate annotations for reproducible test-set All-target-ID.
- `summary.json`, `public_release_audit.json`, `checksums.sha256`: frozen metadata.

## Reconstruction

From the repository root:

```bash
python3 scripts/download_source_images.py \
  --manifest data/releases/instancebench_final_v1_1_20260925/retrieval_manifest.jsonl \
  --output data/releases/instancebench_final_v1_1_20260925

tar -xzf data/releases/instancebench_final_v1_1_20260925/masks.tar.gz \
  -C data/releases/instancebench_final_v1_1_20260925
tar -xzf data/releases/instancebench_final_v1_1_20260925/candidate_masks.tar.gz \
  -C data/releases/instancebench_final_v1_1_20260925
```

The original upstream terms continue to apply to source images and annotations.
See `THIRD_PARTY_NOTICES.md` and the per-image `license_url` fields.
