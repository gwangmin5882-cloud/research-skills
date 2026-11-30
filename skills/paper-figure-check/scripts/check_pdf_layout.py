#!/usr/bin/env python3
"""
check_pdf_layout.py - find text that overlaps, gets cut off, or is too small in a figure PDF or a whole paper PDF.

  python check_pdf_layout.py figure.pdf [--target-width-mm 85] [--min-pt 6] [--annotate out_prefix]
  python check_pdf_layout.py paper.pdf --pages 3-6 --annotate checks/paper

What it reports (one line each, "CHECK:" prefix, with page number and the words involved):
  OVERLAP   two pieces of text on top of each other (their boxes overlap by more than --overlap-frac of the smaller one)
  EDGE      text that crosses the page edge or sits closer than --edge-mm to it (clipped in print)
  SMALL     text whose size, after scaling the page to --target-width-mm, is below --min-pt
  FONT      Type 3 fonts or fonts that are not embedded (journals often reject them)
  IMAGE     raster images whose effective resolution is below --min-dpi
  WIDTH     page width differs from --target-width-mm (figure will be scaled when placed)
--annotate PREFIX also writes PREFIX_p<N>.png with every finding boxed in red, so a person or a model that can
look at images can see where to look.

Needs PyMuPDF:  pip install pymupdf   (import name: fitz or pymupdf). Everything else is standard library.
Exit code 0 = nothing found, 1 = findings, 2 = cannot run (missing PyMuPDF or unreadable file).
It reports; it never edits the PDF.
"""
import argparse
import sys

try:
    import pymupdf as fitz  # PyMuPDF >= 1.24 also installs this name
except Exception:  # pragma: no cover
    try:
        import fitz
    except Exception:
        print("CHECK: cannot run: PyMuPDF is not installed. Run:  pip install pymupdf", file=sys.stderr)
        sys.exit(2)

MM = 72.0 / 25.4


def parse_pages(spec, n):
    if not spec:
        return list(range(n))
    pages = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            pages.update(range(int(a) - 1, min(int(b), n)))
        elif part:
            pages.add(int(part) - 1)
    return sorted(p for p in pages if 0 <= p < n)


