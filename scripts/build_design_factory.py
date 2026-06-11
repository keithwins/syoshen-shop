from __future__ import annotations

import argparse
import json
import math
import pathlib
import re
import sys
from datetime import date
from dataclasses import dataclass
from typing import Any

import ezdxf
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEFAULT_SPEC = ROOT / "specs" / "design_spec.yaml"
OUT_DIR = ROOT / "outputs" / "current"
CANONICAL_UNITS = "inches"
UNCIRCUITIZED_DEVICE_TYPES = {"note", "annotation", "equipment"}
DEVICE_LABEL_OFFSET = (16, 10)
DEVICE_LABEL_HEIGHT = 4.0
DEVICE_LABEL_LINE_GAP = 5.0
ZONE_WALL_MEMBERSHIP_TOLERANCE = 12.0
PAPER_SIZES = {
    "ANSI_B": (17.0, 11.0),
    "ARCH_D": (36.0, 24.0),
}
TITLE_BLOCK_WIDTH = 7.5
TITLE_BLOCK_HEIGHT = 3.0
LEGEND_HEIGHT = 3.2
PANEL_GUTTER = 0.35


LAYERS = {
    "A-WALL": (7, "Architectural walls and partitions"),
    "A-WALL-CONC": (8, "Concrete shell wall reference"),
    "A-WALL-FIRE": (1, "Fire separation walls"),
    "A-OPNG": (4, "Architectural openings"),
    "A-DOOR": (3, "Door swings"),
    "A-GLAZ": (4, "Glazing and windows"),
    "E-PANEL": (2, "Electrical panels"),
    "E-DEVICE": (3, "Electrical devices"),
    "E-CIRCUIT": (4, "Symbolic circuit wiring"),
    "E-CONTROL": (5, "Switch legs and control relationships"),
    "E-HOMERUN": (1, "Homerun tags and leaders"),
    "E-ANNO": (6, "Electrical annotation"),
}

LEGEND_ENTRIES = {
    "receptacle": "Duplex receptacle",
    "switch": "Switch",
    "light": "Lighting fixture",
    "equipment": "Equipment placeholder",
    "panel": "Electrical panel",
    "homerun": "Homerun to panel",
    "control_line": "Switch/control line",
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
    role: str | None
    thickness: float | None
    source: str | None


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
class Space:
    id: str
    name: str
    type: str
    boundary: tuple[tuple[float, float], ...]
    note: str | None
    boundary_error: str | None
    program: dict[str, Any] | None


@dataclass(frozen=True)
class ReferenceEntity:
    kind: str
    layer: str
    points: tuple[tuple[float, float], ...]
    closed: bool
    start: tuple[float, float] | None
    end: tuple[float, float] | None
    center: tuple[float, float] | None
    radius: float | None
    start_angle: float | None
    end_angle: float | None


@dataclass(frozen=True)
class ReferenceGroup:
    id: str
    source_layer: str | None
    note: str | None
    entities: tuple[ReferenceEntity, ...]


@dataclass(frozen=True)
class Panel:
    id: str
    name: str
    x: float
    y: float


@dataclass(frozen=True)
class Sheet:
    id: str
    title: str
    kind: str
    output: str
    date: str | None
    scale_note: str | None
    paper_size: str | None
    scale: str | None
    margin: float | None
    title_block_position: str
    status: str | None
    drawn_by: str | None
    checked_by: str | None
    device_types: tuple[str, ...]
    circuit_ids: tuple[str, ...]
    layers: tuple[str, ...]
    show_panels: bool
    show_controls: bool
    allow_duplicate_devices: bool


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
    load_note: str | None
    controls: tuple[str, ...]
    controlled_by: str | None
    always_on: bool
    unswitched: bool
    circuit_ids: tuple[str, ...]


@dataclass(frozen=True)
class Circuit:
    id: str
    panel_id: str
    breaker: int | None
    voltage: float | None
    phase: str | None
    poles: int | None
    description: str | None
    load_va: float | None
    label: str
    devices: tuple[str, ...]
    connection_sequence: tuple[str, ...]
    connection_style: str
    homerun: bool
    homerun_target: str | None
    route_points: tuple[Any, ...]


@dataclass(frozen=True)
class SheetLayout:
    paper_width: float
    paper_height: float
    margin: float
    scale_factor: float
    drawing_area: tuple[float, float, float, float]
    title_block: tuple[float, float, float, float]
    legend_area: tuple[float, float, float, float]
    plan_origin: tuple[float, float]


@dataclass(frozen=True)
class DesignModel:
    project: Project
    footprint: Footprint
    spaces: tuple[Space, ...]
    reference_geometry: tuple[ReferenceGroup, ...]
    panels: tuple[Panel, ...]
    sheets: tuple[Sheet, ...]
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

    @property
    def sheet_by_id(self) -> dict[str, Sheet]:
        return {sheet.id: sheet for sheet in self.sheets}


@dataclass(frozen=True)
class DeviceZoneMatch:
    device_id: str
    zone_ids: tuple[str, ...]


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


def parse_scale_factor(value: str | None) -> float:
    if not value:
        return 1 / 48
    text = value.strip().lower().replace(" ", "")
    if text in {"1/4\"=1'-0\"", "1/4in=1ft", "1/4\"=1ft"}:
        return 1 / 48
    if match := re.fullmatch(r"1\s*/\s*(\d+(?:\.\d+)?)", value.strip()):
        return 1 / float(match.group(1))
    if match := re.fullmatch(r"(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)", value.strip()):
        return float(match.group(1)) / float(match.group(2))
    return 1 / 48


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


def parse_optional_int(item: dict[str, Any], key: str) -> int | None:
    if key not in item or item[key] is None:
        return None
    return int(item[key])


def parse_bool(value: Any, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y"}
    return bool(value)


def default_sheets() -> tuple[Sheet, ...]:
    return (
        Sheet(
            id="E101",
            title="Power Plan",
            kind="plan",
            output="E101_power_plan.dxf",
            date=None,
            scale_note=None,
            paper_size=None,
            scale=None,
            margin=None,
            title_block_position="right",
            status=None,
            drawn_by=None,
            checked_by=None,
            device_types=(),
            circuit_ids=(),
            layers=tuple(LAYERS),
            show_panels=True,
            show_controls=True,
            allow_duplicate_devices=True,
        ),
    )


def parse_sheets(data: dict[str, Any]) -> tuple[Sheet, ...]:
    sheets_data = data.get("sheets", [])
    if not sheets_data:
        return default_sheets()
    return tuple(
        Sheet(
            id=str(item["id"]),
            title=str(item.get("title", "")),
            kind=str(item.get("kind", "plan")),
            output=str(item["output"]),
            date=str(item["date"]) if item.get("date") else None,
            scale_note=str(item["scale_note"]) if item.get("scale_note") else None,
            paper_size=str(item["paper_size"]) if item.get("paper_size") else None,
            scale=str(item["scale"]) if item.get("scale") else None,
            margin=parse_length_inches(item["margin"], f"sheets.{item['id']}.margin") if item.get("margin") is not None else None,
            title_block_position=str(item.get("title_block_position", "right")),
            status=str(item["status"]) if item.get("status") else None,
            drawn_by=str(item["drawn_by"]) if item.get("drawn_by") else None,
            checked_by=str(item["checked_by"]) if item.get("checked_by") else None,
            device_types=tuple(str(device_type) for device_type in item.get("device_types", [])),
            circuit_ids=tuple(str(circuit_id) for circuit_id in item.get("circuit_ids", [])),
            layers=tuple(str(layer) for layer in item.get("layers", [])),
            show_panels=parse_bool(item.get("show_panels"), default=True),
            show_controls=parse_bool(item.get("show_controls"), default=False),
            allow_duplicate_devices=parse_bool(item.get("allow_duplicate_devices"), default=False),
        )
        for item in sheets_data
    )


def parse_space_boundary(item: dict[str, Any], space_id: str) -> tuple[tuple[float, float], ...]:
    boundary: list[tuple[float, float]] = []
    for index, point in enumerate(item.get("boundary", [])):
        try:
            boundary.append(parse_point(point, f"building.spaces.{space_id}.boundary[{index}]"))
        except ValueError:
            continue
    return tuple(boundary)


def parse_reference_geometry(building_data: dict[str, Any]) -> tuple[ReferenceGroup, ...]:
    groups = []
    for group in building_data.get("reference_geometry", []):
        entities = []
        for index, item in enumerate(group.get("entities", [])):
            kind = str(item.get("kind", "polyline")).lower()
            layer = str(item.get("layer") or group.get("source_layer") or "A-WALL")
            closed = parse_bool(item.get("closed"), default=kind in {"polyline", "lwpolyline", "hatch"})
            points = tuple(
                parse_point(point, f"building.reference_geometry.{group.get('id', index)}.entities[{index}].points[{point_index}]")
                for point_index, point in enumerate(item.get("points", []))
            )
            start = parse_point(item["start"], f"building.reference_geometry.{group.get('id', index)}.entities[{index}].start") if item.get("start") is not None else None
            end = parse_point(item["end"], f"building.reference_geometry.{group.get('id', index)}.entities[{index}].end") if item.get("end") is not None else None
            center = parse_point(item["center"], f"building.reference_geometry.{group.get('id', index)}.entities[{index}].center") if item.get("center") is not None else None
            radius = parse_optional_length(item, "radius", f"building.reference_geometry.{group.get('id', index)}.entities[{index}].radius")
            start_angle = as_float(item["start_angle"], f"building.reference_geometry.{group.get('id', index)}.entities[{index}].start_angle") if item.get("start_angle") is not None else None
            end_angle = as_float(item["end_angle"], f"building.reference_geometry.{group.get('id', index)}.entities[{index}].end_angle") if item.get("end_angle") is not None else None
            entities.append(
                ReferenceEntity(
                    kind=kind,
                    layer=layer,
                    points=points,
                    closed=closed,
                    start=start,
                    end=end,
                    center=center,
                    radius=radius,
                    start_angle=start_angle,
                    end_angle=end_angle,
                )
            )
        groups.append(
            ReferenceGroup(
                id=str(group["id"]),
                source_layer=str(group["source_layer"]) if group.get("source_layer") else None,
                note=str(group["note"]) if group.get("note") else None,
                entities=tuple(entities),
            )
        )
    return tuple(groups)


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
            role=str(item["role"]) if item.get("role") else None,
            thickness=parse_optional_length(item, "thickness", f"building.walls.{item['id']}.thickness"),
            source=str(item["source"]) if item.get("source") else None,
        )
        for item in building_data.get("walls", [])
    )
    spaces_list = []
    for item in building_data.get("spaces", []):
        boundary = parse_space_boundary(item, str(item["id"]))
        spaces_list.append(
            Space(
                id=str(item["id"]),
                name=str(item["name"]),
                type=str(item.get("type", "")),
                boundary=boundary,
                note=str(item["note"]) if item.get("note") else None,
                boundary_error=None if len(item.get("boundary", [])) == len(boundary) else "malformed boundary points were skipped",
                program=item.get("program"),
            )
        )
    spaces = tuple(spaces_list)
    footprint = Footprint(
        id=str(building_data["id"]),
        name=str(building_data["name"]),
        x=parse_length_inches(footprint_data["x"], "building.footprint.x"),
        y=parse_length_inches(footprint_data["y"], "building.footprint.y"),
        width=parse_length_inches(footprint_data["width"], "building.footprint.width"),
        depth=parse_length_inches(footprint_data["depth"], "building.footprint.depth"),
        walls=walls,
    )
    reference_geometry = parse_reference_geometry(building_data)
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
    sheets = parse_sheets(data)
    circuits = tuple(
        Circuit(
            id=str(item["id"]),
            panel_id=str(item["panel_id"]),
            breaker=parse_optional_int(item, "breaker"),
            voltage=parse_optional_float(item, "voltage", f"circuits.{item['id']}.voltage"),
            phase=str(item["phase"]) if item.get("phase") else None,
            poles=parse_optional_int(item, "poles"),
            description=str(item["description"]) if item.get("description") else None,
            load_va=parse_optional_float(item, "load_va", f"circuits.{item['id']}.load_va"),
            label=str(item["label"]),
            devices=tuple(str(device_id) for device_id in item.get("devices", [])),
            connection_sequence=tuple(str(device_id) for device_id in item.get("connection_sequence", item.get("devices", []))),
            connection_style=str(item.get("connection_style", "symbolic_loop")),
            homerun=parse_bool(item.get("homerun"), default="homerun_from" in item or "homerun_target" in item),
            homerun_target=str(item["homerun_target"]) if item.get("homerun_target") else str(item["homerun_from"]) if item.get("homerun_from") else None,
            route_points=tuple(item.get("route_points", [])),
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
                load_note=str(item["load_note"]) if item.get("load_note") else None,
                controls=tuple(str(control_id) for control_id in item.get("controls", [])),
                controlled_by=str(item["controlled_by"]) if item.get("controlled_by") else None,
                always_on=parse_bool(item.get("always_on"), default=False),
                unswitched=parse_bool(item.get("unswitched"), default=False),
                circuit_ids=tuple(device_circuit_ids.get(device_id, [])),
            )
        )

    return DesignModel(
        project=project,
        footprint=footprint,
        spaces=spaces,
        reference_geometry=reference_geometry,
        panels=panels,
        sheets=sheets,
        devices=tuple(devices),
        circuits=circuits,
    )


