# Syoshen Shop E101 Electrical Report

- Project ID: `syoshen_shop`
- Sheet: `E101` Power Plan
- Building: `bldg_shop` Existing Shop Footprint
- Canonical drawing unit: `inches`
- Checks: `pass` with 0 warning(s)

## Panels

- `pnl_main` Main Panel at (72, 384)

## Devices

- `rec_west_01` receptacle R1: resolved XY (120, 96) inches = (10'-0", 8'-0")
- `rec_south_01` receptacle R2: wall `W-SOUTH`, along 27'-0" from start, 1'-0" interior; resolved XY (324, 12) inches = (27'-0", 1'-0")
- `rec_east_01` receptacle R3: resolved XY (552, 120) inches = (46'-0", 10'-0")
- `lt_center_01` light L1: resolved XY (348, 264) inches = (29'-0", 22'-0")
- `sw_entry_01` switch S1: resolved XY (96, 156) inches = (8'-0", 13'-0")

## Circuits

- `ckt_receptacles_01` P1-1: panel `pnl_main`, breaker 1, devices `rec_west_01`, `rec_south_01`, `rec_east_01`
- `ckt_lighting_01` P1-2: panel `pnl_main`, breaker 2, devices `sw_entry_01`, `lt_center_01`

## Generated Summary

- Device count: 5
- Circuit count: 2
- Warnings count: 0
- Output files:
  - `outputs/current/E101_power_plan.dxf`
  - `outputs/current/electrical_report.md`
  - `outputs/current/checks.json`
