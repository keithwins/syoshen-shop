from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys
from dataclasses import dataclass
from typing import Any

import ezdxf
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_SPEC = ROOT / "specs" / "design_spec.yaml"
OUT_DIR = ROOT / "outputs" / "current"
CANONICAL_UNITS = "inches"
UNCIRCUITIZED_DEVICE_TYPES = {"note", "annotation"}
DEVICE_LABEL_OFFSET = (16, 10)
DEVICE_LABEL_HEIGHT = 4.0
DEVICE_LABEL_LINE_GAP = 5.0


LAYERS = {
    "A-WALL": (7, "Building footprint"),
    "E-PANEL": (2, "Electrical panels"),
    "E-DEVICE": (3, "Electrical devices"),
    "E-CIRCUIT": (4, "Symbolic circuit wiring"),
    "E-HOMERUN": (1, "Homerun tags and leaders"),
    "E-ANNO": (6, "Electrical annotation"),
}


@dataclass(frozen=True)
class Project:
    id: str
    name: str
    sheet_id: str
    sheet_title: str
    units: str


@dataclass(frozen=True)
class Wall:
    id: str
    start: tuple[float, float]
    end: tuple[float, float]
    interior: str


@dataclass(frozen=True)
class Footprint:
    id: str
    name: str
    x: float
    y: float
    width: float
    depth: float
    walls: tuple[Wall, ...]


@dataclass(frozen=True)
class Panel:
    id: str
    name: str
    x: float
    y: float


@dataclass(frozen=True)
class Device:
    id: str
    type: str
    label: str
    circuit_id: str | None
    x: float
    y: float
    original_location: tuple[float, float] | None
    placement: dict[str, Any] | None
    placement_source: str
    note: str | None
    height: float | None
    load_va: float | None
    load_watts: float | None
    circuit_ids: tuple[str, ...]


@dataclass(frozen=True)
class Circuit:
    id: str
    panel_id: str
    breaker: int
    label: str
    devices: tuple[str, ...]
    homerun_from: str


@dataclass(frozen=True)
class DesignModel:
    project: Project
    footprint: Footprint
    panels: tuple[Panel, ...]
    devices: tuple[Device, ...]
    circuits: tuple[Circuit, ...]

    @property
    def panel_by_id(self) -> dict[str, Panel]:
        return {panel.id: panel for panel in self.panels}

    @property
    def device_by_id(self) -> dict[str, Device]:
        return {device.id: device for device in self.devices}

    @property
    def wall_by_id(self) -> dict[str, Wall]:
        return {wall.id: wall for wall in self.footprint.walls}

    @property
    def circuit_by_id(self) -> dict[str, Circuit]:
        return {circuit.id: circuit for circuit in self.circuits}


def as_float(value: Any, field: str) -> float:
    if not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number")
    return float(value)


def parse_length_inches(value: Any, field: str) -> float:
    """Return a length in canonical drawing units: inches."""
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a length")

    text = value.strip().lower()
    if match := re.fullmatch(r"([+-]?\d+(?:\.\d+)?)\s*(?:in|inch|inches)?", text):
        return float(match.group(1))
    if match := re.fullmatch(r"([+-]?\d+(?:\.\d+)?)\s*(?:ft|foot|feet|')", text):
        return float(match.group(1)) * 12
    if match := re.fullmatch(r"([+-]?\d+(?:\.\d+)?)'\s*-?\s*(\d+(?:\.\d+)?)?\"?", text):
        feet = float(match.group(1))
        inches = float(match.group(2) or 0)
        return feet * 12 + inches
    raise ValueError(f"{field} must be a length in inches or feet")


def format_number(value: float) -> str:
    return f"{value:g}"


def format_feet_inches(value: float) -> str:
    total_inches = int(round(value))
    sign = "-" if total_inches < 0 else ""
    total_inches = abs(total_inches)
    feet = total_inches // 12
    inches = total_inches % 12
    return f"{sign}{feet}'-{inches}\""


def format_point_raw(point: tuple[float, float]) -> str:
    return f"({format_number(point[0])}, {format_number(point[1])})"


def format_point_arch(point: tuple[float, float]) -> str:
    return f"({format_feet_inches(point[0])}, {format_feet_inches(point[1])})"