def circuit_load_va(model: DesignModel, circuit: Circuit) -> tuple[float | None, str]:
    if circuit.load_va is not None:
        return circuit.load_va, "explicit"

    total = 0.0
    found_load = False
    devices = model.device_by_id
    for device_id in circuit.devices:
        device = devices.get(device_id)
        if device is None:
            continue
        if device.load_va is not None:
            total += device.load_va
            found_load = True
        elif device.load_watts is not None:
            total += device.load_watts
            found_load = True

    if found_load:
        return total, "computed from device loads"
    return None, "unknown"


def format_load(load_va: float | None) -> str:
    return f"{format_number(load_va)} VA" if load_va is not None else "unknown"


def circuits_for_panel(model: DesignModel, panel_id: str) -> list[Circuit]:
    return [circuit for circuit in model.circuits if circuit.panel_id == panel_id]


def sheet_device_ids(model: DesignModel, sheet: Sheet) -> set[str]:
    if not sheet.device_types:
        return {device.id for device in model.devices}
    return {device.id for device in model.devices if device.type in sheet.device_types}


def sheet_circuit_ids(model: DesignModel, sheet: Sheet) -> set[str]:
    if not sheet.circuit_ids:
        return {circuit.id for circuit in model.circuits}
    return set(sheet.circuit_ids)


def sheet_symbol_types(model: DesignModel, sheet: Sheet) -> list[str]:
    symbols: list[str] = []
    if sheet.show_panels:
        symbols.append("panel")
    for device_type in sheet.device_types:
        if device_type not in symbols:
            symbols.append(device_type)
    for circuit in model.circuits:
        if circuit.id in sheet_circuit_ids(model, sheet) and circuit.homerun:
            symbols.append("homerun")
            break
    if sheet.show_controls:
        symbols.append("control_line")
    return symbols


def sheet_metadata_value(sheet: Sheet, field_name: str) -> str:
    value = getattr(sheet, field_name)
    if value:
        return value
    if field_name == "date":
        return date.today().isoformat()
    if field_name == "scale_note":
        return "Scale as noted"
    if field_name == "status":
        return "Draft / Not for Construction"
    return ""


def sheet_paper_size(sheet: Sheet) -> tuple[float, float]:
    if not sheet.paper_size:
        return PAPER_SIZES["ARCH_D"]
    paper_size = sheet.paper_size.upper()
    if paper_size in PAPER_SIZES:
        return PAPER_SIZES[paper_size]
    if match := re.fullmatch(r"(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)", paper_size.lower()):
        return (float(match.group(1)), float(match.group(2)))
    return PAPER_SIZES["ARCH_D"]


def sheet_layout(model: DesignModel, sheet: Sheet) -> SheetLayout:
    paper_width, paper_height = sheet_paper_size(sheet)
    margin = sheet.margin if sheet.margin is not None else 0.5
    scale_factor = parse_scale_factor(sheet.scale or sheet.scale_note)
    title_w = TITLE_BLOCK_WIDTH
    title_h = TITLE_BLOCK_HEIGHT
    legend_h = LEGEND_HEIGHT
    title_x0 = paper_width - margin - title_w
    title_y0 = margin
    drawing_x0 = margin
    drawing_y0 = margin
    drawing_x1 = title_x0 - PANEL_GUTTER
    drawing_y1 = paper_height - margin
    legend_x0 = title_x0
    legend_y0 = title_y0 + title_h + PANEL_GUTTER
    legend_x1 = paper_width - margin
    legend_y1 = min(paper_height - margin, legend_y0 + legend_h)

    fp = model.footprint
    scaled_w = fp.width * scale_factor
    scaled_h = fp.depth * scale_factor
    area_w = drawing_x1 - drawing_x0
    area_h = drawing_y1 - drawing_y0
    plan_x = drawing_x0 + max(0, (area_w - scaled_w) / 2) - fp.x * scale_factor
    plan_y = drawing_y0 + max(0, (area_h - scaled_h) / 2) - fp.y * scale_factor
    return SheetLayout(
        paper_width=paper_width,
        paper_height=paper_height,
        margin=margin,
        scale_factor=scale_factor,
        drawing_area=(drawing_x0, drawing_y0, drawing_x1, drawing_y1),
        title_block=(title_x0, title_y0, paper_width - margin, title_y0 + title_h),
        legend_area=(legend_x0, legend_y0, legend_x1, legend_y1),
        plan_origin=(plan_x, plan_y),
    )


