# Syoshen Shop Electrical Review Worksheet

Use this worksheet to record the first-pass electrical decisions zone by zone. This is a review aid, not a final design record.

## Top Summary

- Total devices: 11
- Total circuits: 3
- Total equipment placeholders: 4
- Unresolved load count: 6 (4 equipment placeholders + 2 circuits)
- Draft/TODO count: 5 zones with unresolved program text

## ZONE_MAKER_SPACE - Maker Space / Ceramics Studio (shop)

- Current devices: `rec_west_01`, `rec_south_01`, `lt_center_01`, `sw_entry_01`, `eq_maker_equipment_01`
- Current circuits serving this zone: `ckt_receptacles_01`, `ckt_lighting_01`
- Draft program notes:
  - receptacles:
    - Draft general-use receptacles already shown on the west wall and south wall.
    - Add dedicated receptacles for maker workbenches, count and spacing TBD.
  - lighting:
    - General ambient lighting draft remains centered in the maker space.
  - switching:
    - Entry switch controls the center light as a draft placeholder.
  - equipment_loads:
    - Dedicated maker equipment placeholder, load unknown.
  - todo:
    - Confirm actual tools, benches, and any 240 V equipment needs.
- Known unknowns / TODOs:
  - Zone note: Inferred from A201 wall geometry and room label; west of fire separation.
  - Confirm actual tools, benches, and any 240 V equipment needs.
- Equipment placeholders:
  - `eq_maker_equipment_01` `MKR-EQ-1` (equipment); load unknown
- Load unknowns:
  - `eq_maker_equipment_01` `MKR-EQ-1` load unknown
  - `ckt_receptacles_01` load unknown (unknown)
- Questions for human review:
  - What equipment actually belongs in this zone?
  - What tools, benches, or work areas need power?
  - Any 240 V loads?
  - Any dedicated circuits required by design intent?
  - Preferred switch locations?
  - Preferred receptacle locations?
  - Should any placeholder be deleted?
- Suggested next data to provide (questions, not decisions):
  - What equipment actually belongs in this zone?
  - What tools, benches, or work areas need power?
  - Any 240 V loads?

## ZONE_ADU_LIVING - ADU Living Zone (adu_living)

- Current devices: `rec_east_01`
- Current circuits serving this zone: `ckt_receptacles_01`
- Draft program notes:
  - receptacles:
    - Draft general receptacles around the living area perimeter.
    - Existing east-side receptacle remains a placeholder.
  - lighting:
    - General living-area lighting remains a draft placeholder.
  - switching:
    - Lighting switch intent remains tied to SW-1 for the current draft.
  - equipment_loads:
    - None confirmed for the living zone.
  - todo:
    - Confirm final furniture wall, TV, and media outlet strategy.
- Known unknowns / TODOs:
  - Zone note: Living area inferred from A201 label; open relationship to kitchen should be reviewed.
  - Confirm final furniture wall, TV, and media outlet strategy.
- Equipment placeholders:
  - `none`
- Load unknowns:
  - `ckt_receptacles_01` load unknown (unknown)
- Questions for human review:
  - What equipment actually belongs in this zone?
  - Any media, TV, or furniture-wall outlet priorities?
  - Any 240 V loads?
  - Any dedicated circuits required by design intent?
  - Preferred switch locations?
  - Preferred receptacle locations?
  - Should any placeholder be deleted?
- Suggested next data to provide (questions, not decisions):
  - What equipment actually belongs in this zone?
  - Any media, TV, or furniture-wall outlet priorities?
  - Any 240 V loads?

## ZONE_ADU_KITCHEN - ADU Kitchen Zone (kitchen)

- Current devices: `rec_kitchen_counter_01`, `rec_kitchen_counter_02`, `eq_kitchen_refrigerator_01`, `eq_kitchen_range_01`
- Current circuits serving this zone: `ckt_kitchen_receptacles_01`
- Draft program notes:
  - receptacles:
    - Draft counter receptacles along the east-side counter run.
    - Draft refrigerator receptacle placeholder.
    - Draft range receptacle / appliance feed placeholder.
  - lighting:
    - Kitchen ambient lighting remains unresolved.
  - switching:
    - Kitchen lighting switching intent TBD.
  - equipment_loads:
    - Refrigerator load unknown.
    - Range load unknown.
  - todo:
    - Confirm cabinet layout, appliance widths, and final circuit count.
