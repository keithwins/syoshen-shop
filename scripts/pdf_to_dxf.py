"""
scripts/pdf_to_dxf.py — convert a vector PDF sheet to a DXF reference underlay.

For bringing the Simple City orientation sheets (or any future reference PDF)
into the model as a tracing underlay. Handles the three gotchas learned the
hard way on this project:
  1. "Print to PDF" rescales slightly  -> CALIBRATE off a known dimension.
  2. Concrete stipple = 10k tiny paths  -> drop paths with sub-3pt bbox.
  3. Invisible MTEXT frames -> visible boxes -> drop text-frame rectangles.

Imported geometry lands on REF-* / SHEET layers so it never collides with
model geometry. Freeze REF-* when you're done tracing.

Defaults are calibrated for source/33_Bryant_Road_Drawings.pdf page 1
(58'-0" wide x 38'-0" tall). For other sheets pass --known-w-ft/--known-h-ft
and the converter re-derives scale from the longest interior runs, or pass
--sx/--sy directly (inches per point).

CLI:
  python scripts/pdf_to_dxf.py source/33_Bryant_Road_Drawings.pdf -p 1 \
         -o dxf/ref_a101.dxf --known-w-ft 58 --known-h-ft 38
"""
import sys, pathlib, argparse, math
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pymupdf as fitz
import ezdxf
import conventions as C

STIPPLE_PT   = 3.0     # drop drawing paths whose bbox max-dim is below this (pts)
FRAME_MAX_IN = 30.0    # text-frame rect height ceiling (inches)
FRAME_MAX_W  = 250.0   # text-frame rect width ceiling (inches)
COL_LO, COL_HI = 28.0, 44.0   # protect ~36" square column footings