def sheet_point(layout: SheetLayout, point: tuple[float, float]) -> tuple[float, float]:
    return (
        layout.plan_origin[0] + point[0] * layout.scale_factor,
        layout.plan_origin[1] + point[1] * layout.scale_factor,
    )


def sheet_len(layout: SheetLayout, value: float) -> float:
    return value * layout.scale_factor


def point_in_polygon(point: tuple[float, float], polygon: tuple[tuple[float, float], ...]) -> bool:
    x, y = point
    inside = False
    if len(polygon) < 3:
        return False
    points = list(polygon)
    for i in range(len(points)):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % len(points)]
        if ((y1 > y) != (y2 > y)):
            denom = y2 - y1
            if denom == 0:
                continue
            x_intersect = (x2 - x1) * (y - y1) / denom + x1
            if x < x_intersect:
                inside = not inside
    return inside


def normalize_report_text(value: str) -> str:
    return " ".join(value.strip().split())


def wall_inward_unit_vector(wall: Wall) -> tuple[float, float]:
    dx = wall.end[0] - wall.start[0]
    dy = wall.end[1] - wall.start[1]
    if abs(dx) >= abs(dy):
        if wall.interior == "north":
            return (0.0, 1.0)
        if wall.interior == "south":
            return (0.0, -1.0)
    else:
        if wall.interior == "east":
            return (1.0, 0.0)
        if wall.interior == "west":
            return (-1.0, 0.0)
    return (0.0, 0.0)


def zone_matches_for_point(model: DesignModel, point: tuple[float, float]) -> list[Space]:
    matches: list[Space] = []
    for space in model.spaces:
        if len(space.boundary) < 3:
            continue
        if point_in_polygon(point, space.boundary):
            matches.append(space)
    return matches


def compute_device_zone_matches(model: DesignModel) -> dict[str, list[Space]]:
    matches: dict[str, list[Space]] = {device.id: [] for device in model.devices}
    for device in model.devices:
        direct_matches = zone_matches_for_point(model, (device.x, device.y))
        if direct_matches:
            matches[device.id].extend(direct_matches)
            continue
        if not device.placement:
            continue
        wall = model.wall_by_id.get(str(device.placement.get("wall", "")))
        if wall is None:
            continue
        nx, ny = wall_inward_unit_vector(wall)
        if nx == 0.0 and ny == 0.0:
            continue
        tolerance_point = (
            device.x + nx * ZONE_WALL_MEMBERSHIP_TOLERANCE,
            device.y + ny * ZONE_WALL_MEMBERSHIP_TOLERANCE,
        )
        tolerance_matches = zone_matches_for_point(model, tolerance_point)
        if tolerance_matches:
            matches[device.id].extend(tolerance_matches)
    return matches


def validate(model: DesignModel) -> dict[str, Any]:
    warnings: list[dict[str, str]] = []
    panel_ids = set(model.panel_by_id)
    device_ids = set(model.device_by_id)
    wall_ids = set(model.wall_by_id)
    circuit_ids = set(model.circuit_by_id)
    known_device_types = {device.type for device in model.devices}
    device_sheet_ids: dict[str, list[str]] = {device.id: [] for device in model.devices}
    device_zone_matches = compute_device_zone_matches(model)

    for sheet in model.sheets:
        if not sheet.title:
            warnings.append({"id": sheet.id, "message": "Sheet has no title"})
        for field_name in ("date", "scale_note", "status"):
            if not getattr(sheet, field_name):
                warnings.append({"id": sheet.id, "severity": "info", "message": f"Sheet title block metadata missing {field_name}"})
        for device_type in sheet.device_types:
            if device_type not in known_device_types and device_type != "equipment":
                warnings.append({"id": sheet.id, "message": f"Sheet references unknown device type {device_type}"})
            if device_type not in LEGEND_ENTRIES:
                warnings.append({"id": sheet.id, "message": f"Sheet includes device type {device_type} with no legend entry"})
        for circuit_id in sheet.circuit_ids:
            if circuit_id not in circuit_ids:
                warnings.append({"id": sheet.id, "message": f"Sheet references unknown circuit {circuit_id}"})
        for layer in sheet.layers:
            if layer not in LAYERS:
                warnings.append({"id": sheet.id, "message": f"Sheet references unknown layer {layer}"})
        for symbol_type in sheet_symbol_types(model, sheet):
            if symbol_type not in LEGEND_ENTRIES:
                warnings.append({"id": sheet.id, "message": f"Sheet symbol type {symbol_type} has no legend entry"})
        if sheet.kind == "plan":
            layout = sheet_layout(model, sheet)
            dx0, dy0, dx1, dy1 = layout.drawing_area
            scaled_w = model.footprint.width * layout.scale_factor
            scaled_h = model.footprint.depth * layout.scale_factor
            if scaled_w > dx1 - dx0 or scaled_h > dy1 - dy0:
                warnings.append({"id": sheet.id, "message": "Plan geometry does not fit inside drawing area at selected scale"})
            tx0, ty0, tx1, ty1 = layout.title_block
            lx0, ly0, lx1, ly1 = layout.legend_area
            if not (tx0 >= dx1 or tx1 <= dx0 or ty0 >= dy1 or ty1 <= dy0):
                warnings.append({"id": sheet.id, "message": "Title block overlaps drawing area"})
            if not (lx0 >= dx1 or lx1 <= dx0 or ly0 >= dy1 or ly1 <= dy0):
                warnings.append({"id": sheet.id, "message": "Legend overlaps drawing area"})
            for device_id in sheet_device_ids(model, sheet):
                device_sheet_ids.setdefault(device_id, []).append(sheet.id)

    if not math.isclose(model.footprint.width, 696, abs_tol=0.01) or not math.isclose(model.footprint.depth, 456, abs_tol=0.01):
        warnings.append({"id": model.footprint.id, "message": "Rendered footprint is not 696 in x 456 in"})

    a201_wall_ids = {wall.id for wall in model.footprint.walls if wall.source and "A201" in wall.source}
    if not a201_wall_ids:
        warnings.append({"id": model.footprint.id, "message": "No A201 baseline walls are rendered"})

    if not model.spaces:
        warnings.append({"id": model.footprint.id, "message": "Project baseline has no spaces/zones"})

    for space in model.spaces:
        if len(space.boundary) < 3:
            warnings.append({"id": space.id, "severity": "info", "message": "Space boundary has fewer than 3 points"})
        elif not all(isinstance(point, tuple) and len(point) == 2 for point in space.boundary):
            warnings.append({"id": space.id, "severity": "info", "message": "Space boundary is malformed"})
        if space.boundary_error:
            warnings.append({"id": space.id, "severity": "info", "message": "Space boundary is malformed"})
        if space.note and "TODO" in space.note.upper():
            warnings.append({"id": space.id, "severity": "info", "message": "Space has unresolved/ambiguous imported geometry note"})
        if space.program and program_contains_draft_text(space):
            warnings.append({"id": space.id, "severity": "info", "message": "Zone electrical program contains draft/TODO items"})

    ambiguous_wall_ids = [
        wall.id
        for wall in model.footprint.walls
        if wall.role and any(token in wall.role.lower() for token in ("ambiguous", "todo"))
    ]
    for wall_id in ambiguous_wall_ids:
        warnings.append({"id": wall_id, "severity": "info", "message": "Wall has unresolved/ambiguous imported geometry note"})

    for device_id, assigned_sheets in device_sheet_ids.items():
        if not assigned_sheets:
            warnings.append({"id": device_id, "message": "Device is on no sheet"})
        if len(assigned_sheets) > 1:
            duplicate_allowed = any(model.sheet_by_id[sheet_id].allow_duplicate_devices for sheet_id in assigned_sheets)
            if not duplicate_allowed:
                warnings.append({"id": device_id, "message": f"Device appears on multiple sheets: {', '.join(assigned_sheets)}"})
        zone_matches = device_zone_matches.get(device_id, [])
        if not zone_matches:
            warnings.append({"id": device_id, "severity": "info", "message": "Device is outside all known zones"})
        elif len(zone_matches) > 1:
            zone_text = ", ".join(space.id for space in zone_matches)
            warnings.append({"id": device_id, "severity": "info", "message": f"Device falls in multiple zones: {zone_text}"})

    for device in model.devices:
        if device.placement:
            wall_id = device.placement.get("wall")
            if wall_id not in wall_ids:
                warnings.append({"id": device.id, "message": f"Unknown wall {wall_id}"})
            if "offset" not in device.placement:
                warnings.append({"id": device.id, "message": "Wall-relative placement is missing offset"})
        if not device.circuit_ids and device.type not in UNCIRCUITIZED_DEVICE_TYPES:
            warnings.append({"id": device.id, "message": "Device is not assigned to a circuit"})
        if device.type == "equipment" and device.load_va is None and device.load_watts is None:
            warnings.append({"id": device.id, "severity": "info", "message": "Equipment placeholder load is unknown"})
        if device.circuit_id and device.circuit_id not in circuit_ids:
            warnings.append({"id": device.id, "message": f"Device references missing circuit {device.circuit_id}"})
        elif device.circuit_id and device.circuit_id not in device.circuit_ids:
            warnings.append({"id": device.id, "message": f"Device circuit_id {device.circuit_id} is not present in circuit membership"})
        if (device.load_va is not None or device.load_watts is not None) and not device.circuit_ids:
            warnings.append({"id": device.id, "message": "Device has load but no circuit"})
        if device.type == "switch":
            for controlled_id in device.controls:
                if controlled_id not in device_ids:
                    warnings.append({"id": device.id, "message": f"Switch controls missing device {controlled_id}"})
        if device.type == "light":
            if not device.circuit_ids:
                warnings.append({"id": device.id, "message": "Light has no circuit"})
            if not device.controlled_by and not device.always_on and not device.unswitched:
                warnings.append({"id": device.id, "message": "Light has no controlling switch"})
            elif device.controlled_by and device.controlled_by not in device_ids:
                warnings.append({"id": device.id, "message": f"Light controlled_by references missing switch {device.controlled_by}"})

    for panel in model.panels:
        if not circuits_for_panel(model, panel.id):
            warnings.append({"id": panel.id, "message": "Panel has no circuits"})

    for circuit in model.circuits:
        if not circuit.devices:
            warnings.append({"id": circuit.id, "message": "Circuit has no devices"})
        if circuit.breaker is None:
            warnings.append({"id": circuit.id, "message": "Circuit has no breaker field"})
        if circuit.panel_id not in panel_ids:
            warnings.append({"id": circuit.id, "message": f"Unknown panel {circuit.panel_id}"})
        load_va, load_source = circuit_load_va(model, circuit)
        if load_va is None:
            warnings.append({"id": circuit.id, "severity": "info", "message": f"Circuit load is unknown ({load_source})"})
        if circuit.connection_style == "symbolic_loop" and len(circuit.connection_sequence) < 2:
            warnings.append({"id": circuit.id, "message": "symbolic_loop connection style needs at least 2 devices"})
        if circuit.homerun and circuit.homerun_target and circuit.homerun_target not in device_ids:
            warnings.append({"id": circuit.id, "message": f"Unknown homerun target device {circuit.homerun_target}"})
        for device_id in circuit.devices:
            if device_id not in device_ids:
                warnings.append({"id": circuit.id, "message": f"Unknown device {device_id}"})
        for device_id in circuit.connection_sequence:
            if device_id not in device_ids:
                warnings.append({"id": circuit.id, "message": f"Connection sequence references missing device {device_id}"})
            elif device_id not in circuit.devices:
                warnings.append({"id": circuit.id, "message": f"Connection sequence includes device {device_id} not on this circuit"})
        for index, point in enumerate(circuit.route_points):
            try:
                parse_point(point, f"circuits.{circuit.id}.route_points[{index}]")
            except ValueError:
                warnings.append({"id": circuit.id, "message": f"Route point {index} is malformed"})

    blocking_warnings = [warning for warning in warnings if warning.get("severity") != "info"]
    return {
        "status": "pass" if not blocking_warnings else "warning",
        "warning_count": len(warnings),
        "blocking_warning_count": len(blocking_warnings),
        "warnings": warnings,
        "units": {
            "canonical_drawing_unit": CANONICAL_UNITS,
            "project_units": model.project.units,
        },
        "summary": {
            "panels": len(model.panels),
            "sheets": len(model.sheets),
            "walls": len(model.footprint.walls),
            "spaces": len(model.spaces),
            "devices": len(model.devices),
            "circuits": len(model.circuits),
        },
    }


