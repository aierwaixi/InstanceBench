#!/usr/bin/env python3
"""Validate a prediction JSONL file against the public InstanceBench schema."""
import argparse, json, sys
from pathlib import Path

REQUIRED = {"benchmark_version", "model_id", "expression_id", "prediction", "run_id", "seed"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--release-root", type=Path, required=True)
    ap.add_argument("--predictions", type=Path, required=True)
    ap.add_argument("--mask-root", type=Path, default=None,
                    help="Directory containing prediction mask files; defaults to prediction-file directory.")
    args = ap.parse_args()
    version = json.loads((args.release_root / "summary.json").read_text())["version"]
    expr_ids = set()
    for line in (args.release_root / "tces.jsonl").open():
        rec = json.loads(line)
        expr_ids.update(e["expression_id"] for e in rec["expressions"])
    base = args.mask_root or args.predictions.parent
    errors=[]; seen=set(); n=0
    for ln, line in enumerate(args.predictions.open(), 1):
        n += 1
        try: rec=json.loads(line)
        except json.JSONDecodeError as e: errors.append(f"line {ln}: invalid JSON ({e})"); continue
        if set(rec) != REQUIRED: errors.append(f"line {ln}: fields must be {sorted(REQUIRED)}")
        if rec.get("benchmark_version") != version: errors.append(f"line {ln}: benchmark_version mismatch")
        eid=rec.get("expression_id")
        if eid in seen: errors.append(f"line {ln}: duplicate expression_id {eid}")
        seen.add(eid)
        if eid not in expr_ids: errors.append(f"line {ln}: unknown expression_id {eid}")
        pred=rec.get("prediction", {})
        if set(pred) != {"path", "encoding"}: errors.append(f"line {ln}: prediction must contain path and encoding")
        rel=pred.get("path")
        if isinstance(rel,str):
            p=(base/rel).resolve()
            if not p.is_file(): errors.append(f"line {ln}: missing prediction mask {rel}")
            if p != base.resolve() and base.resolve() not in p.parents: errors.append(f"line {ln}: mask path escapes mask root")
    if errors:
        print("Prediction validation FAILED", file=sys.stderr)
        print("\n".join(f"- {e}" for e in errors), file=sys.stderr); return 1
    print(f"Prediction validation PASSED: {n} records, {len(seen)} unique expression IDs")

if __name__ == "__main__": raise SystemExit(main())
