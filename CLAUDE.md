# CLAUDE.md — syoshen-shop

Instructions for Claude Code working in this repo. Read this first, every session.

## What this is
A model-driven 2D drafting pipeline for **33 Bryant Road, Cummington, MA** — an
adaptive-reuse building: basement woodshop + main-level ceramics studio + an
accessory dwelling unit (ADU). The owner (Keith) is a licensed architect and ICC
Master Code Professional. Output is a real permit set headed to the Cummington
building official, so precision and honesty about assumptions matter.

## The one rule that is not optional
**Always render a sheet to PNG and visually inspect it before calling it done.**
You draw blind; `scripts/render_check.py` is how you see your work. A sheet that
hasn't been rendered and looked at is not finished. After any change to geometry,
regenerate and re-render.

```bash
python sheets/a101_floor_plan.py --render      # generate + preview in one step
python scripts/render_check.py dxf/<file>.dxf  # render any DXF to previews/
```

## Architecture — work this way
- **`model/building.py` is the single source of truth for geometry.** Edit the
  data (dimensions, bay spacings, openings) there. Do NOT hand-place coordinates
  in sheet scripts.
- **Sheets are thin.** A sheet script picks a model, calls a `draw_*` method,
  saves, renders. See `sheets/a101_floor_plan.py` as the template.
- **`conventions.py` owns standards** — DXF version, units, layers, text heights.
  Change a standard once, regenerate everything.
- **`dxfkit.py`** wraps ezdxf into drawing-shaped helpers. Add helpers here, not
  inline in sheets.

To add a sheet: implement a `draw_<x>` method on `Building` (framing and
electrical are stubbed with `NotImplementedError`), then add a 15-line sheet
script mirroring A101.

## Conventions (enforced by code, summarized here)
- **Format:** ASCII DXF, **R2013**. **Units: inches** (`$INSUNITS=1`).
- **Origin:** (0,0) = outer lower-left corner of the building; +X = the 58' run,
  +Y = the 38' run.
- **Text:** stored at model size = plotted size × `PLOT_SCALE` (currently 48,
  i.e. 1/4"=1'-0"). Use `conventions.TEXT["note"|"room"|"title"]`.
- **Layers:** `A-WALL-CONC`, `A-WALL`, `A-COLS`, `A-FNDN`, `A-OPNG`, `A-DOOR`,
  `A-GRID`, `A-ANNO-*`, `S-*` (framing), `REF-*` / `SHEET` (imported PDFs).

## Reference underlays
`scripts/pdf_to_dxf.py` pulls a vector PDF sheet onto `REF-*` layers as a tracing
underlay. It calibrates scale off a known overall dimension and strips three
artifacts: the concrete stipple (10k tiny paths), invisible MTEXT frames, and the
sheet border. Use it to check the model against the original Simple City sheets,
then freeze `REF-*`.

```bash
python scripts/pdf_to_dxf.py source/33_Bryant_Road_Drawings.pdf -p 1 -o dxf/ref_a101.dxf
```

## Open assumptions — confirm with Keith, don't silently invent
Items in `model/building.py` tagged `[ASSUMED]` are guesses from the orientation
PDF and need confirmation; `[DWG]` items are read off the drawings. Currently
assumed: buttress size, drive-thru opening location/width, entry door location.

Bigger open questions live in `code-analysis/` (the code + electrical analysis).
The load-bearing ones: (1) are the shop/studio commercial or accessory — this
forks IRC vs IBC; (2) the principal-dwelling GFA that caps the ADU size; (3) kiln
nameplate amps. Surface these; don't paper over them.

## Git hygiene
- **Diff/version for real:** `source/` PDFs, `*.py`, `code-analysis/*.md`.
- **DXFs in `dxf/` are build artifacts** — CAD apps churn entity handles, so
  commit them as rollback snapshots, not for line-by-line diffs.
- `previews/*.png` are gitignored. Keep this repo separate from the BOBA repo.

## Don't
- Don't build geometry directly in sheet scripts.
- Don't skip the render-and-check step.
- Don't promote `[ASSUMED]` numbers to fact without asking.
- Don't reach for FreeCAD/IFC yet — 2D ezdxf is the current tier (see README roadmap).