def add_layers(doc: ezdxf.EzDxf) -> None:
    for name, (color, description) in LAYERS.items():
        layer = doc.layers.add(name, color=color)
        if name == "E-CONTROL" and "DASHED" in doc.linetypes:
            layer.dxf.linetype = "DASHED"
        try:
            layer.description = description
        except Exception:
            pass


def add_text(msp: Any, text: str, point: tuple[float, float], height: float = 8.0, layer: str = "E-ANNO") -> None:
    entity = msp.add_text(text, dxfattribs={"layer": layer, "height": height})
    entity.set_placement(point)


def draw_legend_symbol(msp: Any, symbol_type: str, x: float, y: float) -> None:
    if symbol_type == "receptacle":
        msp.add_circle((x, y), 0.08, dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 0.06, y - 0.03), (x + 0.06, y - 0.03), dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 0.06, y + 0.03), (x + 0.06, y + 0.03), dxfattribs={"layer": "E-DEVICE"})
    elif symbol_type == "switch":
        msp.add_circle((x, y), 0.08, dxfattribs={"layer": "E-DEVICE"})
        add_text(msp, "S", (x - 0.04, y - 0.05), 0.08, "E-DEVICE")
    elif symbol_type == "light":
        msp.add_circle((x, y), 0.1, dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 0.07, y - 0.07), (x + 0.07, y + 0.07), dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 0.07, y + 0.07), (x + 0.07, y - 0.07), dxfattribs={"layer": "E-DEVICE"})
    elif symbol_type == "panel":
        msp.add_lwpolyline([(x - 0.08, y - 0.1), (x + 0.08, y - 0.1), (x + 0.08, y + 0.1), (x - 0.08, y + 0.1)], close=True, dxfattribs={"layer": "E-PANEL"})
    elif symbol_type == "equipment":
        msp.add_lwpolyline([(x - 0.09, y - 0.09), (x + 0.09, y - 0.09), (x + 0.09, y + 0.09), (x - 0.09, y + 0.09)], close=True, dxfattribs={"layer": "E-DEVICE"})
        add_text(msp, "EQ", (x - 0.05, y - 0.04), 0.08, "E-DEVICE")
    elif symbol_type == "homerun":
        msp.add_line((x - 0.14, y), (x + 0.14, y), dxfattribs={"layer": "E-CIRCUIT"})
        draw_arrowhead(msp, (x - 0.14, y), (x + 0.14, y), "E-CIRCUIT", size=0.08)
    elif symbol_type == "control_line":
        msp.add_line((x - 0.14, y), (x + 0.14, y), dxfattribs={"layer": "E-CONTROL"})


def draw_sheet_frame(msp: Any, layout: SheetLayout) -> None:
    msp.add_lwpolyline(
        [(0, 0), (layout.paper_width, 0), (layout.paper_width, layout.paper_height), (0, layout.paper_height)],
        close=True,
        dxfattribs={"layer": "E-ANNO"},
    )
    m = layout.margin
    msp.add_lwpolyline(
        [(m, m), (layout.paper_width - m, m), (layout.paper_width - m, layout.paper_height - m), (m, layout.paper_height - m)],
        close=True,
        dxfattribs={"layer": "E-ANNO"},
    )


