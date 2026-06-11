# Syoshen Shop Electrical Report

- Project ID: `syoshen_shop`
- Building: `bldg_shop` A201 Proposed First-Floor Baseline
- Canonical drawing unit: `inches`
- Checks: `pass` with 12 warning(s)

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
- Device count: 11
- Circuit count: 3
- Sheets generated: `E101`, `E102`, `E201`

## Spaces/Zones

- `ZONE_MAKER_SPACE` Maker Space / Ceramics Studio (shop); note: Inferred from A201 wall geometry and room label; west of fire separation.; devices: `rec_west_01`, `rec_south_01`, `lt_center_01`, `sw_entry_01`, `eq_maker_equipment_01`
- `ZONE_ADU_LIVING` ADU Living Zone (adu_living); note: Living area inferred from A201 label; open relationship to kitchen should be reviewed.; devices: `rec_east_01`
- `ZONE_ADU_KITCHEN` ADU Kitchen Zone (kitchen); note: Approximate kitchen zone from A201 label/counter run; TODO verify exact design boundary.; devices: `rec_kitchen_counter_01`, `rec_kitchen_counter_02`, `eq_kitchen_refrigerator_01`, `eq_kitchen_range_01`
- `ZONE_ADU_BATH_LAUNDRY` ADU Bath / Laundry (bathroom_laundry); note: Inferred from A201 bath/laundry partitions.; devices: `eq_laundry_hpwd_01`
- `ZONE_ADU_BEDROOM` ADU Bedroom (bedroom); note: Inferred from A201 bedroom partitions; door opening is intentionally omitted.; devices: `none`

## Zone Electrical Program

- Zone membership tolerance for wall-mounted devices: 12 in inward probe before reporting a device outside all known zones.
- `ZONE_MAKER_SPACE` Maker Space / Ceramics Studio (shop); note: Inferred from A201 wall geometry and room label; west of fire separation.; devices: `rec_west_01`, `rec_south_01`, `lt_center_01`, `sw_entry_01`, `eq_maker_equipment_01`
  - receptacles: Draft general-use receptacles already shown on the west wall and south wall.; Add dedicated receptacles for maker workbenches, count and spacing TBD.
  - lighting: General ambient lighting draft remains centered in the maker space.
  - switching: Entry switch controls the center light as a draft placeholder.
  - equipment_loads: Dedicated maker equipment placeholder, load unknown.
  - todo: Confirm actual tools, benches, and any 240 V equipment needs.
- `ZONE_ADU_LIVING` ADU Living Zone (adu_living); note: Living area inferred from A201 label; open relationship to kitchen should be reviewed.; devices: `rec_east_01`
  - receptacles: Draft general receptacles around the living area perimeter.; Existing east-side receptacle remains a placeholder.
  - lighting: General living-area lighting remains a draft placeholder.
  - switching: Lighting switch intent remains tied to SW-1 for the current draft.
  - equipment_loads: None confirmed for the living zone.
  - todo: Confirm final furniture wall, TV, and media outlet strategy.
- `ZONE_ADU_KITCHEN` ADU Kitchen Zone (kitchen); note: Approximate kitchen zone from A201 label/counter run; TODO verify exact design boundary.; devices: `rec_kitchen_counter_01`, `rec_kitchen_counter_02`, `eq_kitchen_refrigerator_01`, `eq_kitchen_range_01`
  - receptacles: Draft counter receptacles along the east-side counter run.; Draft refrigerator receptacle placeholder.; Draft range receptacle / appliance feed placeholder.
  - lighting: Kitchen ambient lighting remains unresolved.
  - switching: Kitchen lighting switching intent TBD.
  - equipment_loads: Refrigerator load unknown.; Range load unknown.
  - todo: Confirm cabinet layout, appliance widths, and final circuit count.
- `ZONE_ADU_BATH_LAUNDRY` ADU Bath / Laundry (bathroom_laundry); note: Inferred from A201 bath/laundry partitions.; devices: `eq_laundry_hpwd_01`
  - receptacles: Draft bathroom receptacle count TBD.
  - lighting: Bath/laundry light fixture TBD.
  - switching: Local switch intent TBD.
  - equipment_loads: HP W/D placeholder load unknown.
  - todo: Confirm washer/dryer versus combo appliance and venting assumption.
