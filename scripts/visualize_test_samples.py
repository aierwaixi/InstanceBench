#!/usr/bin/env python3
"""Render the frozen test examples with their target masks and TCES text.

Source images are intentionally read from the directory produced by
download_source_images.py and are not copied into the release repository.
"""
import argparse, json, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, width):
    out=[]
    for para in text.splitlines() or [""]:
        words=para.split(); line=""
        for word in words:
            trial=(line+" "+word).strip()
            if draw.textlength(trial,font=fnt) <= width: line=trial
            else:
                if line: out.append(line)
                line=word
        if line: out.append(line)
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--sample-dir", type=Path, default=Path("data/samples/test"))
    ap.add_argument("--source-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args=ap.parse_args()
    records=[json.loads(x) for x in (args.sample_dir/"tces_samples.jsonl").read_text().splitlines() if x.strip()]
    W, row_h, left_w, text_w = 2200, 720, 1020, 1080
    canvas=Image.new("RGB",(W,120+row_h*len(records)),"white")
    d=ImageDraw.Draw(canvas)
    title=font(42,True); small=font(26); body=font(28); label=font(30,True)
    d.text((50,28),"InstanceBench frozen test samples",font=title,fill=(20,30,45))
    d.text((50,76),"Source image and target-mask overlay (red)",font=small,fill=(80,90,105))
    for i,r in enumerate(records):
        y=120+i*row_h
        uid=r["image"]["image_uid"].split(":",1)[-1]
        src=args.source_dir/r["image"]["path"]
        mask=args.sample_dir/r["target"]["mask_path"]
        im=Image.open(src).convert("RGB"); mk=Image.open(mask).convert("L")
        scale=min((left_w-30)/im.width,(row_h-30)/im.height)
        size=(int(im.width*scale),int(im.height*scale)); im=im.resize(size,Image.Resampling.LANCZOS); mk=mk.resize(size,Image.Resampling.NEAREST)
        x=25+(left_w-size[0])//2; yy=y+15+(row_h-30-size[1])//2
        canvas.paste(im,(x,yy))
        overlay=Image.new("RGBA",size,(220,35,35,0)); overlay.putalpha(mk.point(lambda p: int(p*0.55)))
        canvas.paste(overlay,(x,yy),overlay)
        d.rectangle((x,yy,x+size[0],yy+size[1]),outline=(150,150,150),width=2)
        tx=left_w+35
        tid = r["tces_id"]
        short_tid = tid if "_ge4" not in tid else tid.split("_ge4", 1)[0] + "_ge4"
        d.text((tx,y+18),f"{i+1}. {short_tid}",font=label,fill=(20,30,45))
        d.text((tx,y+62),f"target: {r['target']['category']}   |   {r['image']['image_uid']}",font=small,fill=(70,80,95))
        cy=y+105
        for e in r["expressions"]:
            d.text((tx,cy),f"{e['role']} · {e['canonical_category']}",font=font(24,True),fill=(35,95,145)); cy+=34
            for line in wrap(d,e["text"],body,text_w-30):
                d.text((tx,cy),line,font=body,fill=(30,35,45)); cy+=34
            cy+=12
        d.line((25,y+row_h-1,W-25,y+row_h-1),fill=(220,225,230),width=2)
    args.output.parent.mkdir(parents=True,exist_ok=True); canvas.save(args.output)
    print(args.output)

if __name__ == "__main__": main()