def draw_sheet_furniture(msp: Any, model: DesignModel, sheet: Sheet, layout: SheetLayout) -> None:
    title_x, title_y, title_x1, title_y1 = layout.title_block
    title_w = title_x1 - title_x
    title_h = title_y1 - title_y
    msp.add_lwpolyline(
        [(title_x, title_y), (title_x + title_w, title_y), (title_x + title_w, title_y + title_h), (title_x, title_y + title_h)],
        close=True,
        dxfattribs={"layer": "E-ANNO"},
    )
    add_text(msp, model.project.name, (title_x + 0.25, title_y + title_h - 0.35), 0.16, "E-ANNO")
    add_text(msp, f"{sheet.id} {sheet.title}", (title_x + 0.25, title_y + title_h - 0.72), 0.16, "E-ANNO")
    add_text(msp, f"Date: {sheet_metadata_value(sheet, 'date')}", (title_x + 0.25, title_y + title_h - 1.08), 0.11, "E-ANNO")
    add_text(msp, f"Scale: {sheet_metadata_value(sheet, 'scale_note')}", (title_x + 0.25, title_y + title_h - 1.38), 0.11, "E-ANNO")
    add_text(msp, f"Status: {sheet_metadata_value(sheet, 'status')}", (title_x + 0.25, title_y + title_h - 1.68), 0.11, "E-ANNO")
    if sheet.drawn_by:
        add_text(msp, f"Drawn: {sheet.drawn_by}", (title_x + 0.25, title_y + 0.45), 0.11, "E-ANNO")
    if sheet.checked_by:
        add_text(msp, f"Checked: {sheet.checked_by}", (title_x + 3.75, title_y + 0.45), 0.11, "E-ANNO")

    legend_x, legend_y, legend_x1, legend_y1 = layout.legend_area
    msp.add_lwpolyline(
        [(legend_x, legend_y), (legend_x1, legend_y), (legend_x1, legend_y1), (legend_x, legend_y1)],
        close=True,
        dxfattribs={"layer": "E-ANNO"},
    )
    add_text(msp, "Legend", (legend_x + 0.2, legend_y1 - 0.35), 0.16, "E-ANNO")
    y = legend_y1 - 0.7
    for symbol_type in sheet_symbol_types(model, sheet):
        label = LEGEND_ENTRIES.get(symbol_type, symbol_type)
        draw_legend_symbol(msp, symbol_type, legend_x + 0.35, y + 0.05)
        add_text(msp, label, (legend_x + 0.75, y), 0.11, "E-ANNO")
        y -= 0.33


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


def draw_device_on_sheet(msp: Any, device: Device, circuit_ids: list[str], layout: SheetLayout) -> None:
    x, y = sheet_point(layout, (device.x, device.y))
    s = layout.scale_factor
    if device.type == "receptacle":
        msp.add_circle((x, y), 7 * s, dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 5 * s, y - 3 * s), (x + 5 * s, y - 3 * s), dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 5 * s, y + 3 * s), (x + 5 * s, y + 3 * s), dxfattribs={"layer": "E-DEVICE"})
    elif device.type == "switch":
        msp.add_circle((x, y), 7 * s, dxfattribs={"layer": "E-DEVICE"})
        add_text(msp, "S", (x - 3 * s, y - 4 * s), 8 * s, "E-DEVICE")
    elif device.type == "light":
        msp.add_circle((x, y), 11 * s, dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 8 * s, y - 8 * s), (x + 8 * s, y + 8 * s), dxfattribs={"layer": "E-DEVICE"})
        msp.add_line((x - 8 * s, y + 8 * s), (x + 8 * s, y - 8 * s), dxfattribs={"layer": "E-DEVICE"})
    elif device.type == "equipment":
        msp.add_lwpolyline(
            [(x - 8 * s, y - 8 * s), (x + 8 * s, y - 8 * s), (x + 8 * s, y + 8 * s), (x - 8 * s, y + 8 * s)],
            close=True,
            dxfattribs={"layer": "E-DEVICE"},
        )
        add_text(msp, "EQ", (x - 4 * s, y - 4 * s), 8 * s, "E-DEVICE")
    else:
        msp.add_circle((x, y), 5 * s, dxfattribs={"layer": "E-DEVICE"})

    label_x = x + DEVICE_LABEL_OFFSET[0] * s
    label_y = y + DEVICE_LABEL_OFFSET[1] * s
    add_text(msp, device.label, (label_x, label_y), DEVICE_LABEL_HEIGHT * s, "E-ANNO")
    if circuit_ids:
        add_text(msp, "/".join(circuit_ids), (label_x, label_y - DEVICE_LABEL_LINE_GAP * s), DEVICE_LABEL_HEIGHT * s, "E-ANNO")


def loopy_points(points: list[tuple[float, float]], amplitude: float = 8) -> list[tuple[float, float]]:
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
            offset = amplitude * math.sin(t * math.pi * 2 * loops)
            result.append((sx + dx * t + nx * offset, sy + dy * t + ny * offset))
        result.append(end)
    return result


def draw_arrowhead(msp: Any, start: tuple[float, float], end: tuple[float, float], layer: str, size: float = 8) -> None:
    sx, sy = start
    ex, ey = end
    dx = ex - sx
    dy = ey - sy
    length = math.hypot(dx, dy)
    if length == 0:
        return
    ux = dx / length
    uy = dy / length
    px = -uy
    py = ux
    base = (ex - ux * size, ey - uy * size)
    left = (base[0] + px * size * 0.45, base[1] + py * size * 0.45)
    right = (base[0] - px * size * 0.45, base[1] - py * size * 0.45)
    msp.add_line(end, left, dxfattribs={"layer": layer})
    msp.add_line(end, right, dxfattribs={"layer": layer})


def draw_homerun(msp: Any, circuit: Circuit, panel: Panel, source: Device) -> None:
    start = (source.x, source.y)
    end = (panel.x, panel.y)
    msp.add_line(start, end, dxfattribs={"layer": "E-CIRCUIT"})
    draw_arrowhead(msp, start, end, "E-CIRCUIT")
    add_text(msp, f"HR {circuit.id} -> {panel.id}", ((start[0] + end[0]) / 2 + 8, (start[1] + end[1]) / 2 + 8), 5, "E-ANNO")


def draw_control_relationships(msp: Any, model: DesignModel, visible_device_ids: set[str]) -> None:
    devices = model.device_by_id
    for switch in model.devices:
        if switch.type != "switch" or switch.id not in visible_device_ids:
            continue
        for controlled_id in switch.controls:
            if controlled_id not in visible_device_ids:
                continue
            controlled = devices.get(controlled_id)
            if controlled is None:
                continue
            msp.add_line((switch.x, switch.y), (controlled.x, controlled.y), dxfattribs={"layer": "E-CONTROL"})
            midpoint = ((switch.x + controlled.x) / 2 + 6, (switch.y + controlled.y) / 2 + 6)
            add_text(msp, f"{switch.label}->{controlled.label}", midpoint, 4, "E-ANNO")


def draw_control_relationships_on_sheet(msp: Any, model: DesignModel, visible_device_ids: set[str], layout: SheetLayout) -> None:
    devices = model.device_by_id
    for switch in model.devices:
        if switch.type != "switch" or switch.id not in visible_device_ids:
            continue
        for controlled_id in switch.controls:
            if controlled_id not in visible_device_ids:
                continue
            controlled = devices.get(controlled_id)
            if controlled is None:
                continue
            start = sheet_point(layout, (switch.x, switch.y))
            end = sheet_point(layout, (controlled.x, controlled.y))
            msp.add_line(start, end, dxfattribs={"layer": "E-CONTROL"})
            midpoint = ((start[0] + end[0]) / 2 + 6 * layout.scale_factor, (start[1] + end[1]) / 2 + 6 * layout.scale_factor)
            add_text(msp, f"{switch.label}->{controlled.label}", midpoint, 4 * layout.scale_factor, "E-ANNO")


def should_draw_homerun(circuit: Circuit) -> bool:
    return circuit.homerun and circuit.connection_style in {"symbolic_loop", "homerun_only"}


def render_circuit(msp: Any, model: DesignModel, circuit: Circuit, visible_device_ids: set[str]) -> None:
    devices = model.device_by_id
    panels = model.panel_by_id

    if circuit.connection_style == "symbolic_loop":
        sequence_devices = [
            devices[device_id]
            for device_id in circuit.connection_sequence
            if device_id in devices and device_id in visible_device_ids
        ]
        if len(sequence_devices) > 1:
            msp.add_lwpolyline(
                loopy_points([(device.x, device.y) for device in sequence_devices]),
                dxfattribs={"layer": "E-CIRCUIT"},
            )

    if (
        should_draw_homerun(circuit)
        and circuit.panel_id in panels
        and circuit.homerun_target in devices
        and circuit.homerun_target in visible_device_ids
    ):
        draw_homerun(msp, circuit, panels[circuit.panel_id], devices[circuit.homerun_target])


def draw_homerun_on_sheet(msp: Any, circuit: Circuit, panel: Panel, source: Device, layout: SheetLayout) -> None:
    start = sheet_point(layout, (source.x, source.y))
    end = sheet_point(layout, (panel.x, panel.y))
    msp.add_line(start, end, dxfattribs={"layer": "E-CIRCUIT"})
    draw_arrowhead(msp, start, end, "E-CIRCUIT", size=8 * layout.scale_factor)
    add_text(msp, f"HR {circuit.id} -> {panel.id}", ((start[0] + end[0]) / 2 + 8 * layout.scale_factor, (start[1] + end[1]) / 2 + 8 * layout.scale_factor), 5 * layout.scale_factor, "E-ANNO")


