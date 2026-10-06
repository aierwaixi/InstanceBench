#!/usr/bin/env python3
"""Compute mask and target-identity metrics for InstanceBench predictions."""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path
from PIL import Image
import numpy as np
from pycocotools import mask as mask_utils

def load_mask(path):
    a=np.asarray(Image.open(path).convert("L"))
    return a > 0

def iou(pred, gt):
    inter=np.logical_and(pred,gt).sum(); union=np.logical_or(pred,gt).sum()
    return float(inter/union) if union else 1.0

def decode_candidate(candidate, height, width, release_root):
    if candidate.get("mask_path"):
        path=release_root/candidate["mask_path"]
        mask=load_mask(path)
        if mask.shape != (height,width):
            mask=np.asarray(
                Image.fromarray(mask).resize((width,height),Image.Resampling.NEAREST)
            ).astype(bool)
        return mask
    segmentation=candidate["segmentation"]
    if isinstance(segmentation,list):
        rle=mask_utils.merge(mask_utils.frPyObjects(segmentation,height,width))
    elif isinstance(segmentation.get("counts"),list):
        rle=mask_utils.frPyObjects(segmentation,height,width)
    else:
        rle=dict(segmentation)
        if isinstance(rle.get("counts"),str):
            rle["counts"]=rle["counts"].encode("ascii")
    return mask_utils.decode(rle).astype(bool)

def identity_score(pred,candidate):
    denom=float(np.sqrt(int(pred.sum())*int(candidate.sum())))
    return float(np.logical_and(pred,candidate).sum()/denom) if denom else 0.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--release-root",type=Path,required=True)
    ap.add_argument("--predictions",type=Path,required=True)
    ap.add_argument("--mask-root",type=Path,default=None)
    ap.add_argument("--split",default="test",choices=["train","validation","test"])
    ap.add_argument("--view",default="core",choices=["core","dense"])
    ap.add_argument(
        "--candidate-inventory",type=Path,default=None,
        help="Defaults to RELEASE_ROOT/identity/candidate_inventory.jsonl on the test split.",
    )
    ap.add_argument("--output",type=Path,default=None)
    args=ap.parse_args()
    version=json.loads((args.release_root/"summary.json").read_text())["version"]
    split_ids=set((args.release_root/"splits"/args.split/"tces_ids.txt").read_text().split())
    expr={}; tces={}
    for line in (args.release_root/"tces.jsonl").open():
        r=json.loads(line)
        if r["tces_id"] not in split_ids: continue
        tces[r["tces_id"]]=[]
        for e in r["expressions"]:
            if args.view=="core" and not e["core"]: continue
            expr[e["expression_id"]]=(r["tces_id"],r["target"]["mask_path"]); tces[r["tces_id"]].append(e["expression_id"])
    base=args.mask_root or args.predictions.parent
    pred={}
    for line in args.predictions.open():
        r=json.loads(line); eid=r["expression_id"]
        if eid not in expr: continue
        enc=r["prediction"]["encoding"].lower(); p=(base/r["prediction"]["path"]).resolve()
        if enc not in {"png","binary_png","raster"}:
            raise ValueError(f"unsupported encoding {enc!r}; export binary PNG masks")
        pred[eid]=load_mask(p)
    values=[]; by_tces={}; pred_by_expr={}
    for eid,(tid,rel) in expr.items():
        gt=load_mask(args.release_root/rel) if (args.release_root/rel).is_file() else load_mask(args.release_root/"masks"/rel)
        p=pred.get(eid, np.zeros_like(gt))
        if p.shape != gt.shape: raise ValueError(f"shape mismatch for {eid}: {p.shape} vs {gt.shape}")
        q=iou(p,gt); values.append((q,tid)); by_tces.setdefault(tid,[]).append(q)
        pred_by_expr[eid]=p
    qs=np.array([q for q,_ in values],dtype=float)
    result={"benchmark_version":version,"split":args.split,"view":args.view,"expressions":len(values),"tces":len(by_tces),"predictions_found":len(pred),"predictions_missing":len(expr)-len(pred),"miou":float(qs.mean()) if len(qs) else 0.0}
    inter=union=0
    for eid,(tid,rel) in expr.items():
        gt=load_mask(args.release_root/rel) if (args.release_root/rel).is_file() else load_mask(args.release_root/"masks"/rel); p=pred.get(eid,np.zeros_like(gt)); inter+=np.logical_and(p,gt).sum(); union+=np.logical_or(p,gt).sum()
    result["oiou"]=float(inter/union) if union else 0.0
    result["precision"]={str(t):float(np.mean(qs>=t)) if len(qs) else 0.0 for t in [0.5,0.7,0.8,0.9]}
    result["worst_path_iou"]=float(np.mean([min(v) for v in by_tces.values()])) if by_tces else 0.0
    result["all_at"]={str(t):float(np.mean([all(q>=t for q in v) for v in by_tces.values()])) if by_tces else 0.0 for t in [0.5,0.7,0.8,0.9]}
    inventory_path=args.candidate_inventory or args.release_root/"identity"/"candidate_inventory.jsonl"
    if args.split=="test" and inventory_path.is_file():
        inventory={}
        with inventory_path.open() as handle:
            for line in handle:
                if line.strip():
                    row=json.loads(line); inventory[row["tces_id"]]=row
        min_score=0.10; min_margin=0.05
        candidate_cache={}; assigned=defaultdict(list)
        label_counts=defaultdict(int)
        for eid,(tid,_) in expr.items():
            info=inventory.get(tid)
            if not info or info.get("candidate_inventory_status")!="complete_masks" or len(info.get("candidates",[]))<2:
                continue
            height=int(info["height"]); width=int(info["width"])
            p=pred_by_expr[eid]
            if p.shape != (height,width):
                p=np.asarray(
                    Image.fromarray(p).resize((width,height),Image.Resampling.NEAREST)
                ).astype(bool)
            if tid not in candidate_cache:
                candidate_cache[tid]=[
                    (str(c["instance_id"]),decode_candidate(c,height,width,args.release_root))
                    for c in info["candidates"]
                ]
            ranked=sorted(
                ((identity_score(p,m),instance_id) for instance_id,m in candidate_cache[tid]),
                reverse=True,
            )
            top=ranked[0] if ranked else (0.0,"")
            second=ranked[1] if len(ranked)>1 else (0.0,"")
            if top[0]<min_score:
                label="unassigned"
            elif top[0]-second[0]<min_margin:
                label="ambiguous"
            elif top[1]==str(info["target_instance_id"]):
                label="target"
            else:
                label="same_class_switch"
            label_counts[label]+=1
            assigned[tid].append(label=="target")
        eligible_tces=[tid for tid in by_tces if tid in assigned and len(assigned[tid])==len(tces[tid])]
        result["identity"]={
            "eligible_tces":len(eligible_tces),
            "assignment_score":"intersection / sqrt(prediction_area * candidate_area)",
            "min_score":min_score,
            "min_margin":min_margin,
            "all_target_id":float(np.mean([all(assigned[tid]) for tid in eligible_tces])) if eligible_tces else 0.0,
            "assignment_counts":dict(sorted(label_counts.items())),
        }
    else:
        result["identity"]={"eligible_tces":0,"all_target_id":None}
    text=json.dumps(result,indent=2)+"\n"
    if args.output: args.output.write_text(text)
    print(text,end="")

if __name__ == "__main__":
    try: raise SystemExit(main())
    except (KeyError,ValueError,FileNotFoundError) as e: print(f"Evaluation failed: {e}",file=sys.stderr); raise SystemExit(1)