def inter(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    return max(0.0, x1 - x0) * max(0.0, y1 - y0)


def area(r):
    return max(0.0, r[2] - r[0]) * max(0.0, r[3] - r[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--pages", help="e.g. 1-3,5 (default: all)")
    ap.add_argument("--target-width-mm", type=float, help="width the page will have in the paper (e.g. 85 for one column); used for SMALL and WIDTH")
    ap.add_argument("--min-pt", type=float, default=6.0, help="smallest allowed text size in the final paper, in pt (default 6)")
    ap.add_argument("--overlap-frac", type=float, default=0.15, help="overlap / smaller box above which two words count as overlapping (default 0.15)")
    ap.add_argument("--edge-mm", type=float, default=0.25, help="margin to the page edge in mm (default 0.25)")
    ap.add_argument("--min-dpi", type=float, default=250, help="smallest effective image resolution (default 250)")
    ap.add_argument("--annotate", metavar="PREFIX", help="write PREFIX_p<N>.png with findings boxed in red")
    args = ap.parse_args()

    try:
        doc = fitz.open(args.pdf)
    except Exception as e:
        print(f"CHECK: cannot open {args.pdf}: {e}", file=sys.stderr)
        sys.exit(2)

    findings = 0
    boxes_by_page = {}

    def add(pno, kind, msg, rect=None):
        nonlocal findings
        findings += 1
        print(f"CHECK: {kind} page {pno + 1}: {msg}")
        if rect is not None:
            boxes_by_page.setdefault(pno, []).append(tuple(rect))

    fonts_seen = {}
    for pno in parse_pages(args.pages, len(doc)):
        page = doc[pno]
        pr = page.rect
        scale = 1.0
        if args.target_width_mm:
            target_pt = args.target_width_mm * MM
            scale = target_pt / pr.width
            if abs(pr.width - target_pt) / target_pt > 0.03:
                add(pno, "WIDTH", f"page is {pr.width / MM:.1f} mm wide, target {args.target_width_mm:g} mm: it will be scaled by {scale:.2f}; check the sizes below are after scaling")

        # ---- words: overlap and edge ----
        words = page.get_text("words")  # x0, y0, x1, y1, text, block, line, word
        n = len(words)
        reported = set()
        for i in range(n):
            wi = words[i]
            ri = wi[:4]
            # edge
            e = args.edge_mm * MM
            if ri[0] < -0.5 or ri[1] < -0.5 or ri[2] > pr.width + 0.5 or ri[3] > pr.height + 0.5:
                add(pno, "EDGE", f"text outside the page: '{wi[4]}'", ri)
            elif ri[0] < e or ri[1] < e or ri[2] > pr.width - e or ri[3] > pr.height - e:
                add(pno, "EDGE", f"text within {args.edge_mm:g} mm of the page edge (may be clipped): '{wi[4]}'", ri)
            for j in range(i + 1, n):
                wj = words[j]
                if wi[5] == wj[5] and wi[6] == wj[6]:
                    continue  # same line of the same block: neighbours, not overlap
                rj = wj[:4]
                a = inter(ri, rj)
                if a <= 0:
                    continue
                if a / max(1e-6, min(area(ri), area(rj))) >= args.overlap_frac:
                    key = (i, j)
                    if key in reported:
                        continue
                    reported.add(key)
                    union = (min(ri[0], rj[0]), min(ri[1], rj[1]), max(ri[2], rj[2]), max(ri[3], rj[3]))
                    add(pno, "OVERLAP", f"'{wi[4]}' and '{wj[4]}' overlap ({100 * a / min(area(ri), area(rj)):.0f}% of the smaller word)", union)

        # ---- small text ----
        sizes = {}
        d = page.get_text("dict")
        for blk in d.get("blocks", []):
            for line in blk.get("lines", []):
                for sp in line.get("spans", []):
                    if not sp.get("text", "").strip():
                        continue
                    eff = sp["size"] * scale
                    if eff < args.min_pt - 1e-6:
                        sizes.setdefault(round(eff, 1), []).append((sp["text"].strip(), sp["bbox"]))
        for eff, items in sorted(sizes.items()):
            sample = ", ".join("'" + t[:18] + "'" for t, _ in items[:3])
            add(pno, "SMALL", f"{len(items)} text item(s) at {eff:g} pt after scaling (minimum {args.min_pt:g} pt): {sample}", items[0][1])

        # ---- fonts ----
        for f in page.get_fonts(full=True):
            xref, ext, ftype, basefont, name = f[0], f[1], f[2], f[3], f[4]
            fonts_seen[basefont] = (ftype, ext)
        # ---- images ----
        for img in page.get_images(full=True):
            xref = img[0]
            try:
                rects = page.get_image_rects(xref)
            except Exception:
                rects = []
            for r in rects:
                if r.width <= 1 or r.height <= 1:
                    continue
                dpi = img[2] / (r.width * scale / 72.0)
                if dpi < args.min_dpi:
                    add(pno, "IMAGE", f"raster image {img[2]}x{img[3]} px placed {r.width * scale / MM:.0f} mm wide = {dpi:.0f} dpi (minimum {args.min_dpi:g})", r)

    for base, (ftype, ext) in sorted(fonts_seen.items()):
        if ftype == "Type3":
            add(0, "FONT", f"Type 3 font '{base}' (bitmap-like font; set pdf.fonttype=42 in matplotlib or embed TrueType)")
        elif ext in ("n/a", ""):
            add(0, "FONT", f"font '{base}' is not embedded")

    if args.annotate and boxes_by_page:
        for pno, boxes in boxes_by_page.items():
            page = doc[pno]
            for b in boxes:
                page.draw_rect(fitz.Rect(*b) + (-1.5, -1.5, 1.5, 1.5), color=(0.8, 0.1, 0.1), width=1.2)
            zoom = max(1.0, min(4.0, 1400 / max(page.rect.width, 1)))
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom))
            out = f"{args.annotate}_p{pno + 1}.png"
            pix.save(out)
            print(f"CHECK: annotated page {pno + 1} -> {out}")

    if findings == 0:
        print("CHECK: no overlapping text, clipped text, small text, font or image problems found (this does not replace looking at the figure)")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
