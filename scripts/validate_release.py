#!/usr/bin/env python3
"""Validate the minimal final-TCES public release."""

from __future__ import annotations

import argparse
import hashlib
import json
import tarfile
from collections import Counter
from pathlib import Path
from typing import Any, Iterable


VERSION = "instancebench_final_v1_1_20260925"
EXPECTED_COUNTS = {
    "images": 6194,
    "targets": 9264,
    "main_expressions": 18528,
    "dense_expressions": 25077,
}
EXPECTED_TEST = {
    "images": 2000,
    "targets": 2918,
    "main_expressions": 5836,
    "dense_expressions": 7370,
}
EXPECTED_SPLIT_TCES = {"train": 4896, "validation": 1450, "test": 2918}
EXPECTED_IDENTITY_ELIGIBLE_TEST_TCES = 2867
EXPECTED_CANDIDATE_MASKS = 8920
EXPECTED_CANONICAL_CATEGORIES = {
    "target_centric_visual_evidence",
    "same_class_selection/ordinal",
    "same_class_selection/extremal",
    "same_class_selection/relative_selection",
    "same_class_selection/subgroup_based",
    "single_anchor_relation",
    "multi_anchor_composition/multi_anchor_relation",
    "multi_anchor_composition/nested_grounding",
    "negation_or_exclusion",
}
EXPECTED_PAPER_ASSETS = {
    "assets/instancebench_reasoning_taxonomy_v1.pdf":
        "694bf1fd2b27c14ec168f9491b1ef742892017ea5b63dc5afea41d748dd1a93d",
    "prompts/openimages_v2_2_analysis_prompt.txt":
        "de6e481710d2695ff91361629bd17bfb91c8eaf1718f0b6a9c725443ef2b9860",
    "prompts/openimages_v2_2_generation_prompt.txt":
        "1419cf4501137e1a14579cbc92239d4524b98c0cfa49e3d8cff2430455838eba",
}

TCES_KEYS = {"tces_id", "split_memberships", "image", "target", "expressions"}
IMAGE_KEYS = {"image_uid", "path"}
TARGET_KEYS = {"category", "source_annotation_id", "mask_path"}
EXPRESSION_KEYS = {"expression_id", "text", "role", "canonical_category", "core"}
RETRIEVAL_KEYS = {
    "image_uid", "source_dataset", "source_image_id", "source_split",
    "relative_path", "download_url", "sha256", "size_bytes", "license_url",
}
FORBIDDEN_FIELDS = {
    "reviewer", "reviewers", "bundle_name", "review_updated_at", "image_path",
    "image_paths", "gt_mask_path", "batches", "sample_ids", "manual",
    "construction_origin", "review_status", "human_verified",
}
SECRET_FRAGMENTS = ("token", "secret", "password", "api_key")


def iter_keys(value: Any) -> Iterable[str]:
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from iter_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from iter_keys(child)