def render_circuit_on_sheet(msp: Any, model: DesignModel, circuit: Circuit, visible_device_ids: set[str], layout: SheetLayout) -> None:
    devices = model.device_by_id
    panels = model.panel_by_id

    if circuit.connection_style == "symbolic_loop":
        sequence_points = [
            sheet_point(layout, (devices[device_id].x, devices[device_id].y))
            for device_id in circuit.connection_sequence
            if device_id in devices and device_id in visible_device_ids
        ]
        if len(sequence_points) > 1:
            msp.add_lwpolyline(loopy_points(sequence_points, amplitude=8 * layout.scale_factor), dxfattribs={"layer": "E-CIRCUIT"})

    if (
        should_draw_homerun(circuit)
        and circuit.panel_id in panels
        and circuit.homerun_target in devices
        and circuit.homerun_target in visible_device_ids
    ):
        draw_homerun_on_sheet(msp, circuit, panels[circuit.panel_id], devices[circuit.homerun_target], layout)


def draw_reference_entity(msp: Any, entity: ReferenceEntity, layout: SheetLayout) -> None:
    layer = entity.layer
    if entity.kind in {"polyline", "lwpolyline"}:
        msp.add_lwpolyline(
            [sheet_point(layout, point) for point in entity.points],
            close=entity.closed,
            dxfattribs={"layer": layer},
        )
    elif entity.kind == "line" and entity.start and entity.end:
        msp.add_line(sheet_point(layout, entity.start), sheet_point(layout, entity.end), dxfattribs={"layer": layer})
    elif entity.kind == "arc" and entity.center and entity.radius is not None and entity.start_angle is not None and entity.end_angle is not None:
        msp.add_arc(
            sheet_point(layout, entity.center),
            sheet_len(layout, entity.radius),
            entity.start_angle,
            entity.end_angle,
            dxfattribs={"layer": layer},
        )


def draw_background_reference(msp: Any, model: DesignModel, layout: SheetLayout) -> None:
    fp = model.footprint
    if model.reference_geometry:
        for group in model.reference_geometry:
            for entity in group.entities:
                draw_reference_entity(msp, entity, layout)
    elif model.footprint.walls:
        for wall in model.footprint.walls:
            draw_wall_on_sheet(msp, wall, layout)
    else:
        corners = [
            sheet_point(layout, (fp.x, fp.y)),
            sheet_point(layout, (fp.x + fp.width, fp.y)),
            sheet_point(layout, (fp.x + fp.width, fp.y + fp.depth)),
            sheet_point(layout, (fp.x, fp.y + fp.depth)),
        ]
        msp.add_lwpolyline(corners, close=True, dxfattribs={"layer": "A-WALL"})
    add_text(msp, f"{fp.name} ({fp.id})", sheet_point(layout, (fp.x + 12, fp.y + fp.depth - 24)), 7 * layout.scale_factor, "E-ANNO")


def wall_layer(wall: Wall) -> str:
    if wall.id == "W-FIRE-MAKER-ADU" or wall.role == "fire_partition":
        return "A-WALL-FIRE"
    return "A-WALL"


def draw_wall_on_sheet(msp: Any, wall: Wall, layout: SheetLayout) -> None:
    start = sheet_point(layout, wall.start)
    end = sheet_point(layout, wall.end)
    attrs: dict[str, Any] = {"layer": wall_layer(wall)}
    if wall.thickness is not None:
        attrs["const_width"] = max(wall.thickness * layout.scale_factor, 0.01)
    msp.add_lwpolyline([start, end], dxfattribs=attrs)


def render_dxf(model: DesignModel, sheet: Sheet, path: pathlib.Path) -> None:
    doc = ezdxf.new("R2013", setup=True)
    doc.header["$INSUNITS"] = 1
    add_layers(doc)
    msp = doc.modelspace()
    layout = sheet_layout(model, sheet)
    draw_sheet_frame(msp, layout)

    draw_background_reference(msp, model, layout)

    if sheet.show_panels:
        for panel in model.panels:
            px, py = sheet_point(layout, (panel.x, panel.y))
            sx = layout.scale_factor
            msp.add_lwpolyline(
                [(px - 10 * sx, py - 14 * sx), (px + 10 * sx, py - 14 * sx), (px + 10 * sx, py + 14 * sx), (px - 10 * sx, py + 14 * sx)],
                close=True,
                dxfattribs={"layer": "E-PANEL"},
            )
            add_text(msp, f"{panel.name} {panel.id}", (px + 16 * sx, py - 4 * sx), 6 * sx, "E-PANEL")

    visible_device_ids = sheet_device_ids(model, sheet)
    visible_circuit_ids = sheet_circuit_ids(model, sheet)

    for device in model.devices:
        if device.id in visible_device_ids:
            draw_device_on_sheet(msp, device, circuit_ids_for_device(model, device), layout)

    if sheet.show_controls:
        draw_control_relationships_on_sheet(msp, model, visible_device_ids, layout)

    for circuit in model.circuits:
        if circuit.id in visible_circuit_ids:
            render_circuit_on_sheet(msp, model, circuit, visible_device_ids, layout)

    draw_sheet_furniture(msp, model, sheet, layout)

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


def format_device_report_line(model: DesignModel, device: Device, zone_matches: list[Space]) -> str:
    raw_xy = format_point_raw((device.x, device.y))
    arch_xy = format_point_arch((device.x, device.y))
    zone_text = ", ".join(f"`{space.id}`" for space in zone_matches) if zone_matches else "`unknown`"
    parts = [
        f"`{device.id}`",
        f"label `{device.label}`",
        f"type `{device.type}`",
        f"circuit {circuit_text_for_device(model, device)}",
        f"zone {zone_text}",
        f"placement {placement_text_for_device(device)}",
        f"resolved XY {raw_xy} {CANONICAL_UNITS} = {arch_xy}",
    ]
    if device.height is not None:
        parts.append(f"height {format_feet_inches(device.height)}")
    if device.load_va is not None:
        parts.append(f"load {format_number(device.load_va)} VA")
    if device.load_watts is not None:
        parts.append(f"load {format_number(device.load_watts)} W")
    if device.load_note:
        parts.append(f"load note: {device.load_note}")
    if device.controlled_by:
        controller = model.device_by_id.get(device.controlled_by)
        controller_text = f"`{controller.label}` (`{controller.id}`)" if controller else f"`{device.controlled_by}`"
        parts.append(f"controlled_by {controller_text}")
    if device.controls:
        labels = []
        for controlled_id in device.controls:
            controlled = model.device_by_id.get(controlled_id)
            labels.append(f"`{controlled.label}` (`{controlled.id}`)" if controlled else f"`{controlled_id}`")
        parts.append(f"controls {', '.join(labels)}")
    if device.note:
        parts.append(f"note: {device.note}")
    return "; ".join(parts)


def warnings_for_id(checks: dict[str, Any], item_id: str) -> list[str]:
    return [warning["message"] for warning in checks.get("warnings", []) if warning.get("id") == item_id]


def homerun_drawn_text(model: DesignModel, circuit: Circuit) -> str:
    if not should_draw_homerun(circuit):
        return "no"
    if circuit.panel_id not in model.panel_by_id:
        return "no, missing panel"
    if not circuit.homerun_target or circuit.homerun_target not in model.device_by_id:
        return "no, missing target"
    return f"yes, from `{circuit.homerun_target}`"


def format_circuit_report_line(model: DesignModel, checks: dict[str, Any], circuit: Circuit) -> str:
    breaker = circuit.breaker if circuit.breaker is not None else "none"
    device_list = ", ".join(f"`{device_id}`" for device_id in circuit.devices) or "`none`"
    sequence = ", ".join(f"`{device_id}`" for device_id in circuit.connection_sequence) or "`none`"
    warnings = warnings_for_id(checks, circuit.id)
    warning_text = "; ".join(warnings) if warnings else "none"
    load_va, load_source = circuit_load_va(model, circuit)
    return (
        f"`{circuit.id}` {circuit.label}: panel `{circuit.panel_id}`, breaker {breaker}; "
        f"description {circuit.description or 'none'}; voltage {format_number(circuit.voltage) if circuit.voltage is not None else 'unknown'}; "
        f"poles {circuit.poles if circuit.poles is not None else 'unknown'}; load {format_load(load_va)} ({load_source}); "
        f"devices in order {device_list}; connection sequence {sequence}; "
        f"connection style `{circuit.connection_style}`; homerun drawn {homerun_drawn_text(model, circuit)}; "
        f"warnings: {warning_text}"
    )


