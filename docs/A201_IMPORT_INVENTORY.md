# A201 Import Inventory

Reconnaissance date: 2026-06-11

Reference directory: `reference/a201_old/`

This is an inventory only. No Design Factory spec or generator changes are implied by this document.

## Files Found

| File | Size | What it appears to be |
| --- | ---: | --- |
| `a201_proposed_plan.dxf` | 67,939 bytes | Primary proposed first-floor plan DXF. It contains clean architectural layers and a small number of semantic CAD entities. |
| `a201_proposed_plan.png` | 18,864 bytes | PNG preview of the A201 proposed plan, 748 x 528 pixels, RGBA. Useful as a visual sanity check. |
| `pdf_to_dxf.py` | 7,576 bytes | PDF/vector conversion utility. It converts PDF drawing primitives into reference underlay layers, not reusable architectural generation logic. |

## DXF Summary

Primary DXF: `reference/a201_old/a201_proposed_plan.dxf`

- DXF version: `AC1027` / AutoCAD 2013
- `$INSUNITS`: `1`, which indicates inches
- Overall model extents, including labels below the plan:
  - min: `(0.0, -36.068)`
  - max: `(696.0, 456.0)`
  - width: `696.0`
  - height: `492.068`
- Plan geometry extents appear to align with the known 58 ft x 38 ft building footprint:
  - footprint width: `696 in`
  - footprint depth: `456 in`

The negative Y extent is from annotation below the plan, not from the building footprint.

## DXF Layers

| Layer | Color | Linetype | Entity count | Likely meaning |
| --- | ---: | --- | ---: | --- |
| `0` | 7 | Continuous | 0 | Default layer, unused |
| `Defpoints` | 7 | Continuous | 0 | CAD default layer, unused |
| `A-WALL-CONC` | 8 | CONTINUOUS | 6 | Exterior concrete wall outlines and hatches |
| `A-WALL` | 7 | CONTINUOUS | 10 | Framed wall lines/partitions and service wall |
| `A-WALL-FIRE` | 1 | CONTINUOUS | 1 | Maker/ADU fire separation wall |
| `A-COLS` | 1 | CONTINUOUS | 0 | Column layer present but unused in this A201 DXF |
| `A-FNDN` | 30 | CONTINUOUS | 0 | Foundation layer present but unused in this A201 DXF |
| `A-OPNG` | 4 | CONTINUOUS | 6 | Openings, including doors/windows/shower opening markers |
| `A-DOOR` | 3 | CONTINUOUS | 10 | Door leaves and swing arcs |
| `A-GLAZ` | 4 | CONTINUOUS | 5 | Window/glazing openings |
| `A-GRID` | 5 | CENTER | 0 | Grid layer present but unused in this A201 DXF |
| `A-ANNO-TEXT` | 2 | CONTINUOUS | 15 | Room labels, fixture/appliance labels, and wall notes |
| `A-ANNO-DIMS` | 6 | CONTINUOUS | 0 | Dimension layer present but unused in this A201 DXF |
| `A-ANNO-NOTE` | 2 | CONTINUOUS | 0 | Note layer present but unused in this A201 DXF |
| `S-BEAM` | 1 | CONTINUOUS | 0 | Structural layer present but unused in this A201 DXF |
| `S-JOIST` | 8 | CONTINUOUS | 0 | Structural layer present but unused in this A201 DXF |
| `REF-UNDERLAY` | 8 | CONTINUOUS | 0 | PDF conversion underlay layer present but unused |
| `REF-TEXT` | 8 | CONTINUOUS | 0 | PDF conversion text layer present but unused |
| `SHEET` | 8 | CONTINUOUS | 0 | PDF conversion sheet layer present but unused |

## Entity Counts

### Counts by Entity Type

| Entity type | Count |
| --- | ---: |
| `ARC` | 5 |
| `HATCH` | 4 |
| `LINE` | 5 |
| `LWPOLYLINE` | 24 |
| `TEXT` | 15 |

Total modelspace entities: 53

### Counts by Layer and Type

| Layer | Entity type | Count |
| --- | --- | ---: |
| `A-ANNO-TEXT` | `TEXT` | 15 |
| `A-DOOR` | `ARC` | 5 |
| `A-DOOR` | `LINE` | 5 |
| `A-GLAZ` | `LWPOLYLINE` | 5 |
| `A-OPNG` | `LWPOLYLINE` | 6 |
| `A-WALL` | `LWPOLYLINE` | 10 |
| `A-WALL-CONC` | `HATCH` | 4 |
| `A-WALL-CONC` | `LWPOLYLINE` | 2 |
| `A-WALL-FIRE` | `LWPOLYLINE` | 1 |

## Layer Extents

| Layer | Min X | Min Y | Max X | Max Y | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| `A-WALL-CONC` | 0.0 | 0.0 | 696.0 | 456.0 | Exterior shell footprint |
| `A-WALL` | 13.5 | 15.5 | 682.5 | 440.5 | Inner framed face and major partitions |
| `A-WALL-FIRE` | 435.5 | 19.0 | 439.0 | 437.0 | Full-depth maker/ADU separation wall |
| `A-OPNG` | 375.5 | 0.0 | 696.0 | 413.0 | Door/window/opening rectangles |
| `A-DOOR` | 375.5 | 19.0 | 679.0 | 413.0 | Door swings and leaves |
| `A-GLAZ` | 53.0 | 0.0 | 547.0 | 456.0 | Window/glazing openings |
| `A-ANNO-TEXT` | 161.7651 | -36.068 | 670.034 | 344.0 | Room labels and notes, including labels below footprint |

## Likely Architectural Content

Likely wall layers:

