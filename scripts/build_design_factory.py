from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys
from dataclasses import dataclass
from typing import Any

import ezdxf
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_SPEC = ROOT / "specs" / "design_spec.yaml"
OUT_DIR = ROOT / "outputs" / "current"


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
class Footprint:
    id: str
    name: str
    x: float
    y: float
    width: float
    depth: float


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
    x: float
    y: float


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


def as_float(value: Any, field: str) -> float:
    if not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number")
    return float(value)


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
    footprint = Footprint(
        id=str(building_data["id"]),
        name=str(building_data["name"]),
        x=as_float(footprint_data["x"], "building.footprint.x"),
        y=as_float(footprint_data["y"], "building.footprint.y"),
        width=as_float(footprint_data["width"], "building.footprint.width"),
        depth=as_float(footprint_data["depth"], "building.footprint.depth"),
    )
    panels = tuple(
        Panel(
            id=str(item["id"]),
            name=str(item["name"]),
            x=as_float(item["x"], f"panels.{item['id']}.x"),
            y=as_float(item["y"], f"panels.{item['id']}.y"),
        )
        for item in data.get("panels", [])
    )
    devices = tuple(
        Device(
            id=str(item["id"]),
            type=str(item["type"]),
            label=str(item["label"]),
            x=as_float(item["x"], f"devices.{item['id']}.x"),
            y=as_float(item["y"], f"devices.{item['id']}.y"),
        )
        for item in data.get("devices", [])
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

    return DesignModel(
        project=project,
        footprint=footprint,
        panels=panels,
        devices=devices,
        circuits=circuits,
    )


def validate(model: DesignModel) -> dict[str, Any]:
    warnings: list[dict[str, str]] = []
    panel_ids = set(model.panel_by_id)
    device_ids = set(model.device_by_id)

    for circuit in model.circuits:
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


def draw_device(msp: Any, device: Device) -> None:
    if device.type == "receptacle":
        draw_receptacle(msp, device)
    elif device.type == "switch":
        draw_switch(msp, device)
    elif device.type == "light":
        draw_light(msp, device)
    else:
        msp.add_circle((device.x, device.y), 5, dxfattribs={"layer": "E-DEVICE"})
    add_text(msp, f"{device.label} {device.id}", (device.x + 12, device.y + 8), 5.5)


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
        draw_device(msp, device)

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


def write_report(model: DesignModel, checks: dict[str, Any], path: pathlib.Path) -> None:
    lines = [
        f"# {model.project.name} {model.project.sheet_id} Electrical Report",
        "",
        f"- Project ID: `{model.project.id}`",
        f"- Sheet: `{model.project.sheet_id}` {model.project.sheet_title}",
        f"- Building: `{model.footprint.id}` {model.footprint.name}",
        f"- Checks: `{checks['status']}` with {checks['warning_count']} warning(s)",
        "",
        "## Panels",
        "",
    ]
    for panel in model.panels:
        lines.append(f"- `{panel.id}` {panel.name} at ({panel.x:g}, {panel.y:g})")

    lines.extend(["", "## Devices", ""])
    for device in model.devices:
        lines.append(f"- `{device.id}` {device.type} {device.label} at ({device.x:g}, {device.y:g})")

    lines.extend(["", "## Circuits", ""])
    for circuit in model.circuits:
        device_list = ", ".join(f"`{device_id}`" for device_id in circuit.devices)
        lines.append(f"- `{circuit.id}` {circuit.label}: panel `{circuit.panel_id}`, breaker {circuit.breaker}, devices {device_list}")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build(spec_path: pathlib.Path) -> list[pathlib.Path]:
    model = parse_design_spec(spec_path)
    checks = validate(model)

    dxf_path = OUT_DIR / "E101_power_plan.dxf"
    report_path = OUT_DIR / "electrical_report.md"
    checks_path = OUT_DIR / "checks.json"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    render_dxf(model, dxf_path)
    write_report(model, checks, report_path)
    checks_path.write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")

    return [dxf_path, report_path, checks_path]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Design Factory v0.1 outputs.")
    parser.add_argument("--spec", type=pathlib.Path, default=DEFAULT_SPEC)
    args = parser.parse_args()

    paths = build(args.spec)
    for path in paths:
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
