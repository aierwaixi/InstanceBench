# Test-set sample records

This directory contains three verbatim records from the frozen
`instancebench_final_v1_1_20260925` test split. The examples are convenience
records of the public data format, not an additional split or a different
annotation version. The first example is a COCO-RefCOCO test record; the other
two are strict `ge4` Open Images records.

## Included samples

| TCES ID | Core logic pair | Source image |
|---|---|---|
| `overlap_0000291` | minimal + paraphrase + same-target variant | COCO-RefCOCO test |
| `openimages_test_07462a0005636821_04dr76w_56bd102a_ge4_grape_replacement` | multi-anchor relation + visual evidence | Open Images test |
| `openimages_test_cf33c6e7fae855e2_015p6_c932bc90_ge4_grape_replacement` | visual evidence + negation/exclusion | Open Images test |

`tces_samples.jsonl` contains the exact released TCES records, including the
original expressions, categories, test membership, source annotation IDs, and
mask paths. The three PNGs in `masks/` are the corresponding target masks copied
from the frozen mask archive with those mask paths preserved.

Source images are not redistributed. Use the matching records in
`retrieval_manifest.jsonl` with `scripts/download_source_images.py` from the
repository root to obtain the upstream images under their original terms.

To render a local visual preview with the target masks overlaid, run:

```bash
python3 scripts/download_source_images.py \
  --manifest data/samples/test/retrieval_manifest.jsonl \
  --output /tmp/instancebench-sources
python3 scripts/visualize_test_samples.py \
  --sample-dir data/samples/test \
  --source-dir /tmp/instancebench-sources \
  --output /tmp/instancebench_test_samples.png
```

The rendered preview is also shown on the repository homepage under
`assets/instancebench_test_samples_preview.png`. The source images remain
subject to their upstream COCO/Open Images terms and are not included as a
bulk image collection.
