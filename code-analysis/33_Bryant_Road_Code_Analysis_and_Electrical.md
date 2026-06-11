# 33 Bryant Road — Code Analysis & Electrical Design Package

**Project:** Yoshen Wood Shop — basement woodshop, main-level ceramics studio + accessory dwelling unit (ADU)
**Location:** 33 Bryant Road, Cummington, MA 01026 (Hampshire County)
**Set status:** Permitting
**This document:** Code analysis narrative + electrical design (load calcs, panel schedules, distribution) + plan-set completeness checklist
**Prepared as a working draft for the Registered Architect / MCP of record — every figure is bracketed by the assumptions below and is meant to be confirmed against the adopted code text and the Cummington building official.**

> **Standing caveat.** I'm not a licensed engineer or architect and this isn't a stamped opinion. Treat the specific table cells (508.4 separation, 506.2 areas, 903.2.8 sprinkler triggers, 220 demand factors) as the framework + my best read — verify each against the 10th-edition text before submission. You're the MCP here; I'm doing the legwork and flagging the decision points.

---

## 0. The two questions that decide everything

Before any numbers, two facts reshape the whole analysis. Both are "implications of the ADU" plus one more you flagged in the drawings:

1. **Is the shop/studio a *business* or a *personal/accessory* use?**
   - *Personal/accessory* → the building can likely be regulated under the **Residential Code (780 CMR Residential, IRC-based)** with the shop/studio as residential-accessory uses. No mixed-occupancy fire-area math, **no sprinkler mandate** (MA amends out the 1–2 family sprinkler requirement), garage-style separation between dwelling and shop.
   - *Commercial* ("Yoshen Wood Shop" as a going concern with sales/employees/classes) → the non-residential portions become **Factory-Industrial F-1** and the building is a **mixed-occupancy IBC building** (R-3 dwelling + F-1). That triggers rated occupancy separations (Table 508.4), can pull the dwelling into an **IBC R sprinkler requirement (903.2.8)**, and brings **521 CMR / ADA accessibility** into the public portions. Materially more expensive.

   **This single classification is the biggest cost fork in the project.** Resolve it with the Cummington building official at a pre-application meeting before you finalize the set.

2. **Is this an existing structure being converted?** The "previous drive-thru opening currently framed" plus the existing capped concrete walls read as **adaptive reuse of an existing (former commercial) building**. If so, the governing path includes the **International Existing Building Code (IEBC, adopted in 780 CMR 10th ed.)**, and converting to dwelling + shop + studio is a **change of occupancy** — which carries its own upgrade triggers (egress, structural, energy on new/altered work). Confirm new-construction vs. existing-conversion; it changes the code citations on the cover sheet.

3. **The ADU is only an "ADU" if there's a principal dwelling on the lot.** Under MA law an ADU is defined relative to a **principal dwelling** and is capped at the **smaller of 900 sf or 50% of the principal dwelling's gross floor area**. If there's no principal dwelling on this lot, the dwelling unit here is the *principal* dwelling and the by-right ADU framework doesn't apply (different zoning posture entirely). I'm assuming the principal dwelling exists elsewhere on the parcel (consistent with this being an "accessory" building) — confirm and give me its GFA so I can check the 50% cap.

---

## 1. Applicable codes (verified current as of June 2026)