- Known unknowns / TODOs:
  - Zone note: Approximate kitchen zone from A201 label/counter run; TODO verify exact design boundary.
  - Confirm cabinet layout, appliance widths, and final circuit count.
- Equipment placeholders:
  - `eq_kitchen_refrigerator_01` `REF-1` (equipment); load unknown
  - `eq_kitchen_range_01` `RANGE-1` (equipment); load unknown
- Load unknowns:
  - `eq_kitchen_refrigerator_01` `REF-1` load unknown
  - `eq_kitchen_range_01` `RANGE-1` load unknown
  - `ckt_kitchen_receptacles_01` load unknown (unknown)
- Questions for human review:
  - What equipment actually belongs in this zone?
  - Which appliances are real versus placeholder?
  - Any 240 V loads?
  - Any dedicated circuits required by design intent?
  - Preferred switch locations?
  - Preferred receptacle locations?
  - Should any placeholder be deleted?
- Suggested next data to provide (questions, not decisions):
  - What equipment actually belongs in this zone?
  - Which appliances are real versus placeholder?
  - Any 240 V loads?

## ZONE_ADU_BATH_LAUNDRY - ADU Bath / Laundry (bathroom_laundry)

- Current devices: `eq_laundry_hpwd_01`
- Current circuits serving this zone: `none`
- Draft program notes:
  - receptacles:
    - Draft bathroom receptacle count TBD.
  - lighting:
    - Bath/laundry light fixture TBD.
  - switching:
    - Local switch intent TBD.
  - equipment_loads:
    - HP W/D placeholder load unknown.
  - todo:
    - Confirm washer/dryer versus combo appliance and venting assumption.
- Known unknowns / TODOs:
  - Zone note: Inferred from A201 bath/laundry partitions.
  - Confirm washer/dryer versus combo appliance and venting assumption.
- Equipment placeholders:
  - `eq_laundry_hpwd_01` `HP W/D-1` (equipment); load unknown
- Load unknowns:
  - `eq_laundry_hpwd_01` `HP W/D-1` load unknown
- Questions for human review:
  - What equipment actually belongs in this zone?
  - Washer/dryer, combo unit, or no laundry equipment?
  - Any 240 V loads?
  - Any dedicated circuits required by design intent?
  - Preferred switch locations?
  - Preferred receptacle locations?
  - Should any placeholder be deleted?
- Suggested next data to provide (questions, not decisions):
  - What equipment actually belongs in this zone?
  - Washer/dryer, combo unit, or no laundry equipment?
  - Any 240 V loads?

## ZONE_ADU_BEDROOM - ADU Bedroom (bedroom)

- Current devices: `none`
- Current circuits serving this zone: `none`
- Draft program notes:
  - receptacles:
    - Draft bedroom receptacle count TBD.
  - lighting:
    - Bedroom lighting TBD.
  - switching:
    - Bedroom switch intent TBD.
  - equipment_loads:
    - No dedicated equipment loads confirmed.
  - todo:
    - Confirm closet use and wall-based furnishings before setting outlet count.
- Known unknowns / TODOs:
  - Zone note: Inferred from A201 bedroom partitions; door opening is intentionally omitted.
  - Confirm closet use and wall-based furnishings before setting outlet count.
- Equipment placeholders:
  - `none`
- Load unknowns:
  - `none`
- Questions for human review:
  - What equipment actually belongs in this zone?
  - Any media, desk, or bedside outlet priorities?
  - Any 240 V loads?
  - Any dedicated circuits required by design intent?
  - Preferred switch locations?
  - Preferred receptacle locations?
  - Should any placeholder be deleted?
- Suggested next data to provide (questions, not decisions):
  - What equipment actually belongs in this zone?
  - Any media, desk, or bedside outlet priorities?
  - Any 240 V loads?