def panel_schedule_lines(model: DesignModel) -> list[str]:
    lines = [
        "# Panel Schedule",
        "",
        "| Panel | Circuit | Breaker | Voltage | Poles | Description | Devices | Load | Load Source |",
        "|---|---|---:|---:|---:|---|---|---:|---|",
    ]
    for panel in model.panels:
        panel_circuits = circuits_for_panel(model, panel.id)
        if not panel_circuits:
            lines.append(f"| `{panel.id}` | - | - | - | - | {panel.name}: no circuits | - | unknown | none |")
            continue
        for circuit in panel_circuits:
            load_va, load_source = circuit_load_va(model, circuit)
            devices = ", ".join(f"`{device_id}`" for device_id in circuit.devices) or "`none`"
            lines.append(
                f"| `{panel.id}` | `{circuit.id}` | {circuit.breaker if circuit.breaker is not None else 'unknown'} | "
                f"{format_number(circuit.voltage) if circuit.voltage is not None else 'unknown'} | "
                f"{circuit.poles if circuit.poles is not None else 'unknown'} | "
                f"{circuit.description or ''} | {devices} | {format_load(load_va)} | {load_source} |"
            )
    return lines


def sheet_output_path(sheet: Sheet) -> pathlib.Path:
    return OUT_DIR / sheet.output


def sheet_summary_line(model: DesignModel, sheet: Sheet) -> str:
    symbols = ", ".join(f"`{symbol}`" for symbol in sheet_symbol_types(model, sheet)) or "`none`"
    layout = sheet_layout(model, sheet) if sheet.kind == "plan" else None
    layout_text = ""
    if layout:
        layout_text = (
            f"frame {format_number(layout.paper_width)} x {format_number(layout.paper_height)} in; "
            f"margin {format_number(layout.margin)} in; title block `{sheet.title_block_position}`; "
        )
    metadata = (
        f"date `{sheet_metadata_value(sheet, 'date')}`, "
        f"scale `{sheet_metadata_value(sheet, 'scale_note')}`, "
        f"status `{sheet_metadata_value(sheet, 'status')}`"
    )
    if sheet.kind == "panel_schedule":
        return f"`{sheet.id}` {sheet.title}: panel schedule from full model; {metadata}; legend symbols {symbols}; output `{sheet.output}`"
    device_types = ", ".join(f"`{device_type}`" for device_type in sheet.device_types) if sheet.device_types else "`all`"
    circuit_ids = ", ".join(f"`{circuit_id}`" for circuit_id in sheet.circuit_ids) if sheet.circuit_ids else "`all`"
    return (
        f"`{sheet.id}` {sheet.title}: device types {device_types}; "
        f"circuits {circuit_ids}; {layout_text}{metadata}; legend symbols {symbols}; output `{sheet.output}`"
    )


def format_space_report_line(space: Space, device_ids: list[str]) -> str:
    note = f"; note: {space.note}" if space.note else ""
    devices = ", ".join(f"`{device_id}`" for device_id in device_ids) or "`none`"
    return f"`{space.id}` {space.name} ({space.type}){note}; devices: {devices}"


def project_baseline_lines(model: DesignModel) -> list[str]:
    wall_ids = ", ".join(f"`{wall.id}`" for wall in model.footprint.walls) or "`none`"
    sheet_ids = ", ".join(f"`{sheet.id}`" for sheet in model.sheets) or "`none`"
    background_layers = ", ".join(f"`{layer}`" for layer in sorted({entity.layer for group in model.reference_geometry for entity in group.entities})) or "`none`"
    lines = [
        "## Project Baseline",
        "",
        f"- Footprint: {format_number(model.footprint.width)} in x {format_number(model.footprint.depth)} in "
        f"({format_feet_inches(model.footprint.width)} x {format_feet_inches(model.footprint.depth)})",
        f"- Wall IDs: {wall_ids}",
        f"- Background layers rendered: {background_layers}",
        "- Spaces/zones:",
    ]
    if model.spaces:
        for space in model.spaces:
            note = f": {space.note}" if space.note else ""
            lines.append(f"  - `{space.id}` {space.name} ({space.type}){note}")
    else:
        lines.append("  - `none`")
    lines.extend(
        [
            f"- Panels: {', '.join(f'`{panel.id}`' for panel in model.panels) or '`none`'}",
            f"- Device count: {len(model.devices)}",
            f"- Circuit count: {len(model.circuits)}",
            f"- Sheets generated: {sheet_ids}",
        ]
    )
    return lines


def zone_membership_map(model: DesignModel) -> dict[str, list[Space]]:
    return compute_device_zone_matches(model)


def space_device_map(model: DesignModel, zone_matches: dict[str, list[Space]]) -> dict[str, list[str]]:
    mapping: dict[str, list[str]] = {space.id: [] for space in model.spaces}
    for device in model.devices:
        for space in zone_matches.get(device.id, []):
            mapping.setdefault(space.id, []).append(device.id)
    return mapping


def space_circuit_map(model: DesignModel, space_devices: dict[str, list[str]]) -> dict[str, list[str]]:
    circuit_ids_by_space: dict[str, list[str]] = {space.id: [] for space in model.spaces}
    device_by_id = model.device_by_id
    for space in model.spaces:
        seen: set[str] = set()
        for device_id in space_devices.get(space.id, []):
            device = device_by_id.get(device_id)
            if device is None:
                continue
            for circuit_id in device.circuit_ids:
                if circuit_id not in seen and circuit_id in model.circuit_by_id:
                    circuit_ids_by_space[space.id].append(circuit_id)
                    seen.add(circuit_id)
    return circuit_ids_by_space


def extract_program_items(space: Space) -> dict[str, list[str]]:
    if not space.program:
        return {}
    items: dict[str, list[str]] = {}
    for key, value in space.program.items():
        if isinstance(value, str):
            items[str(key)] = [normalize_report_text(value)]
        elif isinstance(value, list):
            items[str(key)] = [normalize_report_text(str(item)) for item in value]
        else:
            items[str(key)] = [normalize_report_text(str(value))]
    return items


def program_contains_draft_text(space: Space) -> bool:
    items = extract_program_items(space)
    for values in items.values():
        for value in values:
            text = normalize_report_text(value).lower()
            if any(token in text for token in ("todo", "tbd", "draft", "placeholder", "unknown")):
                return True
    return False


def draft_todo_zone_count(model: DesignModel) -> int:
    return sum(1 for space in model.spaces if space.program and program_contains_draft_text(space))


def format_zone_program_line(space: Space, device_ids: list[str]) -> str:
    devices = ", ".join(f"`{device_id}`" for device_id in device_ids) or "`none`"
    pieces = [f"`{space.id}` {space.name} ({space.type})"]
    if space.note:
        pieces.append(f"note: {normalize_report_text(space.note)}")
    pieces.append(f"devices: {devices}")
    return "; ".join(pieces)


def zone_program_lines(model: DesignModel, space_devices: dict[str, list[str]]) -> list[str]:
    lines = [
        "## Zone Electrical Program",
        "",
        f"- Zone membership tolerance for wall-mounted devices: {format_number(ZONE_WALL_MEMBERSHIP_TOLERANCE)} in inward probe before reporting a device outside all known zones.",
    ]
    if not model.spaces:
        lines.append("- `none`")
        return lines
    for space in model.spaces:
        lines.append(f"- {format_zone_program_line(space, space_devices.get(space.id, []))}")
        program = extract_program_items(space)
        if program:
            for key in ("receptacles", "lighting", "switching", "equipment_loads", "todo"):
                if key in program:
                    text = "; ".join(program[key])
                    lines.append(f"  - {key}: {text}")
            for key, values in program.items():
                if key not in {"receptacles", "lighting", "switching", "equipment_loads", "todo"}:
                    text = "; ".join(values)
                    lines.append(f"  - {key}: {text}")
    return lines


def write_report(model: DesignModel, checks: dict[str, Any], path: pathlib.Path, output_paths: list[pathlib.Path]) -> None:
    zone_matches = zone_membership_map(model)
    space_devices = space_device_map(model, zone_matches)
    lines = [
        f"# {model.project.name} Electrical Report",
        "",
        f"- Project ID: `{model.project.id}`",
        f"- Building: `{model.footprint.id}` {model.footprint.name}",
        f"- Canonical drawing unit: `{CANONICAL_UNITS}`",
        f"- Checks: `{checks['status']}` with {checks['warning_count']} warning(s)",
        "",
    ]

    lines.extend(project_baseline_lines(model))

    lines.extend([
        "",
        "## Spaces/Zones",
        "",
    ])
    if model.spaces:
        for space in model.spaces:
            lines.append(f"- {format_space_report_line(space, space_devices.get(space.id, []))}")
    else:
        lines.append("- `none`")

    lines.extend([
        "",
    ])
    lines.extend(zone_program_lines(model, space_devices))

    lines.extend([
        "",
        "## Panels",
        "",
    ])
    for panel in model.panels:
        lines.append(f"- `{panel.id}` {panel.name} at ({panel.x:g}, {panel.y:g})")

    lines.extend(["", "## Generated Sheets", ""])
    for sheet in model.sheets:
        lines.append(f"- {sheet_summary_line(model, sheet)}")

    lines.extend(["", "## Devices", ""])
    device_types = sorted({device.type for device in model.devices})
    for device_type in device_types:
        lines.extend(["", f"### {device_type.title()}", ""])
        for device in [item for item in model.devices if item.type == device_type]:
            lines.append(f"- {format_device_report_line(model, device, zone_matches.get(device.id, []))}")

    lines.extend(["", "## Circuits", ""])
    for circuit in model.circuits:
        lines.append(f"- {format_circuit_report_line(model, checks, circuit)}")

    lines.extend(["", "## Panel Schedule", ""])
    lines.extend(panel_schedule_lines(model)[2:])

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


