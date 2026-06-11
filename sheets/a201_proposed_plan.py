"""
sheets/a201_proposed_plan.py — proposed 1st floor plan (schematic program).

Run:  python sheets/a201_proposed_plan.py
Out:  dxf/a201_proposed_plan.dxf   (+ previews/a201_proposed_plan.png if --render)
"""
import sys, pathlib, argparse
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import dxfkit as K
from model.building import Building

OUT = ROOT / "dxf" / "a201_proposed_plan.dxf"
PNG = ROOT / "previews" / "a201_proposed_plan.png"


def main(render: bool):
    doc, msp = K.new_doc()
    Building().draw_proposed_plan(msp)
    OUT.parent.mkdir(exist_ok=True)
    doc.saveas(OUT)
    print(f"wrote {OUT.relative_to(ROOT)}  ({len(list(msp))} entities)")
    if render:
        from scripts.render_check import render as render_dxf
        render_dxf(str(OUT), str(PNG))
        print(f"wrote {PNG.relative_to(ROOT)}  <- open & verify before committing")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    main(ap.parse_args().render)
