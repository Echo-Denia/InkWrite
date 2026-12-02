"""Source discovery: PDF files, image piles, .tex sources."""

from __future__ import annotations

import re
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
PDF_EXTS = {".pdf"}
TEX_EXTS = {".tex"}

_NUM_RE = re.compile(r"(\d+)")


def natural_key(path: Path) -> tuple:
    """Sort key that orders numeric file parts by value, not lexicographically.

    ``sorted(...)`` puts ``10.png`` before ``2.png``, which scrambles scanned
    pages (and splits question/solution pairs when a page is deliberately
    duplicated).  Keep leading zeros as a tie-breaker so ``001``/``1`` stay
    deterministic, and lowercase text so Windows paths sort consistently.
    """
    return tuple(
        (1, int(tok), len(tok)) if tok.isdigit() else (0, tok.lower(), 0)
        for tok in _NUM_RE.split(path.as_posix())
        if tok
    )


def discover(inp: Path) -> list[Path]:
    """Return an ordered list of documents (single PDF, .tex, or folder of PDFs/images)."""
    if inp.is_file():
        if inp.suffix.lower() in (IMAGE_EXTS | PDF_EXTS | TEX_EXTS):
            return [inp]
        return []

    if inp.is_dir():
        pdfs = sorted((p for p in inp.rglob("*") if p.suffix.lower() in PDF_EXTS),
                      key=natural_key)
        if pdfs:
            return pdfs
        # fallback: treat each image as its own document
        imgs = sorted((p for p in inp.rglob("*") if p.suffix.lower() in IMAGE_EXTS),
                      key=natural_key)
        return imgs

    return []