- `ZONE_ADU_BEDROOM` ADU Bedroom (bedroom); note: Inferred from A201 bedroom partitions; door opening is intentionally omitted.; devices: `none`
  - receptacles: Draft bedroom receptacle count TBD.
  - lighting: Bedroom lighting TBD.
  - switching: Bedroom switch intent TBD.
  - equipment_loads: No dedicated equipment loads confirmed.
  - todo: Confirm closet use and wall-based furnishings before setting outlet count.

## Panels

- `pnl_main` Main Panel at (72, 384)

## Generated Sheets

- `E101` Power Plan: device types `receptacle`, `equipment`; circuits `ckt_receptacles_01`, `ckt_kitchen_receptacles_01`; frame 36 x 24 in; margin 0.5 in; title block `right`; date `2026-06-11`, scale `1/4" = 1'-0"`, status `Draft / Not for Construction`; legend symbols `panel`, `receptacle`, `equipment`, `homerun`; output `E101_power_plan.dxf`
- `E102` Lighting and Switching Plan: device types `light`, `switch`; circuits `ckt_lighting_01`; frame 36 x 24 in; margin 0.5 in; title block `right`; date `2026-06-11`, scale `1/4" = 1'-0"`, status `Draft / Not for Construction`; legend symbols `panel`, `light`, `switch`, `homerun`, `control_line`; output `E102_lighting_plan.dxf`
- `E201` Panel Schedule: panel schedule from full model; date `2026-06-11`, scale `Not to scale`, status `Draft / Not for Construction`; legend symbols `panel`, `homerun`; output `panel_schedule.md`

## Devices


### Equipment

