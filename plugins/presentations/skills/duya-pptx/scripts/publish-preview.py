#!/usr/bin/env python3
"""Publish a local, immutable preview revision from a deck rendered by the caller."""
import argparse
import hashlib
import json
import re
import struct
import tempfile
from pathlib import Path

MAX_SLIDES = 128
MAX_PAGE_BYTES = 8 * 1024 * 1024
MAX_TOTAL_BYTES = 128 * 1024 * 1024
PAGE_NAME = re.compile(r"page-(\d+)\.png$")
PNG = b"\x89PNG\r\n\x1a\n"
PNG_END = b"\x00\x00\x00\x00IEND\xaeB\x60\x82"


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def publish(deck, pages, output, expected_source):
    if deck.suffix.lower() != ".pptx" or not deck.is_file():
        raise ValueError("Expected a PowerPoint .pptx file")
    if file_hash(deck) != expected_source:
        raise ValueError("The deck has changed since rendering started")
    sources = sorted((int(match[1]), page) for page in pages.iterdir()
                     if (match := PAGE_NAME.fullmatch(page.name)))
    if not 1 <= len(sources) <= MAX_SLIDES or [n for n, _ in sources] != list(range(1, len(sources) + 1)):
        raise ValueError("Expected contiguous rendered page-1.png, page-2.png, ...")
    output.mkdir(parents=True, exist_ok=True)
    rendered = []
    total = 0
    for n, path in sources:
        if path.is_symlink() or not path.is_file():
            raise ValueError("Expected a plain rendered PNG file")
        with path.open("rb") as stream:
            data = stream.read(MAX_PAGE_BYTES + 1)
        if (not 45 <= len(data) <= MAX_PAGE_BYTES or not data.startswith(PNG + b"\x00\x00\x00\x0dIHDR")
                or not data.endswith(PNG_END)):
            raise ValueError(f"Invalid or oversized page {n}")
        width, height = struct.unpack_from(">II", data, 16)
        total += len(data)
        if not width or not height or width * height > 16_000_000 or total > MAX_TOTAL_BYTES:
            raise ValueError(f"Page {n} exceeds preview limits")
        digest = hashlib.sha256(data).hexdigest()
        rendered.append(({
            "page": n, "resource": f"{digest}.png", "sha256": digest,
            "bytes": len(data), "width": width, "height": height,
        }, data))
    index = {"schemaVersion": 1, "sourceSha256": expected_source,
             "pages": [page for page, _ in rendered]}
    encoded = json.dumps(index, separators=(",", ":"), sort_keys=True).encode()
    revision = hashlib.sha256(encoded).hexdigest()
    revisions = output / "revisions"
    revisions.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".preview-", dir=output) as scratch:
        staging = Path(scratch) / "revision"
        staging.mkdir()
        for page, data in rendered:
            (staging / page["resource"]).write_bytes(data)
        (staging / "index.json").write_bytes(encoded)
        if file_hash(deck) != expected_source:
            raise ValueError("The deck changed during publication")
        destination = revisions / revision
        try:
            staging.rename(destination)
        except OSError:
            if not destination.is_dir() or (destination / "index.json").read_bytes() != encoded:
                raise
            for page, _ in rendered:
                if file_hash(destination / page["resource"]) != page["sha256"]:
                    raise ValueError("Existing preview revision has changed")
        pointer = Path(scratch) / "current.json"
        pointer.write_text(json.dumps({"revision": revision, "sourceSha256": expected_source}) + "\n")
        pointer.replace(output / "current.json")
    return revision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("rendered_pages", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source-sha256", required=True, help="SHA-256 captured before rendering")
    args = parser.parse_args()
    try:
        print(publish(args.pptx, args.rendered_pages, args.output, args.source_sha256))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