def equipment_placeholder_count(model: DesignModel) -> int:
    return sum(1 for device in model.devices if device.type == "equipment")


def unresolved_load_count(model: DesignModel) -> int:
    unresolved_devices = sum(1 for device in model.devices if device.type == "equipment" and device.load_va is None and device.load_watts is None)
    unresolved_circuits = sum(1 for circuit in model.circuits if circuit_load_va(model, circuit)[0] is None)
    return unresolved_devices + unresolved_circuits


def review_zone_title(space: Space) -> str:
    return f"{space.id} - {space.name} ({space.type})"


def review_device_line(model: DesignModel, device: Device) -> str:
    circuit_text = circuit_text_for_device(model, device)
    resolved = f"{format_point_raw((device.x, device.y))} {CANONICAL_UNITS} = {format_point_arch((device.x, device.y))}"
    parts = [
        f"`{device.id}`",
        f"label `{device.label}`",
        f"type `{device.type}`",
        f"circuit {circuit_text}",
        f"resolved XY {resolved}",
    ]
    if device.note:
        parts.append(f"note: {normalize_report_text(device.note)}")
    if device.load_note:
        parts.append(f"load note: {normalize_report_text(device.load_note)}")
    if device.load_va is not None:
        parts.append(f"load {format_number(device.load_va)} VA")
    elif device.load_watts is not None:
        parts.append(f"load {format_number(device.load_watts)} W")
    return "; ".join(parts)


def review_circuit_line(model: DesignModel, circuit: Circuit) -> str:
    load_va, load_source = circuit_load_va(model, circuit)
    device_list = ", ".join(f"`{device_id}`" for device_id in circuit.devices) or "`none`"
    parts = [
        f"`{circuit.id}` {circuit.label}",
        f"panel `{circuit.panel_id}`",
        f"breaker {circuit.breaker if circuit.breaker is not None else 'unknown'}",
        f"description {circuit.description or 'none'}",
        f"devices {device_list}",
        f"load {format_load(load_va)} ({load_source})",
    ]
    return "; ".join(parts)


def zone_program_question_lines(space: Space) -> list[str]:
    questions = [
        "What equipment actually belongs in this zone?",
        "Any 240 V loads?",
        "Any dedicated circuits required by design intent?",
        "Preferred switch locations?",
        "Preferred receptacle locations?",
        "Should any placeholder be deleted?",
    ]
    if space.type == "kitchen":
        questions.insert(1, "Which appliances are real versus placeholder?")
    elif space.type == "bathroom_laundry":
        questions.insert(1, "Washer/dryer, combo unit, or no laundry equipment?")
    elif space.type == "shop":
        questions.insert(1, "What tools, benches, or work areas need power?")
    elif space.type == "bedroom":
        questions.insert(1, "Any media, desk, or bedside outlet priorities?")
    elif space.type == "adu_living":
        questions.insert(1, "Any media, TV, or furniture-wall outlet priorities?")
    return questions


def write_review_worksheet(model: DesignModel, checks: dict[str, Any], path: pathlib.Path) -> None:
    zone_matches = zone_membership_map(model)
    space_devices = space_device_map(model, zone_matches)
    space_circuits = space_circuit_map(model, space_devices)
    equipment_placeholders = [device for device in model.devices if device.type == "equipment"]
    unresolved_device_loads = [device for device in equipment_placeholders if device.load_va is None and device.load_watts is None]
    unresolved_circuit_ids = [circuit.id for circuit in model.circuits if circuit_load_va(model, circuit)[0] is None]
    lines = [
        f"# {model.project.name} Electrical Review Worksheet",
        "",
        "Use this worksheet to record the first-pass electrical decisions zone by zone. This is a review aid, not a final design record.",
        "",
        "## Top Summary",
        "",
        f"- Total devices: {len(model.devices)}",
        f"- Total circuits: {len(model.circuits)}",
        f"- Total equipment placeholders: {len(equipment_placeholders)}",
        f"- Unresolved load count: {len(unresolved_device_loads) + len(unresolved_circuit_ids)} ({len(unresolved_device_loads)} equipment placeholders + {len(unresolved_circuit_ids)} circuits)",
        f"- Draft/TODO count: {draft_todo_zone_count(model)} zones with unresolved program text",
        "",
    ]

    for space in model.spaces:
        devices = [model.device_by_id[device_id] for device_id in space_devices.get(space.id, []) if device_id in model.device_by_id]
        circuits = [model.circuit_by_id[circuit_id] for circuit_id in space_circuits.get(space.id, []) if circuit_id in model.circuit_by_id]
        zone_program = extract_program_items(space)
        equipment = [device for device in devices if device.type == "equipment"]
        load_unknowns: list[str] = []
        for device in equipment:
            if device.load_va is None and device.load_watts is None:
                load_unknowns.append(f"- `{device.id}` `{device.label}` load unknown")
        for circuit in circuits:
            load_va, load_source = circuit_load_va(model, circuit)
            if load_va is None:
                load_unknowns.append(f"- `{circuit.id}` load unknown ({load_source})")

        lines.extend(
            [
                f"## {review_zone_title(space)}",
                "",
                f"- Current devices: {', '.join(f'`{device.id}`' for device in devices) or '`none`'}",
                f"- Current circuits serving this zone: {', '.join(f'`{circuit.id}`' for circuit in circuits) or '`none`'}",
                "- Draft program notes:",
            ]
        )
        if zone_program:
            for key in ("receptacles", "lighting", "switching", "equipment_loads", "todo"):
                if key in zone_program:
                    lines.append(f"  - {key}:")
                    for value in zone_program[key]:
                        lines.append(f"    - {value}")
            for key, values in zone_program.items():
                if key not in {"receptacles", "lighting", "switching", "equipment_loads", "todo"}:
                    lines.append(f"  - {key}:")
                    for value in values:
                        lines.append(f"    - {value}")
        else:
            lines.append("  - `none`")
        lines.append("- Known unknowns / TODOs:")
        if space.note:
            lines.append(f"  - Zone note: {normalize_report_text(space.note)}")
        todo_values = zone_program.get("todo", [])
        if todo_values:
            for value in todo_values:
                lines.append(f"  - {value}")
        else:
            lines.append("  - `none`")
        lines.append("- Equipment placeholders:")
        if equipment:
            for device in equipment:
                load_text = "unknown" if device.load_va is None and device.load_watts is None else "known"
                lines.append(f"  - `{device.id}` `{device.label}` ({device.type}); load {load_text}")
        else:
            lines.append("  - `none`")
        lines.append("- Load unknowns:")
        if load_unknowns:
            lines.extend([f"  {item}" for item in load_unknowns])
        else:
            lines.append("  - `none`")
        lines.append("- Questions for human review:")
        for question in zone_program_question_lines(space):
            lines.append(f"  - {question}")
        lines.append("- Suggested next data to provide (questions, not decisions):")
        suggested = zone_program_question_lines(space)
        for question in suggested[:3]:
            lines.append(f"  - {question}")
        lines.append("")

    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_panel_schedule(model: DesignModel, path: pathlib.Path) -> None:
    path.write_text("\n".join(panel_schedule_lines(model)) + "\n", encoding="utf-8")


def build(spec_path: pathlib.Path) -> list[pathlib.Path]:
    model = parse_design_spec(spec_path)
    checks = validate(model)

    report_path = OUT_DIR / "electrical_report.md"
    panel_schedule_path = OUT_DIR / "panel_schedule.md"
    worksheet_path = OUT_DIR / "electrical_review_worksheet.md"
    checks_path = OUT_DIR / "checks.json"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    output_paths: list[pathlib.Path] = []
    for sheet in model.sheets:
        if sheet.kind == "plan":
            dxf_path = sheet_output_path(sheet)
            render_dxf(model, sheet, dxf_path)
            output_paths.append(dxf_path)

    output_paths.extend([report_path, panel_schedule_path, worksheet_path, checks_path])
    write_report(model, checks, report_path, output_paths)
    write_panel_schedule(model, panel_schedule_path)
    write_review_worksheet(model, checks, worksheet_path)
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