def parse_point(value: Any, field: str) -> tuple[float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{field} must be a two-number point")
    return (parse_length_inches(value[0], f"{field}[0]"), parse_length_inches(value[1], f"{field}[1]"))


def resolve_wall_placement(item: dict[str, Any], walls_by_id: dict[str, Wall]) -> tuple[float, float]:
    placement = item.get("placement", {})
    wall_id = str(placement.get("wall", ""))
    wall = walls_by_id.get(wall_id)
    if wall is None or "offset" not in placement:
        return (
            parse_length_inches(item.get("x", 0), f"devices.{item['id']}.x"),
            parse_length_inches(item.get("y", 0), f"devices.{item['id']}.y"),
        )

    offset = parse_length_inches(placement["offset"], f"devices.{item['id']}.placement.offset")
    sx, sy = wall.start
    ex, ey = wall.end
    dx = ex - sx
    dy = ey - sy
    length = math.hypot(dx, dy)
    if length == 0:
        return (sx, sy)

    x = sx + (dx / length) * offset
    y = sy + (dy / length) * offset
    if placement.get("side") == "interior":
        inset = parse_length_inches(placement.get("standoff", 12), f"devices.{item['id']}.placement.standoff")
        if wall.interior == "north":
            y += inset
        elif wall.interior == "south":
            y -= inset
        elif wall.interior == "east":
            x += inset
        elif wall.interior == "west":
            x -= inset
    return (x, y)


def resolve_device_xy(item: dict[str, Any], walls_by_id: dict[str, Wall]) -> tuple[tuple[float, float], tuple[float, float] | None]:
    if "placement" in item:
        return resolve_wall_placement(item, walls_by_id), None
    if "location" in item:
        point = parse_point(item["location"], f"devices.{item['id']}.location")
        return point, point
    point = (parse_length_inches(item["x"], f"devices.{item['id']}.x"), parse_length_inches(item["y"], f"devices.{item['id']}.y"))
    return point, point


def parse_optional_length(item: dict[str, Any], key: str, field: str) -> float | None:
    if key not in item or item[key] is None:
        return None
    return parse_length_inches(item[key], field)


def parse_optional_float(item: dict[str, Any], key: str, field: str) -> float | None:
    if key not in item or item[key] is None:
        return None
    return as_float(item[key], field)


def parse_design_spec(path: pathlib.Path) -> DesignModel:
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    project_data = data["project"]
    building_data = data["building"]
    footprint_data = building_data["footprint"]

    project = Project(
        id=str(project_data["id"]),
        name=str(project_data["name"]),
        sheet_id=str(project_data["sheet_id"]),
        sheet_title=str(project_data["sheet_title"]),
        units=str(project_data["units"]),
    )
    walls = tuple(
        Wall(
            id=str(item["id"]),
            start=parse_point(item["start"], f"building.walls.{item['id']}.start"),
            end=parse_point(item["end"], f"building.walls.{item['id']}.end"),
            interior=str(item.get("interior", "")),
        )
        for item in building_data.get("walls", [])
    )
    footprint = Footprint(
        id=str(building_data["id"]),
        name=str(building_data["name"]),
        x=parse_length_inches(footprint_data["x"], "building.footprint.x"),
        y=parse_length_inches(footprint_data["y"], "building.footprint.y"),
        width=parse_length_inches(footprint_data["width"], "building.footprint.width"),
        depth=parse_length_inches(footprint_data["depth"], "building.footprint.depth"),
        walls=walls,
    )
    walls_by_id = {wall.id: wall for wall in walls}
    panels = tuple(
        Panel(
            id=str(item["id"]),
            name=str(item["name"]),
            x=parse_length_inches(item["x"], f"panels.{item['id']}.x"),
            y=parse_length_inches(item["y"], f"panels.{item['id']}.y"),
        )
        for item in data.get("panels", [])
    )
    circuits = tuple(
        Circuit(
            id=str(item["id"]),
            panel_id=str(item["panel_id"]),
            breaker=int(item["breaker"]),
            label=str(item["label"]),
            devices=tuple(str(device_id) for device_id in item.get("devices", [])),
            homerun_from=str(item["homerun_from"]),
        )
        for item in data.get("circuits", [])
    )
    device_circuit_ids: dict[str, list[str]] = {}
    for circuit in circuits:
        for device_id in circuit.devices:
            device_circuit_ids.setdefault(device_id, []).append(circuit.id)

    devices = []
    for item in data.get("devices", []):
        device_id = str(item["id"])
        resolved_xy, original_location = resolve_device_xy(item, walls_by_id)
        devices.append(
            Device(
                id=device_id,
                type=str(item["type"]),
                label=str(item["label"]),
                circuit_id=str(item["circuit_id"]) if item.get("circuit_id") else None,
                x=resolved_xy[0],
                y=resolved_xy[1],
                original_location=original_location,
                placement=item.get("placement"),
                placement_source="wall" if item.get("placement") else "location" if item.get("location") else "x/y",
                note=str(item["note"]) if item.get("note") else None,
                height=parse_optional_length(item, "height", f"devices.{device_id}.height"),
                load_va=parse_optional_float(item, "load_va", f"devices.{device_id}.load_va"),
                load_watts=parse_optional_float(item, "load_watts", f"devices.{device_id}.load_watts"),
                circuit_ids=tuple(device_circuit_ids.get(device_id, [])),
            )
        )

    return DesignModel(
        project=project,
        footprint=footprint,
        panels=panels,
        devices=tuple(devices),
        circuits=circuits,
    )


def validate(model: DesignModel) -> dict[str, Any]:
    warnings: list[dict[str, str]] = []
    panel_ids = set(model.panel_by_id)
    device_ids = set(model.device_by_id)
    wall_ids = set(model.wall_by_id)
    circuit_ids = set(model.circuit_by_id)

    for device in model.devices:
        if device.placement:
            wall_id = device.placement.get("wall")
            if wall_id not in wall_ids:
                warnings.append({"id": device.id, "message": f"Unknown wall {wall_id}"})
            if "offset" not in device.placement:
                warnings.append({"id": device.id, "message": "Wall-relative placement is missing offset"})
        if not device.circuit_ids and device.type not in UNCIRCUITIZED_DEVICE_TYPES:
            warnings.append({"id": device.id, "message": "Device is not assigned to a circuit"})
        if device.circuit_id and device.circuit_id not in circuit_ids:
            warnings.append({"id": device.id, "message": f"Device references missing circuit {device.circuit_id}"})
        elif device.circuit_id and device.circuit_id not in device.circuit_ids:
            warnings.append({"id": device.id, "message": f"Device circuit_id {device.circuit_id} is not present in circuit membership"})

    for circuit in model.circuits:
        if not circuit.devices:
            warnings.append({"id": circuit.id, "message": "Circuit has no devices"})
        if circuit.panel_id not in panel_ids:
            warnings.append({"id": circuit.id, "message": f"Unknown panel {circuit.panel_id}"})
        if circuit.homerun_from not in device_ids:
            warnings.append({"id": circuit.id, "message": f"Unknown homerun device {circuit.homerun_from}"})
        for device_id in circuit.devices:
            if device_id not in device_ids:
                warnings.append({"id": circuit.id, "message": f"Unknown device {device_id}"})

    return {
        "status": "pass" if not warnings else "warning",
        "warning_count": len(warnings),
        "warnings": warnings,
        "units": {
            "canonical_drawing_unit": CANONICAL_UNITS,
            "project_units": model.project.units,
        },
        "summary": {
            "panels": len(model.panels),
            "devices": len(model.devices),
            "circuits": len(model.circuits),
        },
    }


def add_layers(doc: ezdxf.EzDxf) -> None:
    for name, (color, description) in LAYERS.items():
        layer = doc.layers.add(name, color=color)
        try:
            layer.description = description
        except Exception:
            pass


def add_text(msp: Any, text: str, point: tuple[float, float], height: float = 8.0, layer: str = "E-ANNO") -> None:
    entity = msp.add_text(text, dxfattribs={"layer": layer, "height": height})
    entity.set_placement(point)


def draw_receptacle(msp: Any, device: Device) -> None:
    msp.add_circle((device.x, device.y), 7, dxfattribs={"layer": "E-DEVICE"})
    msp.add_line((device.x - 5, device.y - 3), (device.x + 5, device.y - 3), dxfattribs={"layer": "E-DEVICE"})
    msp.add_line((device.x - 5, device.y + 3), (device.x + 5, device.y + 3), dxfattribs={"layer": "E-DEVICE"})


def draw_switch(msp: Any, device: Device) -> None:
    msp.add_circle((device.x, device.y), 7, dxfattribs={"layer": "E-DEVICE"})
    add_text(msp, "S", (device.x - 3, device.y - 4), 8, "E-DEVICE")


def draw_light(msp: Any, device: Device) -> None:
    msp.add_circle((device.x, device.y), 11, dxfattribs={"layer": "E-DEVICE"})
    msp.add_line((device.x - 8, device.y - 8), (device.x + 8, device.y + 8), dxfattribs={"layer": "E-DEVICE"})
    msp.add_line((device.x - 8, device.y + 8), (device.x + 8, device.y - 8), dxfattribs={"layer": "E-DEVICE"})


def circuit_ids_for_device(model: DesignModel, device: Device) -> list[str]:
    circuit_ids = set(model.circuit_by_id)
    return [circuit_id for circuit_id in device.circuit_ids if circuit_id in circuit_ids]


def draw_device_label(msp: Any, device: Device, circuit_ids: list[str]) -> None:
    x = device.x + DEVICE_LABEL_OFFSET[0]
    y = device.y + DEVICE_LABEL_OFFSET[1]
    add_text(msp, device.label, (x, y), DEVICE_LABEL_HEIGHT, "E-ANNO")
    if circuit_ids:
        add_text(msp, "/".join(circuit_ids), (x, y - DEVICE_LABEL_LINE_GAP), DEVICE_LABEL_HEIGHT, "E-ANNO")


def draw_device(msp: Any, device: Device, circuit_ids: list[str]) -> None:
    if device.type == "receptacle":
        draw_receptacle(msp, device)
    elif device.type == "switch":
        draw_switch(msp, device)
    elif device.type == "light":
        draw_light(msp, device)
    else:
        msp.add_circle((device.x, device.y), 5, dxfattribs={"layer": "E-DEVICE"})
    draw_device_label(msp, device, circuit_ids)


def loopy_points(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if len(points) < 2:
        return points

    result: list[tuple[float, float]] = [points[0]]
    for start, end in zip(points, points[1:]):
        sx, sy = start
        ex, ey = end
        dx = ex - sx
        dy = ey - sy
        length = math.hypot(dx, dy)
        if length == 0:
            continue
        nx = -dy / length
        ny = dx / length
        loops = max(3, int(length // 48))
        samples = loops * 6
        for index in range(1, samples):
            t = index / samples
            offset = 8 * math.sin(t * math.pi * 2 * loops)
            result.append((sx + dx * t + nx * offset, sy + dy * t + ny * offset))
        result.append(end)
    return result


def draw_homerun(msp: Any, circuit: Circuit, panel: Panel, source: Device) -> None:
    start = (source.x, source.y)
    end = (panel.x, panel.y)
    msp.add_line(start, end, dxfattribs={"layer": "E-HOMERUN"})
    add_text(msp, f"HR {circuit.label} -> {panel.id}", ((start[0] + end[0]) / 2 + 8, (start[1] + end[1]) / 2 + 8), 6, "E-HOMERUN")


def render_dxf(model: DesignModel, path: pathlib.Path) -> None:
    doc = ezdxf.new("R2013", setup=True)
    doc.header["$INSUNITS"] = 1
    add_layers(doc)
    msp = doc.modelspace()

    fp = model.footprint
    corners = [
        (fp.x, fp.y),
        (fp.x + fp.width, fp.y),
        (fp.x + fp.width, fp.y + fp.depth),
        (fp.x, fp.y + fp.depth),
    ]
    msp.add_lwpolyline(corners, close=True, dxfattribs={"layer": "A-WALL"})
    add_text(msp, f"{model.project.sheet_id} {model.project.sheet_title}", (fp.x, fp.y + fp.depth + 24), 12)
    add_text(msp, f"{fp.name} ({fp.id})", (fp.x + 12, fp.y + fp.depth - 24), 7)

    for panel in model.panels:
        msp.add_lwpolyline(
            [(panel.x - 10, panel.y - 14), (panel.x + 10, panel.y - 14), (panel.x + 10, panel.y + 14), (panel.x - 10, panel.y + 14)],
            close=True,
            dxfattribs={"layer": "E-PANEL"},
        )
        add_text(msp, f"{panel.name} {panel.id}", (panel.x + 16, panel.y - 4), 6, "E-PANEL")

    for device in model.devices:
        draw_device(msp, device, circuit_ids_for_device(model, device))

    devices = model.device_by_id
    panels = model.panel_by_id
    for circuit in model.circuits:
        circuit_devices = [devices[device_id] for device_id in circuit.devices if device_id in devices]
        if len(circuit_devices) > 1:
            msp.add_lwpolyline(
                loopy_points([(device.x, device.y) for device in circuit_devices]),
                dxfattribs={"layer": "E-CIRCUIT"},
            )
        if circuit.panel_id in panels and circuit.homerun_from in devices:
            draw_homerun(msp, circuit, panels[circuit.panel_id], devices[circuit.homerun_from])

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(path)


def circuit_text_for_device(model: DesignModel, device: Device) -> str:
    circuit_by_id = {circuit.id: circuit for circuit in model.circuits}
    parts = []
    for circuit_id in device.circuit_ids:
        circuit = circuit_by_id.get(circuit_id)
        parts.append(f"`{circuit_id}` ({circuit.label})" if circuit else f"`{circuit_id}`")
    return ", ".join(parts) if parts else "`none`"


def placement_text_for_device(device: Device) -> str:
    if device.placement:
        along = parse_length_inches(device.placement["offset"], f"devices.{device.id}.placement.offset")
        standoff = parse_length_inches(device.placement.get("standoff", 12), f"devices.{device.id}.placement.standoff")
        return (
            f"wall `{device.placement.get('wall')}`, along {format_feet_inches(along)} from start, "
            f"{format_feet_inches(standoff)} {device.placement.get('side')}"
        )
    if device.placement_source == "location":
        return "absolute `location`"
    return "absolute `x`/`y`"


def format_device_report_line(model: DesignModel, device: Device) -> str:
    raw_xy = format_point_raw((device.x, device.y))
    arch_xy = format_point_arch((device.x, device.y))
    parts = [
        f"`{device.id}`",
        f"label `{device.label}`",
        f"type `{device.type}`",
        f"circuit {circuit_text_for_device(model, device)}",
        f"placement {placement_text_for_device(device)}",
        f"resolved XY {raw_xy} {CANONICAL_UNITS} = {arch_xy}",
    ]
    if device.height is not None:
        parts.append(f"height {format_feet_inches(device.height)}")
    if device.load_va is not None:
        parts.append(f"load {format_number(device.load_va)} VA")
    if device.load_watts is not None:
        parts.append(f"load {format_number(device.load_watts)} W")
    if device.note:
        parts.append(f"note: {device.note}")
    return "; ".join(parts)


def write_report(model: DesignModel, checks: dict[str, Any], path: pathlib.Path, output_paths: list[pathlib.Path]) -> None:
    lines = [
        f"# {model.project.name} {model.project.sheet_id} Electrical Report",
        "",
        f"- Project ID: `{model.project.id}`",
        f"- Sheet: `{model.project.sheet_id}` {model.project.sheet_title}",
        f"- Building: `{model.footprint.id}` {model.footprint.name}",
        f"- Canonical drawing unit: `{CANONICAL_UNITS}`",
        f"- Checks: `{checks['status']}` with {checks['warning_count']} warning(s)",
        "",
        "## Panels",
        "",
    ]
    for panel in model.panels:
        lines.append(f"- `{panel.id}` {panel.name} at ({panel.x:g}, {panel.y:g})")

    lines.extend(["", "## Devices", ""])
    device_types = sorted({device.type for device in model.devices})
    for device_type in device_types:
        lines.extend(["", f"### {device_type.title()}", ""])
        for device in [item for item in model.devices if item.type == device_type]:
            lines.append(f"- {format_device_report_line(model, device)}")

    lines.extend(["", "## Circuits", ""])
    for circuit in model.circuits:
        device_list = ", ".join(f"`{device_id}`" for device_id in circuit.devices)
        lines.append(f"- `{circuit.id}` {circuit.label}: panel `{circuit.panel_id}`, breaker {circuit.breaker}, devices {device_list}")

    lines.extend(
        [
            "",
            "## Generated Summary",
            "",
            f"- Device count: {len(model.devices)}",
            f"- Circuit count: {len(model.circuits)}",
            f"- Warnings count: {checks['warning_count']}",
            "- Output files:",
        ]
    )
    for output_path in output_paths:
        lines.append(f"  - `{output_path.relative_to(ROOT)}`")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build(spec_path: pathlib.Path) -> list[pathlib.Path]:
    model = parse_design_spec(spec_path)
    checks = validate(model)

    dxf_path = OUT_DIR / "E101_power_plan.dxf"
    report_path = OUT_DIR / "electrical_report.md"
    checks_path = OUT_DIR / "checks.json"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_dxf(model, dxf_path)
    output_paths = [dxf_path, report_path, checks_path]
    write_report(model, checks, report_path, output_paths)
    checks_path.write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")

    return output_paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Design Factory v0.1 outputs.")
    parser.add_argument("--spec", type=pathlib.Path, default=DEFAULT_SPEC)
    args = parser.parse_args()

    paths = build(args.spec)
    for path in paths:
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
