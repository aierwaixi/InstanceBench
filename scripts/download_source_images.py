#!/usr/bin/env python3
"""Download upstream source images listed in a sanitized retrieval manifest."""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path


USER_AGENT = "InstanceBench-retrieval/1.0 (public-release)"


@dataclass(frozen=True)
class Asset:
    image_uid: str
    source_dataset: str
    source_image_id: str
    relative_path: Path
    download_url: str
    sha256: str | None


def safe_relative_path(raw: str) -> Path:
    path = Path(raw)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"unsafe relative_path: {raw!r}")
    return path


def load_manifest(path: Path) -> list[Asset]:
    assets: list[Asset] = []
    seen_uids: set[str] = set()
    seen_paths: set[Path] = set()
    with path.open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, start=1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
                relative_path = safe_relative_path(record["relative_path"])
                url = str(record["download_url"])
                parsed = urllib.parse.urlparse(url)
                if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                    raise ValueError(f"unsupported download_url: {url!r}")
                digest = record.get("sha256")
                if digest is not None:
                    digest = str(digest).lower()
                    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
                        raise ValueError("sha256 must contain 64 hexadecimal characters")
                asset = Asset(
                    image_uid=str(record["image_uid"]),
                    source_dataset=str(record["source_dataset"]),
                    source_image_id=str(record["source_image_id"]),
                    relative_path=relative_path,
                    download_url=url,
                    sha256=digest,
                )
            except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
            if asset.image_uid in seen_uids:
                raise ValueError(f"{path}:{line_number}: duplicate image_uid {asset.image_uid!r}")
            if asset.relative_path in seen_paths:
                raise ValueError(f"{path}:{line_number}: duplicate relative_path {asset.relative_path}")
            seen_uids.add(asset.image_uid)
            seen_paths.add(asset.relative_path)
            assets.append(asset)
    if not assets:
        raise ValueError(f"manifest contains no assets: {path}")
    return assets


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_one(asset: Asset, output_root: Path, overwrite: bool) -> tuple[str, str]:
    destination = output_root / asset.relative_path
    if destination.exists() and not overwrite:
        if asset.sha256 is None or sha256_file(destination) == asset.sha256:
            return asset.image_uid, "exists"
        raise RuntimeError(f"checksum mismatch for existing file: {destination}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".part")
    request = urllib.request.Request(asset.download_url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, temporary.open("wb") as handle:
            shutil.copyfileobj(response, handle, length=1024 * 1024)
        if asset.sha256 is not None:
            actual = sha256_file(temporary)
            if actual != asset.sha256:
                raise RuntimeError(
                    f"checksum mismatch for {asset.image_uid}: expected {asset.sha256}, got {actual}"
                )
        os.replace(temporary, destination)
    finally:
        if temporary.exists():
            temporary.unlink()
    return asset.image_uid, "downloaded"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if args.workers < 1:
        parser.error("--workers must be at least 1")
    try:
        assets = load_manifest(args.manifest)
    except (OSError, ValueError) as exc:
        print(f"Manifest error: {exc}", file=sys.stderr)
        return 2

    print(f"Validated {len(assets)} assets from {args.manifest}")
    if args.dry_run:
        for asset in assets[:10]:
            print(f"- {asset.image_uid} -> {asset.relative_path}")
        if len(assets) > 10:
            print(f"- ... and {len(assets) - 10} more")
        return 0

    counts = {"downloaded": 0, "exists": 0, "failed": 0}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {
            executor.submit(download_one, asset, args.output, args.overwrite): asset
            for asset in assets
        }
        for future in concurrent.futures.as_completed(futures):
            asset = futures[future]
            try:
                _, status = future.result()
                counts[status] += 1
            except Exception as exc:  # keep downloading independent assets
                counts["failed"] += 1
                print(f"FAILED {asset.image_uid}: {exc}", file=sys.stderr)

    print(
        f"Finished: {counts['downloaded']} downloaded, "
        f"{counts['exists']} existing, {counts['failed']} failed"
    )
    return 1 if counts["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