- `A-WALL-CONC`: exterior concrete wall shell. This is the strongest source for the footprint.
- `A-WALL`: inner framed wall face, service wall, bathroom/bedroom partitions, and non-fire interior partitions.
- `A-WALL-FIRE`: maker/ADU fire separation wall.

Likely opening layers:

- `A-OPNG`: wall openings and fixture/opening rectangles. Use carefully; not all `A-OPNG` entities are baseline wall geometry.
- `A-DOOR`: door leaves and swing arcs. Useful for visual confirmation, but not required for the first clean YAML baseline unless door metadata is added later.
- `A-GLAZ`: window/glazing openings. Useful for future architectural context, but not needed for the requested electrical baseline import.

Likely annotation/dimension layers:

- `A-ANNO-TEXT`: contains room labels and notes such as `BEDROOM`, `LIVING`, `BATH / LAUNDRY`, `KITCHEN`, `MAKER SPACE / CERAMICS STUDIO`, `2x4 FIRE WALL`, and appliance/fixture labels.
- `A-ANNO-DIMS`: present but unused.
- `A-ANNO-NOTE`: present but unused.

## Clean CAD vs PDF-Derived Linework

The DXF appears to be clean semantic CAD, not raw PDF-derived linework.

Reasons:

- The entity count is low: 53 modelspace entities.
- Wall, opening, door, glazing, and annotation content is separated into meaningful `A-*` layers.
- There are no entities on the `REF-UNDERLAY`, `REF-TEXT`, or `SHEET` layers that `pdf_to_dxf.py` would produce.
- The wall geometry is represented as coherent polylines/hatches, not thousands of tiny fragmented PDF paths.
- The DXF extents align exactly with the known 696 in x 456 in building footprint, with only annotation extending below Y=0.

The reference directory includes a PDF conversion script, and the DXF layer table includes the converter's `REF-*` and `SHEET` layer names, but this specific DXF does not appear to be a raw converter output.

## PNG Visual Sanity Check

PNG preview: `reference/a201_old/a201_proposed_plan.png`

The PNG shows:

- A rectangular 58 ft x 38 ft building shell.
- Maker space / ceramics studio occupying the larger west/left portion.
- ADU occupying the east/right portion, labeled `ADU (20' x 36')`.
- A full-depth red separation wall between maker space and ADU.
- A narrow service/chase wall immediately east/right of the separation wall.
- ADU spaces identifiable as living, kitchen, bath/laundry, and bedroom.
- Door swings and windows shown visually.
- Appliance/fixture labels such as shower, HP W/D, refrigerator, range, sink, and counter.

For YAML baseline translation, the PNG should be used only to confirm that extracted wall/spatial relationships make visual sense. It should not be traced manually unless the DXF geometry is ambiguous.

## `pdf_to_dxf.py` Assessment

`reference/a201_old/pdf_to_dxf.py` is conversion logic only.

It:

- Opens a source PDF with PyMuPDF.
- Calibrates drawing scale against known 58 ft x 38 ft dimensions.
- Converts PDF line, rectangle, curve, and quad primitives into DXF entities.
- Places imported geometry on `REF-UNDERLAY`, `REF-TEXT`, and `SHEET` layers.
- Drops tiny stipple paths and likely text-frame rectangles.
- Writes a reference underlay DXF.

It does not contain reusable generation logic for the A201 proposed plan itself. It is useful for understanding possible PDF-derived debris and layer naming, but it should not be treated as the source of architectural semantics.

## Recommended Translation Path

Safest path for translating A201 into `specs/design_spec.yaml` later:

1. Use `a201_proposed_plan.dxf` as the primary geometry source.
2. Treat units as inches.
3. Extract only these clean baseline elements:
   - footprint from `A-WALL-CONC` extents: 696 in x 456 in.
   - exterior wall IDs from the outer shell: south, east, north, west.
   - inner framed face from `A-WALL` rectangular wall loops, if needed for usable interior placement references.
   - major interior partitions from `A-WALL` and `A-WALL-FIRE`.
   - spaces/zones inferred from major partitions and confirmed against `A-ANNO-TEXT` room labels.
4. Assign stable YAML IDs manually, rather than preserving DXF handles or generated entity order.
5. Do not import:
   - room label text as geometry.
   - appliance labels and counter/fixture annotations.
   - door swings.
   - window rectangles unless a future architectural baseline explicitly needs openings.
   - dimension layers or title/sheet artifacts.
   - unused `REF-*` or `SHEET` conversion layers.
6. Use the PNG only as a visual check after the YAML baseline is drafted.

Suggested stable wall ID families for a future import:

- `W-EXT-SOUTH`, `W-EXT-EAST`, `W-EXT-NORTH`, `W-EXT-WEST` for exterior shell walls.
- `W-INNER-SOUTH`, `W-INNER-EAST`, `W-INNER-NORTH`, `W-INNER-WEST` for the inner framed face if included.
- `W-FIRE-MAKER-ADU` for the full-depth separation wall.
- `W-SERVICE-CHASE` for the narrow service/chase partition.
- `W-BATH-SOUTH`, `W-BATH-EAST`, `W-BATH-NORTH` for the bath/laundry partitions.
- `W-BEDROOM-ANGLED`, `W-BEDROOM-EAST` for the bedroom partitions.

Suggested space/zone IDs for a future import:

- `ZONE_MAKER_SPACE`
- `ZONE_ADU_LIVING`
- `ZONE_ADU_KITCHEN` if separated from living later
- `ZONE_ADU_BATH_LAUNDRY`
- `ZONE_ADU_BEDROOM`

The first YAML import should be hand-curated from the semantic layers above. Avoid automated bulk import of every DXF entity.