- `eq_kitchen_refrigerator_01`; label `REF-1`; type `equipment`; circuit `none`; zone `ZONE_ADU_KITCHEN`; placement absolute `x`/`y`; resolved XY (666, 84) inches = (55'-6", 7'-0"); note: Draft refrigerator placeholder from A201 kitchen context.
- `eq_kitchen_range_01`; label `RANGE-1`; type `equipment`; circuit `none`; zone `ZONE_ADU_KITCHEN`; placement absolute `x`/`y`; resolved XY (666, 152) inches = (55'-6", 12'-8"); note: Draft range placeholder from A201 kitchen context.
- `eq_laundry_hpwd_01`; label `HP W/D-1`; type `equipment`; circuit `none`; zone `ZONE_ADU_BATH_LAUNDRY`; placement absolute `x`/`y`; resolved XY (520, 188) inches = (43'-4", 15'-8"); note: Draft HP W/D placeholder from A201 bath/laundry context.
- `eq_maker_equipment_01`; label `MKR-EQ-1`; type `equipment`; circuit `none`; zone `ZONE_MAKER_SPACE`; placement absolute `x`/`y`; resolved XY (236, 214) inches = (19'-8", 17'-10"); note: Draft maker-space equipment placeholder; actual machine list is not yet known.

### Light

- `lt_center_01`; label `LT-1`; type `light`; circuit `ckt_lighting_01` (P1-2); zone `ZONE_MAKER_SPACE`; placement absolute `x`/`y`; resolved XY (348, 264) inches = (29'-0", 22'-0"); load 40 W; controlled_by `SW-1` (`sw_entry_01`)

### Receptacle

- `rec_west_01`; label `REC-1`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); zone `ZONE_MAKER_SPACE`; placement absolute `x`/`y`; resolved XY (120, 96) inches = (10'-0", 8'-0"); height 1'-6"; load note: General-use receptacle load not assigned in v0.1.; note: West wall general-use receptacle.
- `rec_south_01`; label `REC-2`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); zone `ZONE_MAKER_SPACE`; placement wall `W-EXT-SOUTH`, along 27'-0" from start, 1'-0" interior; resolved XY (324, 12) inches = (27'-0", 1'-0"); height 1'-6"; load note: General-use receptacle load not assigned in v0.1.
- `rec_east_01`; label `REC-3`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); zone `ZONE_ADU_LIVING`; placement absolute `location`; resolved XY (552, 120) inches = (46'-0", 10'-0"); height 1'-6"; load note: General-use receptacle load not assigned in v0.1.
- `rec_kitchen_counter_01`; label `REC-4`; type `receptacle`; circuit `ckt_kitchen_receptacles_01` (P1-3); zone `ZONE_ADU_KITCHEN`; placement absolute `x`/`y`; resolved XY (666, 170) inches = (55'-6", 14'-2"); height 1'-6"; load note: Draft kitchen counter receptacle placeholder.; note: Draft counter receptacle near kitchen east wall run.
- `rec_kitchen_counter_02`; label `REC-5`; type `receptacle`; circuit `ckt_kitchen_receptacles_01` (P1-3); zone `ZONE_ADU_KITCHEN`; placement absolute `x`/`y`; resolved XY (666, 214) inches = (55'-6", 17'-10"); height 1'-6"; load note: Draft kitchen counter receptacle placeholder.; note: Draft counter receptacle near kitchen east wall run.

### Switch

- `sw_entry_01`; label `SW-1`; type `switch`; circuit `ckt_lighting_01` (P1-2); zone `ZONE_MAKER_SPACE`; placement absolute `x`/`y`; resolved XY (96, 156) inches = (8'-0", 13'-0"); height 4'-0"; controls `LT-1` (`lt_center_01`); note: Controls center light.

## Circuits

- `ckt_receptacles_01` P1-1: panel `pnl_main`, breaker 1; description General shop receptacles; voltage 120; poles 1; load unknown (unknown); devices in order `rec_west_01`, `rec_south_01`, `rec_east_01`; connection sequence `rec_west_01`, `rec_south_01`, `rec_east_01`; connection style `symbolic_loop`; homerun drawn yes, from `rec_west_01`; warnings: Circuit load is unknown (unknown)
- `ckt_kitchen_receptacles_01` P1-3: panel `pnl_main`, breaker 3; description Draft kitchen counter receptacles; voltage 120; poles 1; load unknown (unknown); devices in order `rec_kitchen_counter_01`, `rec_kitchen_counter_02`; connection sequence `rec_kitchen_counter_01`, `rec_kitchen_counter_02`; connection style `symbolic_loop`; homerun drawn yes, from `rec_kitchen_counter_01`; warnings: Circuit load is unknown (unknown)
- `ckt_lighting_01` P1-2: panel `pnl_main`, breaker 2; description Center light and entry switch; voltage 120; poles 1; load 40 VA (computed from device loads); devices in order `sw_entry_01`, `lt_center_01`; connection sequence `sw_entry_01`, `lt_center_01`; connection style `homerun_only`; homerun drawn yes, from `sw_entry_01`; warnings: none

## Panel Schedule

| Panel | Circuit | Breaker | Voltage | Poles | Description | Devices | Load | Load Source |
|---|---|---:|---:|---:|---|---|---:|---|
| `pnl_main` | `ckt_receptacles_01` | 1 | 120 | 1 | General shop receptacles | `rec_west_01`, `rec_south_01`, `rec_east_01` | unknown | unknown |
| `pnl_main` | `ckt_kitchen_receptacles_01` | 3 | 120 | 1 | Draft kitchen counter receptacles | `rec_kitchen_counter_01`, `rec_kitchen_counter_02` | unknown | unknown |
| `pnl_main` | `ckt_lighting_01` | 2 | 120 | 1 | Center light and entry switch | `sw_entry_01`, `lt_center_01` | 40 VA | computed from device loads |

## Generated Summary

- Device count: 11
- Circuit count: 3
- Warnings count: 12
- Output files:
  - `outputs/current/E101_power_plan.dxf`
  - `outputs/current/E102_lighting_plan.dxf`
  - `outputs/current/electrical_report.md`
  - `outputs/current/panel_schedule.md`
  - `outputs/current/electrical_review_worksheet.md`
  - `outputs/current/checks.json`
