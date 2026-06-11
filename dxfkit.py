"""
dxfkit.py — thin helpers over ezdxf so drawing code reads like drawing,
not like library calls. Every helper takes an explicit layer name from
conventions.LAYERS. Keeps the model/sheet code declarative.
"""
from __future__ import annotations
import math
import ezdxf
import conventions as C


def new_doc():
    """Create a document with our standard layers, text style and dim style."""
    doc = ezdxf.new(C.DXF_VERSION, setup=True)
    doc.header["$INSUNITS"] = C.INSUNITS
    for name, (color, ltype, desc) in C.LAYERS.items():
        lt = ltype if ltype in doc.linetypes else "CONTINUOUS"
        layer = doc.layers.add(name, color=color, linetype=lt)
        try:
            layer.description = desc
        except Exception:
            pass

    # A simple architectural dimension style (decimal feet-inches text).
    if "ARCH" not in doc.dimstyles:
        ds = doc.dimstyles.add("ARCH")
        ds.dxf.dimtxt = C.TEXT["dim"]
        ds.dxf.dimasz = C.TEXT["dim"] * 0.9   # tick / arrow size
        ds.dxf.dimexe = 3.0
        ds.dxf.dimexo = 3.0
        ds.dxf.dimgap = 2.0
        ds.dxf.dimtad = 1                      # text above the line
        ds.dxf.dimlunit = 4                    # 4 = architectural units
        ds.dxf.dimtih = 0
        ds.dxf.dimtoh = 0
        ds.dxf.dimblk = "ARCHTICK"
    return doc, doc.modelspace()


# ---- primitives -------------------------------------------------------------
def line(msp, p0, p1, layer):
    msp.add_line(p0, p1, dxfattribs={"layer": layer})

def polyline(msp, pts, layer, close=False):
    msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer})

def rect(msp, p0, p1, layer, close=True):
    x0, y0 = p0; x1, y1 = p1
    polyline(msp, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, close=close)

def circle(msp, center, radius, layer):
    msp.add_circle(center, radius, dxfattribs={"layer": layer})

def arc(msp, center, radius, a0, a1, layer):
    msp.add_arc(center, radius, a0, a1, dxfattribs={"layer": layer})

def text(msp, s, insert, height, layer, rotation=0.0, align=None):
    t = msp.add_text(s, dxfattribs={"layer": layer, "height": height, "rotation": rotation})
    if align:  # e.g. "MIDDLE_CENTER"
        t.set_placement(insert, align=ezdxf.enums.TextEntityAlignment[align])
    else:
        t.set_placement(insert)
    return t

def hatch_rect(msp, p0, p1, layer, pattern="ANSI31", scale=8.0):
    """Solid-ish poche: hatch a simple rectangle (no islands -> robust)."""
    x0, y0 = p0; x1, y1 = p1
    h = msp.add_hatch(dxfattribs={"layer": layer})
    h.paths.add_polyline_path(
        [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], is_closed=True)
    try:
        h.set_pattern_fill(pattern, scale=scale)
    except Exception:
        h.set_solid_fill(color=C.LAYERS[layer][0])
    return h

def linear_dim(msp, p1, p2, base, layer="A-ANNO-DIMS", angle=0.0):
    """Add and render a linear dimension. Wrapped so a failure never kills a sheet."""
    try:
        dim = msp.add_linear_dim(
            base=base, p1=p1, p2=p2, angle=angle,
            dimstyle="ARCH", dxfattribs={"layer": layer})
        dim.render()
    except Exception as e:        # pragma: no cover
        print(f"  [dim skipped: {e}]")
