"""
scripts/render_check.py — the QA loop. Renders a DXF to PNG so the geometry
can be VISUALLY verified. Claude draws blind; this is how it checks its work.
NEVER call a sheet "done" without rendering and looking at the result.

CLI:   python scripts/render_check.py dxf/a101_floor_plan.dxf
       python scripts/render_check.py FILE.dxf -o out.png --freeze SHEET REF-UNDERLAY
API:   from scripts.render_check import render
"""
import sys, pathlib, argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import ezdxf
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend


def render(dxf_path: str, png_path: str, freeze=(), dpi: int = 110, figsize=(16, 11)):
    doc = ezdxf.readfile(dxf_path)
    for lay in freeze:
        if lay in doc.layers:
            doc.layers.get(lay).off()
    msp = doc.modelspace()
    fig = plt.figure(figsize=figsize)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
    ctx = RenderContext(doc); ctx.set_current_layout(msp)
    Frontend(ctx, MatplotlibBackend(ax)).draw_layout(msp, finalize=True)
    pathlib.Path(png_path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png_path, dpi=dpi, facecolor="white")
    plt.close(fig)
    return png_path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dxf")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--freeze", nargs="*", default=[])
    a = ap.parse_args()
    out = a.out or str(pathlib.Path("previews") / (pathlib.Path(a.dxf).stem + ".png"))
    print("rendered ->", render(a.dxf, out, freeze=a.freeze))
