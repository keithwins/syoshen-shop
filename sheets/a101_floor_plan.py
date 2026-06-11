"""
sheets/a101_floor_plan.py — generate the A101 floor plan FROM the model.

Run:  python sheets/a101_floor_plan.py
Out:  dxf/a101_floor_plan.dxf   (+ previews/a101_floor_plan.png if --render)

This script is intentionally thin: all geometry lives in model/building.py.
A sheet = pick a model, call a draw_* method, save. Always render & check.
"""
import sys, pathlib, argparse
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import dxfkit as K
from model.building import Building

OUT = ROOT / "dxf" / "a101_floor_plan.dxf"
PNG = ROOT / "previews" / "a101_floor_plan.png"


def main(render: bool):
    doc, msp = K.new_doc()
    Building().draw_plan(msp)
    OUT.parent.mkdir(exist_ok=True)
    doc.saveas(OUT)
    print(f"wrote {OUT.relative_to(ROOT)}  ({len(list(msp))} entities)")
    if render:
        from scripts.render_check import render as render_dxf
        render_dxf(str(OUT), str(PNG))
        print(f"wrote {PNG.relative_to(ROOT)}  <- open & verify before committing")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true", help="also write a PNG preview")
    main(ap.parse_args().render)
