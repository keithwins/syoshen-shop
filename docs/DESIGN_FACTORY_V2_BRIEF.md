# Design Factory v0.1 Brief

## Immediate purpose

Build an electrical-plan-first DXF generator for the Syoshen Shop project.

The previous proof-of-concept only proved that Python can generate DXF files that open in QCAD. It should be treated as a baseline demonstration, not as architectural content to preserve.

## Core principle

The source of truth is a structured YAML design spec.

Python parses the YAML once into a canonical internal model, then renders all outputs from that same model.

Primary output is DXF for inspection in QCAD.

SVG is optional but useful if straightforward.

## Required outputs

- outputs/current/E101_power_plan.dxf
- outputs/current/E101_power_plan.svg if straightforward
- outputs/current/electrical_report.md
- outputs/current/checks.json

## Must support now

- background footprint / walls / spaces
- panels
- receptacles
- switches
- lights
- junction boxes
- dedicated equipment loads
- circuits as semantic relationships between devices
- symbolic loopy circuit lines
- homerun arrows / tags
- named CAD layers
- stable IDs
- validation warnings

## Important modeling rules

- The circuit line is not the source of truth.
- Circuit membership is the source of truth.
- Loopy lines and homeruns are renderings of circuit relationships.
- DXF and SVG must not interpret YAML separately.
- Parse YAML once into an internal model.
- Render DXF, SVG, report.md, and checks.json from that model.
- Do not implement full code compliance.
- Do not make electrical or architectural design decisions not stated in the YAML.
- Keep the project branchable enough to later support Wander Wagon, 3D objects, named states, and Blender/glTF export.
- Do not build full BIM, full CAD, or full Blender now.
