# A201 Baseline Import Notes

Import date: 2026-06-11

References:

- `docs/A201_IMPORT_INVENTORY.md`
- `reference/a201_old/a201_proposed_plan.dxf`
- `reference/a201_old/a201_proposed_plan.png`

## Import Strategy

The old A201 DXF was treated as a reference input only. The Design Factory YAML spec is now the source of truth for the imported architectural baseline.

The import was hand-curated from the semantic CAD layers identified in the inventory:

- `A-WALL-CONC` for the 696 in x 456 in exterior shell.
- `A-WALL` for the inner framed face and major partitions.
- `A-WALL-FIRE` for the maker/ADU fire separation wall.
- `A-ANNO-TEXT` and the PNG preview only as sanity checks for zone names and relationships.

No live dependency on the old DXF was added.

## Imported

Imported into `specs/design_spec.yaml`:

- Footprint: 696 in x 456 in.
- Exterior wall IDs:
  - `W-EXT-SOUTH`
  - `W-EXT-EAST`
  - `W-EXT-NORTH`
  - `W-EXT-WEST`
- Inner framed face:
  - `W-INNER-SOUTH`
  - `W-INNER-EAST`
  - `W-INNER-NORTH`
  - `W-INNER-WEST`
- Major interior partitions:
  - `W-FIRE-MAKER-ADU`
  - `W-SERVICE-CHASE`
  - `W-BATH-SOUTH`
  - `W-BATH-EAST`
  - `W-BATH-NORTH`
  - `W-BEDROOM-ANGLED`
  - `W-BEDROOM-EAST`
- Spaces/zones:
  - `ZONE_MAKER_SPACE`
  - `ZONE_ADU_LIVING`
  - `ZONE_ADU_KITCHEN`
  - `ZONE_ADU_BATH_LAUNDRY`
  - `ZONE_ADU_BEDROOM`

## Skipped

The following A201 content was intentionally not imported in this pass:

- Door swings and door opening graphics.
- Windows/glazing rectangles.
- Hatches and poche fills.
- Appliance labels and counter/fixture annotations.
- Room label text as geometry.
- Dimensions and title/sheet artifacts.
- PDF conversion underlay layers.
- Any DXF handles or entity ordering.

## Needs Human Review

- Confirm the kitchen zone boundary. The A201 plan shows kitchen/counter intent along the east side, but the YAML zone is approximate.
- Confirm whether the inner framed face should remain as wall placement references or only as background geometry.
- Confirm exact service chase intent and whether it should be modeled as one placement wall or a wall assembly.
- Confirm final ADU room boundaries before using them for device placement, load planning, or coordination.
- Confirm all sample electrical devices, circuits, and panel data. They remain placeholders.

## QCAD Inspection Checklist

Open the generated sheets in QCAD and check:

- The sheet background shows a 58 ft x 38 ft footprint.
- Exterior walls, inner framed face, fire wall, service chase, bath/laundry, and bedroom partitions are visible.
- E101 still shows receptacles, panel, circuit loop, homerun, title block, and legend.
- E102 still shows light, switch, control line, lighting homerun, title block, and legend.
- No old reference underlay clutter, door swings, window rectangles, hatches, appliance labels, or dimension/text debris appears as imported baseline geometry.