| Discipline | Adopted code | Basis | Notes |
|---|---|---|---|
| Building | **780 CMR, 10th Edition** | 2021 IBC / IRC + MA amendments | Sole code in effect since 6/30/2025 (concurrency ended). |
| Existing buildings | **780 CMR (IEBC, 10th ed.)** | 2021 IEBC + MA amend. | Governs if this is a conversion of an existing structure (likely). |
| Energy | **MA Stretch Code, 225 CMR 22.00** (residential) | IECC 2021 + MA amend. | **Cummington is a Stretch-Code community** (adopted ~2017). *Not* Specialized — so no mandatory whole-building electrification/PV, but stretch envelope + HERS + electrification-readiness apply. Commercial portions → 225 CMR 23.00 if the shop/studio are commercial. |
| Electrical | **527 CMR 12.00** | **2026 NEC (NFPA 70)** | New: the 2026 NEC took effect **April 24, 2026**. The 2023 NEC immediately preceded it. **Confirm with the AHJ which edition governs this permit** (transition timing on a Feb-2026-dated set). I've written the electrical to 2026 NEC and noted where 2023 differs. |
| Plumbing/gas | **248 CMR** | — | ADU fixtures, any gas to kilns/equipment. |
| Septic | **Title 5, 310 CMR 15.00** | — | Adding a dwelling unit = added design flow; Board of Health review. Often the long-lead constraint. |
| Mechanical | **780 CMR Ch. 28 / IMC + IFGC** | — | Kiln venting, dust collection, studio/shop ventilation. |
| Accessibility | **521 CMR (MA AAB)** + ADA | — | Applies to *public/commercial* portions only; private dwelling/ADU generally exempt. |
| ADU zoning | **G.L. c.40A §1A & §3** (Affordable Homes Act, Ch.150/2024 §7–8) + **760 CMR 71.00** | — | By-right in single-family districts since 2/2/2025. |

---

## 2. ADU — legal & zoning framework (the part most people get wrong)

**Statutory definition (G.L. c.40A §1A, as amended):** a self-contained housing unit — sleeping, cooking, and sanitary facilities — on the same lot as a **principal dwelling**, with a **separate entrance meeting the building code for safe egress**, and **not larger than the smaller of 900 sf or 50% of the principal dwelling's gross floor area**.

Implications for this project:
- **Size cap.** You said the ADU is ~1/3 of the main level. Main level ≈ 2,204 sf footprint → ADU ≈ **~735 sf**, under the 900 cap. **But** the 50%-of-principal-dwelling rule can bite: if the principal dwelling is under ~1,470 sf, the cap drops below 735. *I need the principal dwelling's GFA.*
- **By-right** in a single-family district means no special permit / no discretionary hearing — but you still need a building permit, and the town can apply reasonable **dimensional** rules (setbacks, height, lot coverage) and **parking** (limited within ½ mile of transit — not relevant in Cummington). Confirm the lot's zoning district and dimensional table.
- **Separate entrance + safe egress** is a statutory requirement, not just code — the ADU must have its own code-compliant means of egress independent of the shop/studio.
- **Septic is the usual gate.** Adding a dwelling unit adds **110 gpd/bedroom** of design flow under Title 5. The existing system serving the principal dwelling likely needs expansion, or the ADU needs its own/upgraded system. Start the Board of Health conversation early.
- **No owner-occupancy requirement** can be imposed by the town (the law prohibits it), so the ADU is freely rentable (non-short-term).

---

## 3. Occupancy classification

Two scenarios; pick based on §0.1.

**Scenario A — accessory/personal use (Residential Code path)**
- Whole building under 780 CMR Residential (IRC). Dwelling unit + private workshop + private studio treated as a dwelling with accessory uses.
- Fire separation between dwelling and shop handled like a **dwelling/garage separation (IRC R302.6)**: minimum **½″ gypsum** on the shop side, **5/8″ Type X** on the ceiling where habitable rooms are above the shop (your case — ADU/studio over the basement shop). Practical, inexpensive, no sprinklers (MA deletes the IRC R313 1–2-family sprinkler mandate).

