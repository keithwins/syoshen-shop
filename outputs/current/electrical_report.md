# Syoshen Shop E101 Electrical Report

- Project ID: `syoshen_shop`
- Sheet: `E101` Power Plan
- Building: `bldg_shop` Existing Shop Footprint
- Canonical drawing unit: `inches`
- Checks: `pass` with 0 warning(s)

## Panels

- `pnl_main` Main Panel at (72, 384)

## Devices


### Light

- `lt_center_01`; label `LT-1`; type `light`; circuit `ckt_lighting_01` (P1-2); placement absolute `x`/`y`; resolved XY (348, 264) inches = (29'-0", 22'-0"); load 40 W; controlled_by `SW-1` (`sw_entry_01`)

### Receptacle

- `rec_west_01`; label `REC-1`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); placement absolute `x`/`y`; resolved XY (120, 96) inches = (10'-0", 8'-0"); height 1'-6"; note: West wall general-use receptacle.
- `rec_south_01`; label `REC-2`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); placement wall `W-SOUTH`, along 27'-0" from start, 1'-0" interior; resolved XY (324, 12) inches = (27'-0", 1'-0"); height 1'-6"
- `rec_east_01`; label `REC-3`; type `receptacle`; circuit `ckt_receptacles_01` (P1-1); placement absolute `location`; resolved XY (552, 120) inches = (46'-0", 10'-0"); height 1'-6"

### Switch

- `sw_entry_01`; label `SW-1`; type `switch`; circuit `ckt_lighting_01` (P1-2); placement absolute `x`/`y`; resolved XY (96, 156) inches = (8'-0", 13'-0"); height 4'-0"; controls `LT-1` (`lt_center_01`); note: Controls center light.

## Circuits

- `ckt_receptacles_01` P1-1: panel `pnl_main`, breaker 1; devices in order `rec_west_01`, `rec_south_01`, `rec_east_01`; connection sequence `rec_west_01`, `rec_south_01`, `rec_east_01`; connection style `symbolic_loop`; homerun drawn yes, from `rec_west_01`; warnings: none
- `ckt_lighting_01` P1-2: panel `pnl_main`, breaker 2; devices in order `sw_entry_01`, `lt_center_01`; connection sequence `sw_entry_01`, `lt_center_01`; connection style `homerun_only`; homerun drawn yes, from `sw_entry_01`; warnings: none

## Generated Summary

- Device count: 5
- Circuit count: 2
- Warnings count: 0
- Output files:
  - `outputs/current/E101_power_plan.dxf`
  - `outputs/current/electrical_report.md`
  - `outputs/current/checks.json`
