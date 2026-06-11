# Syoshen Shop Electrical Report

- Project ID: `syoshen_shop`
- Building: `bldg_shop` A201 Proposed First-Floor Baseline
- Canonical drawing unit: `inches`
- Checks: `warning` with 3 warning(s)

## Project Baseline

- Footprint: 696 in x 456 in (58'-0" x 38'-0")
- Wall IDs: `W-EXT-SOUTH`, `W-EXT-EAST`, `W-EXT-NORTH`, `W-EXT-WEST`, `W-INNER-SOUTH`, `W-INNER-EAST`, `W-INNER-NORTH`, `W-INNER-WEST`, `W-FIRE-MAKER-ADU`, `W-SERVICE-CHASE`, `W-BATH-SOUTH`, `W-BATH-EAST`, `W-BATH-NORTH`, `W-BEDROOM-ANGLED`, `W-BEDROOM-EAST`
- Background layers rendered: `A-DOOR`, `A-GLAZ`, `A-OPNG`, `A-WALL`, `A-WALL-CONC`, `A-WALL-FIRE`
- Spaces/zones:
  - `ZONE_MAKER_SPACE` Maker Space / Ceramics Studio (shop): Inferred from A201 wall geometry and room label; west of fire separation.
  - `ZONE_ADU_LIVING` ADU Living Zone (adu_living): Living area inferred from A201 label; open relationship to kitchen should be reviewed.
  - `ZONE_ADU_KITCHEN` ADU Kitchen Zone (kitchen): Approximate kitchen zone from A201 label/counter run; TODO verify exact design boundary.
  - `ZONE_ADU_BATH_LAUNDRY` ADU Bath / Laundry (bathroom_laundry): Inferred from A201 bath/laundry partitions.
  - `ZONE_ADU_BEDROOM` ADU Bedroom (bedroom): Inferred from A201 bedroom partitions; door opening is intentionally omitted.
- Panels: `pnl_main`
- Device count: 5
- Circuit count: 2
- Sheets generated: `E101`, `E102`, `E201`

## Spaces/Zones

- `ZONE_MAKER_SPACE` Maker Space / Ceramics Studio (shop); note: Inferred from A201 wall geometry and room label; west of fire separation.; devices: `rec_west_01`, `lt_center_01`, `sw_entry_01`
- `ZONE_ADU_LIVING` ADU Living Zone (adu_living); note: Living area inferred from A201 label; open relationship to kitchen should be reviewed.; devices: `rec_east_01`
- `ZONE_ADU_KITCHEN` ADU Kitchen Zone (kitchen); note: Approximate kitchen zone from A201 label/counter run; TODO verify exact design boundary.; devices: `none`
- `ZONE_ADU_BATH_LAUNDRY` ADU Bath / Laundry (bathroom_laundry); note: Inferred from A201 bath/laundry partitions.; devices: `none`
- `ZONE_ADU_BEDROOM` ADU Bedroom (bedroom); note: Inferred from A201 bedroom partitions; door opening is intentionally omitted.; devices: `none`

## Panels

- `pnl_main` Main Panel at (72, 384)

## Generated Sheets

- `E101` Power Plan: device types `receptacle`; circuits `ckt_receptacles_01`; frame 36 x 24 in; margin 0.5 in; title block `right`; date `2026-06-11`, scale `1/4" = 1'-0"`, status `Draft / Not for Construction`; legend symbols `panel`, `receptacle`, `homerun`; output `E101_power_plan.dxf`
- `E102` Lighting and Switching Plan: device types `light`, `switch`; circuits `ckt_lighting_01`; frame 36 x 24 in; margin 0.5 in; title block `right`; date `2026-06-11`, scale `1/4" = 1'-0"`, status `Draft / Not for Construction`; legend symbols `panel`, `light`, `switch`, `homerun`, `control_line`; output `E102_lighting_plan.dxf`
- `E201` Panel Schedule: panel schedule from full model; date `2026-06-11`, scale `Not to scale`, status `Draft / Not for Construction`; legend symbols `panel`, `homerun`; output `panel_schedule.md`

## Devices


### Light

- `lt_center_01`; label `LT-1`; type `light`; circuit `ckt_lighting_01` (P1-2); zone `ZONE_MAKER_SPACE`; placement absolute `x`/`y`; resolved XY (348, 264) inches = (29'-0", 22'-0"); load 40 W; controlled_by `SW-1` (`sw_entry_01`)

### Receptacle

- `rec_west_01`; label `REC-1`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); zone `ZONE_MAKER_SPACE`; placement absolute `x`/`y`; resolved XY (120, 96) inches = (10'-0", 8'-0"); height 1'-6"; load note: General-use receptacle load not assigned in v0.1.; note: West wall general-use receptacle.
- `rec_south_01`; label `REC-2`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); zone `unknown`; placement wall `W-EXT-SOUTH`, along 27'-0" from start, 1'-0" interior; resolved XY (324, 12) inches = (27'-0", 1'-0"); height 1'-6"; load note: General-use receptacle load not assigned in v0.1.
- `rec_east_01`; label `REC-3`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); zone `ZONE_ADU_LIVING`; placement absolute `location`; resolved XY (552, 120) inches = (46'-0", 10'-0"); height 1'-6"; load note: General-use receptacle load not assigned in v0.1.

### Switch

- `sw_entry_01`; label `SW-1`; type `switch`; circuit `ckt_lighting_01` (P1-2); zone `ZONE_MAKER_SPACE`; placement absolute `x`/`y`; resolved XY (96, 156) inches = (8'-0", 13'-0"); height 4'-0"; controls `LT-1` (`lt_center_01`); note: Controls center light.

## Circuits

- `ckt_receptacles_01` P1-1: panel `pnl_main`, breaker 1; description General shop receptacles; voltage 120; poles 1; load unknown (unknown); devices in order `rec_west_01`, `rec_south_01`, `rec_east_01`; connection sequence `rec_west_01`, `rec_south_01`, `rec_east_01`; connection style `symbolic_loop`; homerun drawn yes, from `rec_west_01`; warnings: Circuit load is unknown (unknown)
- `ckt_lighting_01` P1-2: panel `pnl_main`, breaker 2; description Center light and entry switch; voltage 120; poles 1; load 40 VA (computed from device loads); devices in order `sw_entry_01`, `lt_center_01`; connection sequence `sw_entry_01`, `lt_center_01`; connection style `homerun_only`; homerun drawn yes, from `sw_entry_01`; warnings: none

## Panel Schedule

| Panel | Circuit | Breaker | Voltage | Poles | Description | Devices | Load | Load Source |
|---|---|---:|---:|---:|---|---|---:|---|
| `pnl_main` | `ckt_receptacles_01` | 1 | 120 | 1 | General shop receptacles | `rec_west_01`, `rec_south_01`, `rec_east_01` | unknown | unknown |
| `pnl_main` | `ckt_lighting_01` | 2 | 120 | 1 | Center light and entry switch | `sw_entry_01`, `lt_center_01` | 40 VA | computed from device loads |

## Generated Summary

- Device count: 5
- Circuit count: 2
- Warnings count: 3
- Output files:
  - `outputs/current/E101_power_plan.dxf`
  - `outputs/current/E102_lighting_plan.dxf`
  - `outputs/current/electrical_report.md`
  - `outputs/current/panel_schedule.md`
  - `outputs/current/checks.json`