**Scenario B — commercial shop/studio (IBC mixed-occupancy path)**
- **R-3** (the single dwelling unit / ADU) + **F-1, Factory Industrial Moderate-Hazard** (woodworking is expressly F-1 per IBC 306.2; a production ceramics studio is F-1, or **B** if it's primarily teaching/office-like with limited output — flag).
- **Mixed occupancy (IBC 508):**
  - *Non-separated (508.3):* no rated separation between R and F, but the **entire building** meets the most restrictive height/area/type and **fire-protection** provisions of the occupancies present.
  - *Separated (508.4):* **fire-resistance-rated separation** per **Table 508.4** between R and F-1 — on the order of **1 hr (sprinklered) / 2 hr (non-sprinklered)** *(verify the exact R-3/F-1 cell in the 10th-ed. table)*. Each occupancy then meets its own allowable area/height.
- **Sprinklers (903.2):** F-1 isn't triggered by area here (fire area ≪ 12,000 sf). The exposure is **903.2.8 (Group R)** — under the IBC, R occupancies generally require sprinklers, with exceptions for certain small R-3 configurations. **Whether the dwelling must be sprinklered hinges on the classification path.** The IRC/accessory path (Scenario A) avoids it; the IBC path may not. This is a real money item — settle it with the AHJ.

**Construction type (either scenario):** likely **Type V-B** (combustible, unprotected) wood framing over concrete foundation walls. *Caution:* if Scenario B requires a **rated horizontal assembly** between shop and dwelling, the **members supporting that assembly** (the 3× LVL beams, 4″ lally columns) generally must carry the **same rating** (IBC 711 / 704) — meaning gypsum-wrap or intumescent protection on the LVLs/columns. That's a coordination + cost item to design in now, not discover later.

**Height/area (not a constraint):** 58′ × 38′ = **2,204 sf/floor**, ~4,408 sf gross over two levels, 2 stories. Comfortably within Table 506.2 allowables for V-B even unsprinklered F-1 (~8,500 sf base, more with frontage). No area/height variance needed.

---

## 4. Means of egress, EERO, fire & life safety

- **Basement shop:** the side walls step **14′→0′ above grade**, so the downhill side is a **walkout** — gives the shop an at-grade exit (good). Exit count driven by occupant load and travel distance (one exit OK for low-occupant F or accessory use within IBC Table 1006.2.1 limits; otherwise two). The uphill side is fully below grade — any habitable/sleeping use there would need an **EERO**, but as a shop it doesn't.
- **ADU:** statutory **separate entrance**; **emergency escape & rescue openings (EERO)** required from each sleeping room (IRC R310 / IBC 1031). Main-level location with grade access makes this straightforward — confirm window sizes/sill heights.
- **Studio:** main-level egress; verify travel distance across the 58′ length and that the studio doesn't egress *through* the ADU (it can't — separate, per the ADU separate-entrance rule and good practice).
- **Stair** basement↔main: guards/handrails; if it's the sole vertical connection, factor into egress.
- **Fire separations to draw on a life-safety sheet:** the dwelling/shop and dwelling/studio separations (rating per chosen scenario), the rated floor assembly over the shop, and protection of supporting LVLs/columns if rated.
- **Smoke & CO alarms (R314/R315 + MGL c.148 §26F):** interconnected, hardwired w/ battery backup throughout the ADU; CO alarms within 10′ of sleeping rooms and on each level.

---

## 5. Energy code (MA Stretch, 225 CMR 22.00)

The drawings already take the envelope seriously — **4″ EPS under a 5″ slab**, **polyiso at the framed drive-thru opening**, a **3½″ blown-cellulose gap between concrete and the 2×4 inner wall**. Good instincts. For compliance:

- **ADU (residential low-rise):** must meet the **Stretch Code** — typically a **HERS-rating pathway** with a target index, a **thermal-envelope backstop**, **blower-door** test, and **thermal-bridge** accounting. New + small + all-electric is the cleanest route to a passing HERS score. If mixed-fuel, stretch requires **electrification-readiness** pre-wiring.
- **Shop/studio:** if conditioned and commercial → **225 CMR 23.00** (commercial stretch: envelope, mandatory **lighting controls** per C405 — occupancy sensors, etc.). If accessory/semi-heated, lighter touch, but document the envelope. The continuous sub-slab and cavity insulation help; watch thermal bridging at the concrete-to-frame transition (the 3½″ gap is doing exactly this job — call it out in a wall section).
- **Recommendation:** design **all-electric** (heat pumps for space heating/cooling, HPWH). It's the path of least resistance under Stretch and aligns the service design below.

---

## 6. Mechanical / plumbing highlights (so the E-side coordinates)

- **Woodshop dust collection:** ducted collector; **NFPA 664** combustible-dust housekeeping; if you ever **spray-finish**, IFC Ch. 24 brings spray-booth ventilation + hazardous-location electrical — design it out or design it in deliberately.
- **Ceramics studio:** **kiln venting** (downdraft vent + exhaust even for electric kilns — off-gassing; combustion air + flue if gas). Studio ventilation for dust/fumes. **Clay trap / sediment trap** mandatory on any studio sink before it sees the septic — clay will destroy a leach field.
- **Plumbing:** ADU full fixture set; confirm **Title 5** design flow and Board-of-Health sign-off; well capacity for the added unit.
- **HVAC:** heat-pump scheme; the studio's kiln heat load and the shop's dust system affect ventilation sizing.

