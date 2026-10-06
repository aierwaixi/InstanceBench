# Dataset Card for InstanceBench

## Summary

InstanceBench is a benchmark for evaluating whether referring segmentation
models identify the intended object instance, particularly when multiple
same-class candidates occur in an image. It provides a two-expression core
evaluation view and a denser diagnostic view designed to expose distinct linguistic and
visual failure modes.

This document describes frozen version `instancebench_final_v1_1_20260925`. The
repository contains a minimal final-TCES manifest, immutable split-ID manifests,
accepted-target masks, checksums, and source-image retrieval metadata.

## Evaluation units

- **Image**: one source image referenced by a stable public source identifier.
- **Target**: the intended object instance and its source annotation identifier.
- **Expression**: a referring expression associated with one target and a
  diagnostic family/role.
- **Target-centric expression set (TCES)**: one image, one fixed ground-truth
  instance mask, and a set of valid expressions that all refer to that mask.

Counts are never inferred interchangeably across these units. Results must state
whether they aggregate over expressions, targets, images, or TCES groups.

## Frozen statistics

| Item | Count |
|---|---:|
| Images | 6,194 |
| Target instances / TCESs | 9,264 |
| Core expressions | 18,528 |
| Retained human-verified expressions | 25,077 |
| Categories | 221 |
| COCO/RefCOCO-family images | 2,147 |
| Open Images images | 4,047 |

The frozen test split contains 2,000 images, 2,918 targets/TCESs,
5,836 core expressions, and 7,370 retained expressions.

The taxonomy contains five evidence families and nine canonical categories:
target-centric visual evidence; ordinal, extremal, relative, and subgroup-based
same-class selection; single-anchor relation; multi-anchor relation; nested
grounding; and negation/exclusion. The dense view records minimal,
same-target-variant, and paraphrase roles.

## Construction and quality control

Candidate targets are derived from source instance annotations under a primary
GE4 criterion requiring at least four instances of the target category. For the
OpenImages portion, GPT-5.5 proposes feasible logics and expressions in a frozen
two-stage V2.2 pipeline separated by deterministic quota-aware assignment.
Every proposal then undergoes serial two-pass human verification for mask
quality, referential correctness, uniqueness, naturalness, logic necessity, and
taxonomy assignment. The public package contains final accepted TCESs only;
rejected proposals and intermediate review decisions are not released. Internal
reviewer identities, bundle
metadata, timestamps, machine-local paths, and configuration tokens are not
public dataset fields.

The frozen internal release audit passed before public export. The public export
contains accepted examples only and records its own count, reference-integrity,
split-manifest, mask-archive, checksum, and privacy checks.

## Source data and access

The benchmark references images and annotations from the COCO/RefCOCO family
and Open Images. This artifact does not redistribute source images. The release
provides stable source identifiers and retrieval metadata so users
can obtain source assets under their original terms with
`scripts/download_source_images.py`. The retrieval manifest retains an upstream
terms/license-information URL for each source image. No single blanket license
is asserted here for third-party images.

The license for newly authored benchmark annotations and code is documented in
the repository license files and applies separately from all upstream asset
terms.

## Splits and leakage controls

The public release includes immutable TCES split manifests, stable source image
and annotation identifiers, target-mask paths, and checksums. The
frozen test assignment is preserved and cross-source perceptual duplicates are
removed. Each physical image is assigned to exactly one benchmark split;
validation takes priority when resolving train--validation source overlap. Split
ID files record the resulting mutually exclusive TCES memberships.

No training claim should be made from the test manifests. Any matched training
or validation subsets must be versioned and checked for image-level overlap with
the frozen test set.

## Intended uses

- Compare referring segmentation systems under a fixed evaluation protocol.
- Diagnose instance confusion among same-class objects.
- Analyze robustness across linguistic families and expression variants.
- Study target retention and whole-set reliability within target-centric expression sets.

## Out-of-scope uses

- Training on the hidden/frozen test annotations.
- Treating benchmark scores as a general measure of visual-language ability.
- Reconstructing reviewer identities or internal annotation workflow metadata.
- Ignoring the original licenses and terms of upstream source images.

## Known limitations

- Source-domain composition is not uniform and can confound aggregate results.
- Category and diagnostic-family frequencies are long-tailed.
- Source annotation quality bounds the accuracy of masks and instance sets.
- Template- or model-assisted candidate generation may introduce stylistic cues.
- English expressions do not establish multilingual generalization.
- Set-level diagnostics apply only where required same-class candidates and
  masks are available.

## Release status

The frozen dataset package is available in this public `v1` snapshot, focused
on the final dataset and its data-centric reconstruction and validation
materials.
