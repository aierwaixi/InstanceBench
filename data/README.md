# Data Directory

`releases/instancebench_final_v1_1_20260925/` contains the frozen sanitized
benchmark release. `examples/` contains artificial records used only to validate
the schema; they are not benchmark samples and must not be used for scoring.

The primary dataset file is `tces.jsonl`: one final accepted TCES per line with
its image reference, target mask path, and all retained expressions. This avoids
cross-file joins and excludes internal annotation workflow fields.

Raw source images are not committed. The retrieval manifest maps stable public
source identifiers to upstream URLs and terms/license metadata. Accepted target
masks are distributed as a checksummed archive.

Reconstruct source assets with:

```bash
python3 scripts/download_source_images.py \
  --manifest data/releases/instancebench_final_v1_1_20260925/retrieval_manifest.jsonl \
  --output data/releases/instancebench_final_v1_1_20260925

tar -xzf data/releases/instancebench_final_v1_1_20260925/masks.tar.gz \
  -C data/releases/instancebench_final_v1_1_20260925
```
