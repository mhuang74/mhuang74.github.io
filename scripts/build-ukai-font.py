#!/usr/bin/env python3
"""Split the bundled AR PL UKai TW face into per-unicode-range WOFF2 chunks.

Usage:
  PYTHONPATH=/home/mhuang/.local/lib/python3.10/site-packages /usr/bin/python3 \
    scripts/build-ukai-font.py --font /usr/share/fonts/truetype/arphic/ukai.ttc \
    --face 2 --out public/fonts/ukai --css src/styles/ukai-fonts.css --chunk-size 128

The generated woff2 files and CSS are committed assets; there is no build hook.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import io
import logging
import os
import sys
import tempfile
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTCollection, TTFont

logging.getLogger("fontTools.subset").setLevel(logging.ERROR)

CJK_RANGES = (
    (0x3400, 0x4DBF),  # CJK Unified Ideographs Extension A
    (0x4E00, 0x9FFF),  # CJK Unified Ideographs
    (0xF900, 0xFAFF),  # CJK Compatibility Ideographs
)
MAX_CHUNK_BYTES = 120 * 1024
MIN_SPLIT_CODEPOINTS = 2


def is_cjk_codepoint(cp: int) -> bool:
    return any(lo <= cp <= hi for lo, hi in CJK_RANGES)


def subset_codepoints(base_path: str, codepoints: list[int]) -> bytes:
    font = TTFont(base_path)
    try:
        options = Options()
        options.flavor = "woff2"
        options.layout_features = []
        options.hinting = False
        options.notdef_outline = True
        options.recalc_timestamp = False
        subsetter = Subsetter(options=options)
        subsetter.populate(unicodes=codepoints)
        subsetter.subset(font)
        out = io.BytesIO()
        font.save(out)
        return out.getvalue()
    finally:
        font.close()


def subset_chunk(
    base_path: str, codepoints: list[int], max_bytes: int
) -> list[tuple[list[int], bytes]]:
    data = subset_codepoints(base_path, codepoints)
    if len(data) > max_bytes and len(codepoints) > MIN_SPLIT_CODEPOINTS:
        mid = len(codepoints) // 2
        return subset_chunk(base_path, codepoints[:mid], max_bytes) + subset_chunk(
            base_path, codepoints[mid:], max_bytes
        )
    return [(codepoints, data)]


def format_codepoint(cp: int) -> str:
    return f"U+{cp:04X}"


def format_codepoint_range(start: int, end: int) -> str:
    # CSS <urange> puts U+ only before the first endpoint: U+3400-4DBF.
    if start == end:
        return format_codepoint(start)
    return f"U+{start:04X}-{end:04X}"


def format_unicode_range(codepoints: list[int]) -> str:
    ranges: list[str] = []
    start = prev = codepoints[0]
    for cp in codepoints[1:]:
        if cp == prev + 1:
            prev = cp
            continue
        ranges.append(format_codepoint_range(start, prev))
        start = prev = cp
    ranges.append(format_codepoint_range(start, prev))
    return ", ".join(ranges)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", required=True, help="Path to ukai.ttc")
    parser.add_argument(
        "--face", type=int, default=2, help="TTC face index (2 = AR PL UKai TW)"
    )
    parser.add_argument(
        "--out", required=True, help="Output directory for ukai-*.woff2"
    )
    parser.add_argument("--css", required=True, help="Output CSS file path")
    parser.add_argument(
        "--chunk-size", type=int, default=128, help="Codepoints per chunk"
    )
    parser.add_argument(
        "--max-chunk-bytes",
        type=int,
        default=MAX_CHUNK_BYTES,
        help="Split a chunk if its WOFF2 exceeds this many bytes",
    )
    args = parser.parse_args()

    collection = TTCollection(args.font, lazy=False)
    if not 0 <= args.face < len(collection.fonts):
        print(
            f"Face index {args.face} out of range (font has {len(collection.fonts)} faces)",
            file=sys.stderr,
        )
        return 1
    face = collection.fonts[args.face]
    family_name = face["name"].getDebugName(4) or face["name"].getDebugName(1)
    cmap = face.getBestCmap() or {}
    codepoints = sorted(cp for cp in cmap if is_cjk_codepoint(cp))
    if not codepoints:
        print("No CJK codepoints found in selected face", file=sys.stderr)
        return 1

    base_ttf = io.BytesIO()
    face.save(base_ttf)
    base_bytes = base_ttf.getvalue()

    chunks = [
        codepoints[i : i + args.chunk_size]
        for i in range(0, len(codepoints), args.chunk_size)
    ]

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    css_path = Path(args.css)
    css_path.parent.mkdir(parents=True, exist_ok=True)

    for stale in out_dir.glob("ukai-*.woff2"):
        stale.unlink()

    results: list[tuple[list[int], bytes]] = []
    with tempfile.TemporaryDirectory() as tmpdir:
        base_path = os.path.join(tmpdir, "ukai-base.ttf")
        with open(base_path, "wb") as fh:
            fh.write(base_bytes)
        del base_bytes

        workers = min(8, os.cpu_count() or 1, len(chunks) or 1)
        with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as pool:
            futures = [
                pool.submit(subset_chunk, base_path, chunk, args.max_chunk_bytes)
                for chunk in chunks
            ]
            for future in futures:
                results.extend(future.result())

    total_bytes = 0
    css_blocks: list[str] = []
    for index, (cps, data) in enumerate(results):
        filename = f"ukai-{index}.woff2"
        (out_dir / filename).write_bytes(data)
        total_bytes += len(data)
        css_blocks.append(
            "@font-face {\n"
            '  font-family: "AR PL UKai TW Web";\n'
            "  font-style: normal;\n"
            "  font-weight: 400;\n"
            "  font-display: swap;\n"
            f'  src: url("/fonts/ukai/{filename}") format("woff2");\n'
            f"  unicode-range: {format_unicode_range(cps)};\n"
            "}"
        )

    css_path.write_text("\n".join(css_blocks) + "\n", encoding="utf-8")

    covered = sorted({cp for cps, _ in results for cp in cps})
    print(f"Face {args.face}: {family_name}")
    print(f"Chunks: {len(results)}")
    print(f"Codepoints: {len(codepoints)} (covered: {len(covered)})")
    print(
        f"Total WOFF2 bytes: {total_bytes} ({total_bytes / 1024 / 1024:.2f} MiB), "
        f"avg {total_bytes // max(1, len(results)) / 1024:.1f} KiB"
    )
    print(f"Largest chunk: {max((len(d) for _, d in results), default=0)} bytes")
    print(f"Wrote {out_dir}/ukai-*.woff2 and {css_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