---

## 7. Structural notes (from the drawings — for the S-sheets / stamp)

The set will need stamped structural sheets + calcs. From what's shown:
- **Foundation/walls:** 12″ capped concrete front/back (#4 @ 4×4 grid, J-bolts 6′ o.c.); 10″ capped side walls stepping 14′→0′; poured buttresses carrying the LVL line, stepping 14′→11′→8′→4′→grade; 4″ lally columns on 36″×36″×12″ footings, 12′-8″ to bottom of LVL.
- **Floor/"roof" framing (A102):** 3× 16″ LVL (5¼″×16″) on buttresses + lally columns; **2×12 joists @ 12″ o.c.**, lapped ≥1.5″ on the LVL.
- **Two things to verify:**
  1. **Live load.** 2×12 @ 12″ o.c. over ~13.5–15.7′ bays is fine at residential 40 psf, but the **studio (kilns up to several hundred lb each, clay/glaze storage) and shop (machinery)** warrant a **heavier design live load** and point-load checks at kiln/equipment locations. Confirm species/grade and re-run spans for the studio loading.
  2. **A102 is labeled "Roof Framing" but reads as the *main-level floor* framing** over the basement (flat joist system, not a gable). You describe a **gable roof, ridge running the short (38′) direction** above the main level — that **roof framing isn't in the set yet.** Confirm the sheet intent and add true gable-roof framing (rafters/ridge/collar ties or trusses) as a separate sheet. (See §9.)

---

## 8. Electrical design

### 8.1 Service architecture (see the one-line)

**Service:** 400A-class meter (320A continuous rating), **two 200A service disconnects** — consistent with your "2× 200A shutoffs, one shop, one house." Recommended assignment:

- **Disconnect 1 (200A) → Shop Panel (200A) → Studio Subpanel (100A).** Shop + studio are *your* work areas; common metering is fine.
- **Disconnect 2 (200A) → ADU Panel (≈150A), separately metered, with Type 1/2 SPD, EVSE-ready.**

**Why the ADU gets its own meter + disconnect — the electrical "implication of the ADU":**
- **Occupant access to the disconnect (NEC 240.24(B)):** an ADU occupant must reach their own disconnecting means without entering a locked shop/studio. The A103 panel is "for shop" in the basement — the **ADU needs its own panel located in/at the ADU**, not buried in the work areas.
- **Separate metering** lets you bill/rent the ADU cleanly and keeps the dwelling load calc independent of the kiln/shop loads.
- Don't put the ADU's overcurrent devices where the tenant can't get to them.

### 8.2 ADU dwelling-unit load calc (NEC Art. 220)

Assumptions (confirm): **~735 sf, all-electric**, electric range, HPWH, electric dryer, ductless cold-climate heat pump, no resistance backup.

**Standard method (220.40):**
| Load | VA |
|---|---|
| General lighting/recept @ 3 VA/ft² × 735 | 2,205 |
| 2 small-appliance circuits @ 1,500 | 3,000 |
| Laundry circuit | 1,500 |
| **General subtotal** | **6,705** |
| Demand: first 3,000 @100% + 3,705 @35% | 4,297 |
| Range (Table 220.55, ≤12 kW) | 8,000 |
| Water heater (HPWH/elec.) | 4,500 |
| Dryer (220.54, min) | 5,000 |
| Heat pump (heating/cooling, larger) | ~4,000 |
| **Calculated demand** | **≈ 25,800 VA → ~108 A** |

**Optional method (220.82)** — generally allowed and lower: 100% of first 10 kVA of (general+appliances) + 40% remainder + 100% of HVAC → **≈ 19,700 VA → ~82 A**.

**Takeaway:** the ADU calculates at **~82–108 A**. A **100A** panel is technically adequate; I recommend **125–150A** to absorb a **managed Level-2 EVSE** (a 40A continuous EVSE adds ~9.6 kVA → ~148A on the standard method, so 150A + load management covers it). The ADU fits inside a 200A disconnect with room to spare.

### 8.3 Studio load (the big unknown — kilns)

Assumption (confirm urgently): **one large electric kiln, 48A @ 240V**.
| Load | VA / notes |
|---|---|
| Kiln (48A × 240V) | 11,520 connected; **circuit @ 60A** (48 × 1.25, continuous); **hardwire** it |
| Kiln vent fan | ~120 |
| 2 pottery wheels (~7A, 120V ea.) | ~1,680 |
| Lighting (LED) | ~1,000 |
| Receptacles (10 × 180 VA) | ~1,800 |
| **Studio design** | **≈ 18 kVA → ~75 A** → **100A subpanel** |

**Sensitivity:** *Two* electric kilns, or one large **car kiln**, can push the studio past 100A and challenge the **shared 200A with the shop**. If that's the program, either (a) give the studio its own 200A and combine shop on the other side differently, or (b) upsize the service. **Tell me the kiln nameplate(s) and whether you fire simultaneously** — this is the one number that can move the whole service design. (If a kiln is **gas**, the electrical shrinks to controls/blower but venting/gas/combustion-air dominate.)

### 8.4 Shop load & the A103 plan (basement)

From A103: perimeter **duplex receptacles every 6′ at 42″ AFF** (bench height), **4″ LED puck lights** in a ~9×6 grid, **5 receptacle circuits A–E (four are 12/3)**, switching split **3 left bays + 1 right bay**, **shop panel** lower-right by the meter.

- **Connected estimate:** lighting ~0.9 kVA; ~32 duplex × 180 VA ≈ 5.8 kVA; plus dedicated machine circuits (table saw, dust collector, planer/jointer, bandsaw, compressor — mostly 240V). Highly non-coincident; realistic **demand ~60–100A**, so a **200A shop panel is generous** and correct.
- **Multiwire branch circuits (the 12/3s):** NEC **210.4(B)** requires a means to **simultaneously disconnect** all ungrounded conductors of each MWBC (2-pole breaker or identified handle ties); **300.13(B)** requires **pigtailed neutrals** (continuity can't depend on a device yoke). Note both on the panel schedule.
- **GFCI (2023/2026 NEC 210.8(B), "other than dwellings"):** 125V 15/20A receptacles in the shop **require GFCI**; the **2026 NEC further expands** to certain **240V receptacle outlets**. The 42″ shop receptacles → **GFCI**. Mitigate nuisance trips by using **individual GFCI devices** (not one upstream device per MWBC) and by **hardwiring fixed motor loads** (dust collector, etc.) so they aren't "receptacle outlets."
- **AFCI** is a *dwelling-unit* requirement (210.12) — applies to the **ADU**, **not** the shop/studio. Don't over-apply it.
- **Lighting controls:** if the shop/studio are commercial, 225 CMR 23 / IECC C405 wants **occupancy/vacancy sensors** and auto-off — the simple bay switches in A103 may need supplementing.

### 8.5 Grounding, bonding, surge (NEC Art. 250 / 230.67)

- **Concrete-encased electrode (CEE / "Ufer"):** the **#4 rebar** in your footings/foundation (noted on A101) is a qualifying CEE per **250.52(A)(3)** and **must be used where present** (250.50). **Bond the grounding-electrode conductor to the rebar** — you've effectively already got an excellent electrode in the concrete. Supplement with ground rod(s) as needed; bond all electrodes into one system serving both metered services.
- **Intersystem bonding termination (250.94)** at the service for comms/CATV.
- **Surge protection (230.67):** **dwelling-unit services require a Type 1 or 2 SPD** — put one at the **ADU service/panel** (and good practice at the shop).

### 8.6 ADU branch-circuit requirements (dwelling-specific)

- **GFCI (210.8(A)):** kitchen counter, bath, laundry, exterior, basement, within 6′ of sinks.
- **AFCI (210.12):** dwelling branch circuits as listed.
- **Tamper-resistant receptacles (406.12)** throughout.
- **Receptacle spacing (210.52):** 12′ rule, within 6′ of openings, kitchen small-appliance + counter spacing, bath/laundry dedicated circuits.
- **Smoke/CO** interconnected + hardwired (see §4).

---

## 9. Plan-set completeness checklist

**You have:** A101 (basement/shop floor plan), A102 ("Roof Framing" — appears to be main-level *floor* framing; confirm), A103 (basement electrical). One-line (E-001) provided above.

**To complete a permit-ready set:**

*General / life safety*
- **G-001 Cover + Code Summary** (this analysis, as a sheet — applicable codes, occupancy, type, area/height, separations, egress).
- **G-101 Life-Safety Plan** — occupant loads, exits, travel distance, **fire-separation rating diagram** (dwelling/shop, dwelling/studio, rated floor).

*Architectural*
- **A100 Site Plan** — lot lines, setbacks, **existing principal dwelling**, ADU separate entrance, parking, **well + septic/Title 5** layout. (Required for ADU zoning review.)
- **A101 Basement/Shop Plan** ✓ (have).
- **A102 Main-Level Plan** — **ADU (1/3 left) + ceramics studio (2/3)** with room names, fixtures, egress. *(Currently missing as an architectural plan — only framing is shown.)*
- **A103 Roof Plan + gable-roof framing** — the actual gable (ridge short direction). *(Missing — A102 is the floor system.)*
- **A200 Building Sections** — show the two levels, the **stepped grade (14′→0′)**, gable, and the **rated floor/ceiling assembly**.
- **A201 Exterior Elevations** (4 sides; show the walkout).
- **A300 Wall Sections / Details** — foundation, **sub-slab EPS**, the **3½″ cellulose gap + 2×4 inner wall** (thermal-bridge detail), rated assemblies, EERO.
- **A400 Door & Window Schedules** — incl. **EERO** sizes, ADU separate entrance.

*Structural (stamped)*
- **S-101 Foundation Plan**, **S-201 Floor Framing** (LVL/joist/column with loads + bearing), **S-202 Gable Roof Framing**, **S-301 Details + calcs** (buttress, lally columns, **studio live load + kiln point loads**).

*Electrical*
- **E-001 One-Line / Riser** ✓ (provided; formalize on a sheet).
- **E-101 Basement Power** (refine A103 — add MWBC notes, GFCI, dedicated machine circuits).
- **E-102 Main-Level Power** — **ADU + studio** (kiln circuit, ADU panel location/access). *(Missing.)*
- **E-201 Lighting + Controls** (energy-code controls if commercial).
- **E-301 Panel Schedules + Load Calcs** (shop, studio, ADU).
- **E-401 Details** — grounding/CEE, SPD, EVSE-ready.

*Mechanical / Plumbing*
- **M-101** HVAC (heat pumps), **kiln venting**, dust collection, ventilation.
- **P-101** Plumbing + **clay trap**, **Title 5 / Board of Health** documentation.

---

## 10. Open questions (need your input)

1. **Principal dwelling on the lot?** Confirm it exists and give its **gross floor area** (sets the ADU 50% cap).
2. **Shop & studio: personal/accessory or commercial business?** (Drives IRC-accessory vs. IBC mixed-occupancy → separations, sprinklers, accessibility.)
3. **Existing building / change of occupancy?** Is the "drive-thru" structure existing concrete being converted (IEBC path)?
4. **Kiln details:** electric or gas, **nameplate amps/voltage**, **how many**, simultaneous firing? (Single biggest electrical variable.)
5. **ADU program & fuel:** size (sf), # bedrooms, all-electric vs. mixed-fuel, laundry? EVSE wanted?
6. **Sprinklers:** any intent/requirement, and water supply (well + tank) if so?
7. **Septic/Title 5 status:** existing system, permitted bedrooms, Board-of-Health posture?
8. **Floor terminology confirm:** basement (shop) + main level (ADU + studio) + gable attic above; A102 = main-level floor framing; separate roof framing to come.
9. **Separate ADU utility meter** desired?
10. **Zoning:** Cummington district + dimensional table; principal-dwelling location on the parcel.

---

*Draft for coordination — confirm assumptions and the items in §10, and I'll tighten the load calcs, lock the separation strategy, and draft any of the missing sheets (E-102, the code-summary G-001, the life-safety plan) you want next.*
