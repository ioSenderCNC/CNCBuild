#!/usr/bin/env python3
"""Zip each quote request marked "send" - its PDF and its DXFs, nothing else.

    python tools/make-quote-zip.py

make-pdf.ps1 -Doc dxf runs it after the PDFs print. The members come from
dxf-preview.py's GROUPS, so the envelope cannot carry a drawing the request does
not list. It refuses if a DXF is newer than the PDF, which would send a drawing
and a picture of a different one.
"""
from __future__ import annotations

import importlib.util
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "drawings" / "dxf"

_spec = importlib.util.spec_from_file_location(
    "dxf_preview", ROOT / "tools" / "dxf-preview.py")
_dxfp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_dxfp)


def main() -> int:
    for g in _dxfp.GROUPS:
        if not g.get("send"):
            continue
        pdf = (SRC / g["out"]).with_suffix(".pdf")
        parts = [SRC / f for f in g["files"]]
        gone = [p.name for p in [pdf, *parts] if not p.exists()]
        if gone:
            print(f"not written: {', '.join(gone)}", file=sys.stderr)
            return 1
        late = [p.name for p in parts
                if p.stat().st_mtime > pdf.stat().st_mtime]
        if late:
            print(f"{pdf.name} is older than {', '.join(late)} - reprint it",
                  file=sys.stderr)
            return 1
        out = pdf.with_suffix(".zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for p in [pdf, *parts]:
                z.write(p, p.name)
        print(f"OK  {out.relative_to(ROOT)}  {1 + len(parts)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