def read_jsonl(path: Path, errors: list[str]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        handle = path.open("r", encoding="utf-8")
    except OSError as exc:
        errors.append(f"cannot open {path}: {exc}")
        return records
    with handle:
        for line_number, raw in enumerate(handle, start=1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                errors.append(f"{path}:{line_number}: invalid JSON: {exc}")
                continue
            for key in iter_keys(record):
                lowered = key.lower()
                if lowered in FORBIDDEN_FIELDS or any(x in lowered for x in SECRET_FRAGMENTS):
                    errors.append(f"{path}:{line_number}: forbidden field {key!r}")
            records.append(record)
    if not records:
        errors.append(f"{path}: contains no records")
    return records


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_checksums(release: Path, errors: list[str]) -> None:
    checksum_file = release / "checksums.sha256"
    try:
        lines = checksum_file.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        errors.append(f"cannot read checksums: {exc}")
        return
    listed: set[str] = set()
    for line_number, line in enumerate(lines, start=1):
        try:
            expected, relative = line.split("  ", 1)
            path = release / relative
            if Path(relative).is_absolute() or ".." in Path(relative).parts:
                raise ValueError("unsafe path")
            if not path.is_file():
                raise ValueError("file is missing")
            actual = sha256_file(path)
            if actual != expected:
                raise ValueError(f"digest mismatch ({actual})")
            listed.add(relative)
        except ValueError as exc:
            errors.append(f"{checksum_file}:{line_number}: {exc}")
    actual_files = {
        path.relative_to(release).as_posix()
        for path in release.rglob("*")
        if path.is_file() and path.name != "checksums.sha256"
    }
    if listed != actual_files:
        errors.append(
            "checksum inventory differs from release files: "
            f"missing={sorted(actual_files - listed)}, extra={sorted(listed - actual_files)}"
        )


def read_ids(path: Path, errors: list[str]) -> set[str]:
    try:
        values = [line for line in path.read_text(encoding="utf-8").splitlines() if line]
    except OSError as exc:
        errors.append(f"cannot read split manifest {path}: {exc}")
        return set()
    if len(values) != len(set(values)):
        errors.append(f"duplicate IDs in {path}")
    return set(values)


def validate_tces_schema(records: list[dict[str, Any]], path: Path, errors: list[str]) -> None:
    for line_number, record in enumerate(records, start=1):
        if set(record) != TCES_KEYS:
            errors.append(f"{path}:{line_number}: TCES fields differ: {sorted(set(record) ^ TCES_KEYS)}")
            continue
        if set(record["image"]) != IMAGE_KEYS:
            errors.append(f"{path}:{line_number}: image fields differ")
        if set(record["target"]) != TARGET_KEYS:
            errors.append(f"{path}:{line_number}: target fields differ")
        if not record["expressions"]:
            errors.append(f"{path}:{line_number}: TCES contains no expressions")
        for expression in record["expressions"]:
            if set(expression) != EXPRESSION_KEYS:
                errors.append(f"{path}:{line_number}: expression fields differ")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    release = root / "data" / "releases" / VERSION
    errors: list[str] = []

    tces_path = release / "tces.jsonl"
    tces_records = read_jsonl(tces_path, errors)
    retrieval = read_jsonl(release / "retrieval_manifest.jsonl", errors)
    example_tces = read_jsonl(root / "data" / "examples" / "tces.example.jsonl", errors)
    example_retrieval = read_jsonl(
        root / "data" / "examples" / "retrieval_manifest.example.jsonl", errors
    )
    predictions = read_jsonl(root / "data" / "examples" / "predictions.example.jsonl", errors)
    candidate_inventory = read_jsonl(release / "identity" / "candidate_inventory.jsonl", errors)
    validate_tces_schema(tces_records, tces_path, errors)
    validate_tces_schema(example_tces, root / "data" / "examples" / "tces.example.jsonl", errors)
    for line_number, record in enumerate(example_retrieval, start=1):
        if set(record) != RETRIEVAL_KEYS:
            errors.append(f"retrieval_manifest.example.jsonl:{line_number}: fields differ")
    prediction_keys = {
        "benchmark_version", "model_id", "expression_id", "prediction", "run_id", "seed"
    }
    for line_number, record in enumerate(predictions, start=1):
        if set(record) != prediction_keys or set(record.get("prediction", {})) != {"path", "encoding"}:
            errors.append(f"predictions.example.jsonl:{line_number}: fields differ")

    if len(tces_records) != EXPECTED_COUNTS["targets"]:
        errors.append("TCES count differs from the frozen ledger")
    tces_ids = {record.get("tces_id") for record in tces_records}
    if len(tces_ids) != len(tces_records):
        errors.append("tces_id is not unique")
    if any(
        len(record.get("split_memberships", [])) != 1
        or record["split_memberships"][0] not in EXPECTED_SPLIT_TCES
        for record in tces_records
    ):
        errors.append("each TCES must belong to exactly one recognized benchmark split")

    image_uids = {record["image"]["image_uid"] for record in tces_records}
    if len(image_uids) != EXPECTED_COUNTS["images"]:
        errors.append("unique image count differs from the frozen ledger")
    image_splits: dict[str, set[str]] = {}
    for record in tces_records:
        image_splits.setdefault(record["image"]["image_uid"], set()).update(
            record.get("split_memberships", [])
        )
    if any(len(splits) != 1 for splits in image_splits.values()):
        errors.append("a physical image occurs in more than one benchmark split")
    retrieval_uids = {record.get("image_uid") for record in retrieval}
    if retrieval_uids != image_uids:
        errors.append("retrieval manifest image IDs differ from tces.jsonl")
    for line_number, record in enumerate(retrieval, start=1):
        if set(record) != RETRIEVAL_KEYS:
            errors.append(f"retrieval_manifest.jsonl:{line_number}: fields differ")

    expressions = [expression for record in tces_records for expression in record["expressions"]]
    expression_ids = {record["expression_id"] for record in expressions}
    if len(expressions) != EXPECTED_COUNTS["dense_expressions"]:
        errors.append("retained expression count differs from the frozen ledger")
    if len(expression_ids) != len(expressions):
        errors.append("expression_id is not unique")
    core = [record for record in expressions if record["core"]]
    if len(core) != EXPECTED_COUNTS["main_expressions"]:
        errors.append("core expression count differs from the frozen ledger")
    if any(sum(bool(expression["core"]) for expression in record["expressions"]) != 2
           for record in tces_records):
        errors.append("each TCES must contain exactly two core expressions")
    canonical_counts_dense = Counter(record["canonical_category"] for record in expressions)
    canonical_counts_core = Counter(record["canonical_category"] for record in core)
    if set(canonical_counts_dense) != EXPECTED_CANONICAL_CATEGORIES:
        errors.append("dense view does not contain the nine paper categories")

    mask_paths = {record["target"]["mask_path"] for record in tces_records}
    if len(mask_paths) != EXPECTED_COUNTS["targets"]:
        errors.append("target mask path is not unique")
    try:
        with tarfile.open(release / "masks.tar.gz", "r:gz") as archive:
            members = archive.getmembers()
            archived_masks = {member.name for member in members if member.isfile()}
        if archived_masks != mask_paths or len(members) != EXPECTED_COUNTS["targets"]:
            errors.append("mask archive inventory differs from tces.jsonl")
    except (OSError, tarfile.TarError) as exc:
        errors.append(f"invalid mask archive: {exc}")

    for split, expected_count in EXPECTED_SPLIT_TCES.items():
        expected = {
            record["tces_id"] for record in tces_records
            if split in record["split_memberships"]
        }
        actual = read_ids(release / "splits" / split / "tces_ids.txt", errors)
        if actual != expected or len(actual) != expected_count:
            errors.append(f"split TCES IDs differ for {split}")

    test_ids = {
        record["tces_id"] for record in tces_records
        if "test" in record["split_memberships"]
    }
    inventory_ids = {record.get("tces_id") for record in candidate_inventory}
    if inventory_ids != test_ids or len(candidate_inventory) != EXPECTED_TEST["targets"]:
        errors.append("identity candidate inventory differs from the frozen test set")
    identity_eligible = 0
    candidate_mask_paths: set[str] = set()
    for record in candidate_inventory:
        candidates = record.get("candidates", [])
        if record.get("candidate_inventory_status") == "complete_masks" and len(candidates) >= 2:
            identity_eligible += 1
        targets = [candidate for candidate in candidates if candidate.get("is_target")]
        if candidates and (len(targets) != 1 or str(targets[0].get("instance_id")) != str(record.get("target_instance_id"))):
            errors.append(f"invalid target identity in candidate inventory for {record.get('tces_id')}")
        for candidate in candidates:
            path = candidate.get("mask_path")
            if path:
                candidate_mask_paths.add(path)
    if identity_eligible != EXPECTED_IDENTITY_ELIGIBLE_TEST_TCES:
        errors.append("identity-eligible test TCES count differs from the paper")
    try:
        with tarfile.open(release / "candidate_masks.tar.gz", "r:gz") as archive:
            archived_candidate_masks = {member.name for member in archive.getmembers() if member.isfile()}
        if archived_candidate_masks != candidate_mask_paths or len(archived_candidate_masks) != EXPECTED_CANDIDATE_MASKS:
            errors.append("candidate-mask archive differs from the identity inventory")
    except (OSError, tarfile.TarError) as exc:
        errors.append(f"invalid candidate-mask archive: {exc}")

    try:
        summary = json.loads((release / "summary.json").read_text(encoding="utf-8"))
        audit = json.loads((release / "public_release_audit.json").read_text(encoding="utf-8"))
        if summary.get("version") != VERSION or summary.get("counts") != EXPECTED_COUNTS:
            errors.append("summary version/count ledger differs")
        if summary.get("split_stats_exclusive", {}).get("test") != {
            **EXPECTED_TEST, "categories": 221
        }:
            errors.append("test split count ledger differs")
        if summary.get("canonical_category_counts_core") != dict(sorted(canonical_counts_core.items())):
            errors.append("core canonical-category ledger differs from tces.jsonl")
        if summary.get("canonical_category_counts_dense") != dict(sorted(canonical_counts_dense.items())):
            errors.append("dense canonical-category ledger differs from tces.jsonl")
        if audit.get("status") != "PASS" or audit.get("counts") != EXPECTED_COUNTS:
            errors.append("public release audit is not PASS or counts differ")
        if audit.get("split_tces_id_counts") != EXPECTED_SPLIT_TCES:
            errors.append("public release split-TCES audit differs")
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid release summary/audit: {exc}")

    validate_checksums(release, errors)

    try:
        config = json.loads((root / "configs" / "evaluation.json").read_text(encoding="utf-8"))
        if config["benchmark_version"] != VERSION:
            errors.append("unexpected benchmark version in evaluation config")
        if config["iou_thresholds"] != [0.5, 0.7, 0.8, 0.9]:
            errors.append("unexpected IoU thresholds")
        if config.get("headline_metrics") != ["miou", "all_at_0.7", "all_target_id"]:
            errors.append("headline metrics differ from the paper")
        if config.get("aggregation", {}).get("set_unit") != "target_centric_expression_set":
            errors.append("TCES aggregation unit differs from the paper")
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        errors.append(f"invalid evaluation config: {exc}")

    for relative, expected_digest in EXPECTED_PAPER_ASSETS.items():
        path = root / relative
        if not path.is_file():
            errors.append(f"missing paper-aligned asset: {relative}")
        elif sha256_file(path) != expected_digest:
            errors.append(f"paper-aligned asset digest differs: {relative}")

    public_docs = [
        root / "README.md",
        root / "DATASET_CARD.md",
        root / "docs" / "DATA_SCHEMA.md",
        root / "docs" / "EVALUATION_PROTOCOL.md",
        release / "README.md",
    ]
    for path in public_docs:
        text = path.read_text(encoding="utf-8").lower()
        if "target-contrastive" in text or "target-centric evaluation set" in text:
            errors.append(f"stale TCES expansion in {path.relative_to(root)}")

    if errors:
        print("Release validation FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Release validation PASSED")
    print(f"- version: {VERSION}")
    print(f"- TCES records: {len(tces_records)}")
    print(f"- unique images: {len(image_uids)}")
    print(f"- core expressions: {len(core)}")
    print(f"- retained expressions: {len(expressions)}")
    print(f"- identity-eligible test TCESs: {identity_eligible}")
    print("- exact minimal TCES schema, checksums, splits, references, and masks: PASS")
    print("- paper taxonomy, prompt assets, canonical categories, and terminology: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