def calibrate(page, known_w_in, known_h_in):
    """Derive inches-per-point from the longest INTERIOR (non-border) runs,
    matched to the known overall building dimensions. Border lines run along
    the sheet margins, so verticals near the left/right edge are excluded."""
    pw, ph = page.rect.width, page.rect.height
    hmax = vmax = 0.0
    for p in page.get_drawings():
        r = p.get("rect")
        if r is not None and max(r.width, r.height) < STIPPLE_PT:
            continue
        for it in p["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if a.y > 500 and b.y > 500:                 # skip title-block band
                continue
            dx, dy = abs(a.x - b.x), abs(a.y - b.y)
            midx = (a.x + b.x) / 2
            if dy < 1 and 30 < dx < 0.88 * pw and dx > hmax:        # interior horizontal
                hmax = dx
            if dx < 1 and 30 < dy < 0.78 * ph and 45 < midx < pw - 45 and dy > vmax:
                vmax = dy                                            # interior vertical
    sx = known_w_in / hmax if hmax else 1.0
    sy = known_h_in / vmax if vmax else sx
    return sx, sy


def convert(pdf, page_no, out, sx=None, sy=None, known_w_ft=58.0, known_h_ft=38.0):
    doc = fitz.open(pdf); page = doc[page_no - 1]; PH = page.rect.height
    if sx is None or sy is None:
        sx, sy = calibrate(page, known_w_ft * 12, known_h_ft * 12)
    TX = lambda x: x * sx
    TY = lambda y: (PH - y) * sy

    # text spans (transformed origin + bbox), used to detect text-frame rects
    spans = []
    for blk in page.get_text("dict")["blocks"]:
        if blk.get("type") != 0:
            continue
        for ln in blk["lines"]:
            d = ln.get("dir", (1, 0)); ang = math.degrees(math.atan2(-d[1], d[0]))
            for sp in ln["spans"]:
                t = sp["text"].strip()
                if not t:
                    continue
                ox, oy = sp.get("origin", (sp["bbox"][0], sp["bbox"][3]))
                bx0, by0, bx1, by1 = sp["bbox"]
                tb = (TX(bx0), TY(by1), TX(bx1), TY(by0))
                spans.append((t, TX(ox), TY(oy), max(sp["size"] * sy, 1.0), ang, oy, tb))
    tbb = [s[6] for s in spans]

    def overlap(a, b):
        ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
        iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
        return ix * iy

    def is_text_frame(X0, Y0, X1, Y1):
        w, h = X1 - X0, Y1 - Y0
        if h > FRAME_MAX_IN or w > FRAME_MAX_W:
            return False
        if COL_LO < w < COL_HI and COL_LO < h < COL_HI:
            return False
        area = max(w * h, 1e-6)
        return any(overlap((X0, Y0, X1, Y1), tb) > 0.30 * area for tb in tbb)

    out_doc = ezdxf.new(C.DXF_VERSION, setup=True)
    out_doc.header["$INSUNITS"] = C.INSUNITS
    for n in ("REF-UNDERLAY", "REF-TEXT", "SHEET"):
        col = C.LAYERS[n][0]
        out_doc.layers.add(n, color=col)
    msp = out_doc.modelspace()

    def is_sheet(a, b):
        dx, dy = abs(a.x - b.x), abs(a.y - b.y)
        return dx > 700 or dy > 450 or (a.y + b.y) / 2 > 469

    def bez(p0, p1, p2, p3, n=10):
        o = []
        for i in range(n + 1):
            t = i / n; u = 1 - t
            o.append((u*u*u*p0.x + 3*u*u*t*p1.x + 3*u*t*t*p2.x + t*t*t*p3.x,
                      u*u*u*p0.y + 3*u*u*t*p1.y + 3*u*t*t*p2.y + t*t*t*p3.y))
        return o

    kept = frames = 0
    for p in page.get_drawings():
        r = p.get("rect")
        if r is not None and max(r.width, r.height) < STIPPLE_PT:
            continue
        for it in p["items"]:
            op = it[0]
            try:
                if op == "l":
                    a, b = it[1], it[2]
                    lay = "SHEET" if is_sheet(a, b) else "REF-UNDERLAY"
                    msp.add_line((TX(a.x), TY(a.y)), (TX(b.x), TY(b.y)), dxfattribs={"layer": lay}); kept += 1
                elif op == "re":
                    rr = it[1]; X0, Y0, X1, Y1 = TX(rr.x0), TY(rr.y1), TX(rr.x1), TY(rr.y0)
                    if is_text_frame(X0, Y0, X1, Y1):
                        frames += 1; continue
                    lay = "SHEET" if rr.y0 > 469 or rr.width > 700 else "REF-UNDERLAY"
                    msp.add_lwpolyline([(TX(rr.x0), TY(rr.y0)), (TX(rr.x1), TY(rr.y0)),
                                        (TX(rr.x1), TY(rr.y1)), (TX(rr.x0), TY(rr.y1))],
                                       close=True, dxfattribs={"layer": lay}); kept += 1
                elif op == "c":
                    pts = bez(*it[1:5])
                    lay = "REF-UNDERLAY" if (it[1].y + it[4].y) / 2 <= 469 else "SHEET"
                    msp.add_lwpolyline([(TX(x), TY(y)) for x, y in pts], dxfattribs={"layer": lay}); kept += 1
                elif op == "qu":
                    q = it[1]
                    msp.add_lwpolyline([(TX(z.x), TY(z.y)) for z in (q.ul, q.ur, q.lr, q.ll)],
                                       close=True, dxfattribs={"layer": "REF-UNDERLAY"}); kept += 1
            except Exception:
                pass
    for t, ix, iy, h, ang, oy, tb in spans:
        lay = "SHEET" if oy > 469 else "REF-TEXT"
        msp.add_text(t, dxfattribs={"layer": lay, "height": h, "rotation": ang}).set_placement((ix, iy))

    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    out_doc.saveas(out)
    print(f"scale: {sx:.5f} x {sy:.5f} in/pt   kept:{kept}  frames-dropped:{frames}  text:{len(spans)}")
    print(f"wrote {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("-p", "--page", type=int, default=1)
    ap.add_argument("-o", "--out", default="dxf/reference.dxf")
    ap.add_argument("--sx", type=float, default=None, help="inches per point (X)")
    ap.add_argument("--sy", type=float, default=None, help="inches per point (Y)")
    ap.add_argument("--known-w-ft", type=float, default=58.0)
    ap.add_argument("--known-h-ft", type=float, default=38.0)
    a = ap.parse_args()
    convert(a.pdf, a.page, a.out, a.sx, a.sy, a.known_w_ft, a.known_h_ft)
