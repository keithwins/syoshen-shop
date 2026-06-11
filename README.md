# syoshen-shop

Model-driven 2D drafting for **33 Bryant Road, Cummington, MA** — a basement
woodshop + main-level ceramics studio + accessory dwelling unit (ADU), adaptive
reuse of an existing concrete structure.

Drawings are generated **from a building model** (`model/building.py`), not drawn
by hand, so a change to one number regenerates every sheet consistently. The
output format is **ASCII DXF (R2013, inches)** — native to QCAD, scriptable from
Claude Code, and diffable in git.

## Quickstart
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python sheets/a101_floor_plan.py --render        # -> dxf/ + previews/
python scripts/pdf_to_dxf.py source/33_Bryant_Road_Drawings.pdf -p 1 -o dxf/ref_a101.dxf
```
Open `dxf/a101_floor_plan.dxf` in QCAD; open the reference underlay alongside to
check the model against the original Simple City sheet.

## Design Factory v0.1

Build the Syoshen Shop electrical vertical slice from the default spec:
```bash
python scripts/build_design_factory.py --spec specs/design_spec.yaml
```

This reads `specs/design_spec.yaml` and writes:
- `outputs/current/E101_power_plan.dxf`
- `outputs/current/electrical_report.md`
- `outputs/current/checks.json`

To use a different spec file:
```bash
python scripts/build_design_factory.py --spec path/to/design_spec.yaml
```

## Layout
```
conventions.py        standards: DXF version, units, layers, text heights
dxfkit.py             ezdxf helpers (drawing-shaped, layer-aware)
model/building.py     33 Bryant as DATA + draw_plan() (the source of truth)
sheets/               thin scripts: pick a model, draw, save, render
scripts/
  pdf_to_dxf.py       PDF -> DXF reference underlay (calibrate, de-stipple, de-frame)
  render_check.py     DXF -> PNG  (the visual QA loop)
source/               original PDFs (input of record)
dxf/                  generated DXFs (build artifacts)
previews/             rendered PNGs (gitignored)
code-analysis/        code + electrical analysis (markdown)
```

## How it works
A sheet is: pick a `Building`, call a `draw_*` method, save, render. All geometry
lives in the model; sheets stay ~15 lines. The model holds 33 Bryant as numbers —
58'×38' envelope, 12"/10" concrete walls, the 3-1/2" cellulose gap + 2x4 framing,
the 4-bay column grid (13'-6" / 15'-8" / 15'-4" / 13'-6"), lally columns on 36"
footings, buttresses, grade steps, openings — each tagged `[DWG]` (off the
drawings) or `[ASSUMED]` (needs confirmation).

**The QA rule:** always render to PNG and look before declaring a sheet done.
Baked into the workflow on purpose — quality comes from the visual check.

## Conventions
| Thing | Value |
|---|---|
| DXF version | R2013, ASCII |
| Units | inches (`$INSUNITS=1`) |
| Origin | outer lower-left corner; +X = 58' run, +Y = 38' run |
| Plot scale | 1/4" = 1'-0" (`PLOT_SCALE=48`) |
| Text | model height = plotted × plot scale; `note` 4.5", `room` 6", `title` 9" |
| Layers | `A-WALL-CONC`, `A-WALL`, `A-COLS`, `A-FNDN`, `A-OPNG`, `A-DOOR`, `A-GRID`, `A-ANNO-*`, `S-*`, `REF-*`, `SHEET` |

## Roadmap
- **Now — ezdxf 2D.** Plan done. Next: framing (A102) and electrical (A103/E-*)
  as `draw_framing` / `draw_electrical` on the same model.
- **Next — model-derived sheets.** Sections and elevations from the grade-step
  data; the electrical one-line and panel schedules from the load model.
- **Later — FreeCAD or IFC** (ifcopenshell), if/when true parametric 3D or open
  BIM is worth it. Both scriptable headless. Heavier; only when 2D stops paying off.

## Git
Version the inputs for real: `source/`, the `*.py`, `code-analysis/`. Treat the
DXFs in `dxf/` as rollback snapshots (CAD apps rewrite entity handles, so their
diffs are noise). Keep this repo separate from the BOBA corpus.

See `CLAUDE.md` for Claude Code working instructions.
