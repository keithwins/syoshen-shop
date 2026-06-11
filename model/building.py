"""
model/building.py — 33 Bryant Road as DATA, with methods that emit sheets.

This is the source of truth for geometry. Edit the numbers here (or the
dataclass defaults) and every sheet regenerates consistently. Sheet scripts
should NOT hand-place geometry; they should call methods on a Building.

All dimensions in INCHES. Origin (0,0) = outer lower-left corner of the
building; +X right (the 58' direction), +Y up (the 38' direction).

>>> SELF-CHECK <<<  Numbers marked [ASSUMED] are read off the orientation
PDF / Keith's description and need confirmation. Numbers marked [DWG] come
directly off the Simple City drawings. See CLAUDE.md for the open list.
"""
from __future__ import annotations
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from dataclasses import dataclass, field
from typing import List
import math
import dxfkit as K
import conventions as C

FT = 12.0  # inches per foot


@dataclass
class Building:
    # ---- envelope (outer face of concrete) ---------------------------- [DWG]
    width:  float = 58 * FT          # 696"  (X, the long walls = front/back)
    depth:  float = 38 * FT          # 456"  (Y, the short walls = sides)

    # ---- concrete wall thicknesses ------------------------------------ [DWG]
    t_front_back: float = 12.0       # 12" capped walls, front & back (top/bottom)
    t_sides:      float = 10.0       # 10" capped walls, left & right (step 14'->0')

    # ---- framed inner wall -------------------------------------------- [DWG]
    cellulose_gap: float = 3.5       # gap between concrete & framing (blown cellulose)
    stud:          float = 3.5       # 2x4 framed wall

    # ---- column grid (bay spacings along X, left->right) -------------- [DWG]
    # From A103 dimension string: 13'-6", 15'-8", 15'-4", 13'-6"  (sums to 58').
    bay_spacings_ft: List[float] = field(
        default_factory=lambda: [13.5, 15 + 8/12, 15 + 4/12, 13.5])
    lally_dia:   float = 4.0         # 4" lally column                     [DWG]
    footing:     float = 36.0        # 36"x36"x12" footing                 [DWG]
    grid_labels: List[str] = field(default_factory=lambda: ["1","2","3","4","5"])

    # ---- buttresses (carry the LVL line at each interior grid) -------- [DWG/ASSUMED]
    buttress_w:    float = 16.0      # [ASSUMED] width along wall
    buttress_proj: float = 8.0       # [ASSUMED] projection past inner face

    # ---- grade steps on the side walls, back(high)->front(low) -------- [DWG]
    # Side walls step 14'->11'->8'->4'->grade (feet above grade, top of wall).
    side_step_heights_ft: List[float] = field(
        default_factory=lambda: [14, 11, 8, 4, 0])

    # ---- openings on the front (low, y=0) wall ------------------------ [ASSUMED]
    drivethru_center_x: float = 41 * FT   # [ASSUMED] location of framed drive-thru
    drivethru_width:    float = 10 * FT   # [ASSUMED]
    door_center_x:      float = 34 * FT   # [ASSUMED] entry door
    door_width:         float = 3 * FT    # [ASSUMED]

    # ---- derived ------------------------------------------------------------
    @property
    def grid_x(self) -> List[float]:
        """Interior column-line X positions (cumulative bay spacings)."""
        xs, acc = [], 0.0
        for s in self.bay_spacings_ft[:-1]:
            acc += s * FT
            xs.append(acc)
        return xs                      # 3 interior columns

    @property
    def conc_inner(self):
        return (self.t_sides, self.t_front_back,
                self.width - self.t_sides, self.depth - self.t_front_back)

    @property
    def framed_inner(self):
        off = self.cellulose_gap + self.stud
        x0, y0, x1, y1 = self.conc_inner
        return (x0 + off, y0 + off, x1 - off, y1 - off)

    # =====================================================================
    #  PLAN  (sheet A101)
    # =====================================================================
    def draw_plan(self, msp):
        self._draw_concrete(msp)
        self._draw_framed_wall(msp)
        self._draw_buttresses(msp)
        self._draw_columns(msp)
        self._draw_openings(msp)
        self._draw_grid(msp)
        self._draw_dims(msp)
        self._draw_key_notes(msp)

    def _draw_concrete(self, msp):
        W, D, ts, tfb = self.width, self.depth, self.t_sides, self.t_front_back
        # outer + inner outline
        K.rect(msp, (0, 0), (W, D), "A-WALL-CONC")
        K.rect(msp, self.conc_inner[:2], self.conc_inner[2:], "A-WALL-CONC")
        # poche: four wall rectangles (robust, no islands)
        K.hatch_rect(msp, (0, 0),        (W, tfb),    "A-WALL-CONC")   # front/bottom
        K.hatch_rect(msp, (0, D - tfb),  (W, D),      "A-WALL-CONC")   # back/top
        K.hatch_rect(msp, (0, 0),        (ts, D),     "A-WALL-CONC")   # left
        K.hatch_rect(msp, (W - ts, 0),   (W, D),      "A-WALL-CONC")   # right

    def _draw_framed_wall(self, msp):
        x0, y0, x1, y1 = self.framed_inner            # room face
        K.rect(msp, (x0, y0), (x1, y1), "A-WALL")     # inner face of 2x4
        g = self.cellulose_gap                        # back-of-stud line
        bx0, by0 = self.conc_inner[0] + g, self.conc_inner[1] + g
        bx1, by1 = self.conc_inner[2] - g, self.conc_inner[3] - g
        K.rect(msp, (bx0, by0), (bx1, by1), "A-WALL")

    def _draw_buttresses(self, msp):
        w, p = self.buttress_w, self.buttress_proj
        _, y0i, _, y1i = self.conc_inner
        for x in self.grid_x:                          # front & back at each grid
            K.rect(msp, (x - w/2, self.t_front_back), (x + w/2, self.t_front_back + p), "A-FNDN")
            K.rect(msp, (x - w/2, y1i - p),           (x + w/2, y1i),                  "A-FNDN")

    def _draw_columns(self, msp):
        ycen = self.depth / 2
        f = self.footing
        for x in self.grid_x:
            K.rect(msp, (x - f/2, ycen - f/2), (x + f/2, ycen + f/2), "A-FNDN")  # footing
            K.circle(msp, (x, ycen), self.lally_dia / 2, "A-COLS")              # lally

    def _draw_openings(self, msp):
        # front (low) wall = y in [0, t_front_back]; mark drive-thru infill + door
        tfb = self.t_front_back
        cx, w = self.drivethru_center_x, self.drivethru_width
        K.rect(msp, (cx - w/2, 0), (cx + w/2, tfb), "A-OPNG")
        K.text(msp, "DRIVE-THRU OPENING (FRAMED/INSUL.)",
               (cx, tfb + 6), C.TEXT["note"], "A-ANNO-TEXT", align="BOTTOM_CENTER")
        # entry door + 90-degree swing
        dx, dw = self.door_center_x, self.door_width
        hinge = (dx - dw/2, tfb)
        K.line(msp, hinge, (dx - dw/2, tfb + dw), "A-DOOR")                # leaf
        K.arc(msp, hinge, dw, 0, 90, "A-DOOR")                            # swing

    def _draw_grid(self, msp):
        ext, r = 60.0, 18.0           # extension past building, bubble radius
        lines_x = [0] + self.grid_x + [self.width]
        for x, label in zip(lines_x, self.grid_labels):
            K.line(msp, (x, -ext), (x, self.depth + ext), "A-GRID")
            K.circle(msp, (x, self.depth + ext + r), r, "A-GRID")
            K.text(msp, label, (x, self.depth + ext + r), C.TEXT["note"],
                   "A-GRID", align="MIDDLE_CENTER")

    def _draw_dims(self, msp):
        K.linear_dim(msp, (0, 0), (self.width, 0), base=(0, -120))          # overall 58'
        K.linear_dim(msp, (0, 0), (0, self.depth), base=(-120, 0), angle=90)  # overall 38'

    def _draw_key_notes(self, msp):
        notes = [
            ((self.width/2, self.depth/2), '4" EPS UNDER 5" CONCRETE SLAB'),
            ((self.t_sides + 4, self.depth - self.t_front_back - 30),
             '2x4 FRAMED WALL + 3-1/2" CELLULOSE GAP'),
        ]
        for ins, s in notes:
            K.text(msp, s, ins, C.TEXT["note"], "A-ANNO-TEXT", align="MIDDLE_LEFT")

    # =====================================================================
    #  PROPOSED PLAN  (sheet A201) — schematic program layout
    # =====================================================================
    def draw_proposed_plan(self, msp):
        """A201: proposed 1st floor from 2026-06-10 ADU sketch.

        The rough sketch puts the ADU in the right/east 20' bay, separated from
        the larger maker space by a full-depth fire wall assembly. The current
        page orientation is: bottom=west, top=east, left=south, right=north.
        """
        sw = 3.5  # 2×4 stud wall thickness

        def wall_segment(p0, p1, layer="A-WALL"):
            """Draw a 2x4 wall as a 3.5-inch-thick band around a centerline."""
            x0, y0 = p0
            x1, y1 = p1
            dx, dy = x1 - x0, y1 - y0
            length = math.hypot(dx, dy)
            if length == 0:
                return
            ox = -dy / length * sw / 2
            oy = dx / length * sw / 2
            K.polyline(msp, [
                (x0 + ox, y0 + oy),
                (x1 + ox, y1 + oy),
                (x1 - ox, y1 - oy),
                (x0 - ox, y0 - oy),
            ], layer, close=True)

        # building shell
        self._draw_concrete(msp)
        self._draw_framed_wall(msp)

        # inner room envelope (framed wall inner faces)
        ix0, iy0 = 17.0, 19.0
        ix1, iy1 = self.width - 17.0, self.depth - 19.0   # 679", 437"

        # -- ADU / MAKER SPACE fire wall assembly -------------------------
        # Maker side TBD for 2-hour assembly; ADU side gets a 1" chase and
        # a separate 2x4 service wall for plumbing/electrical.
        adu_x0 = ix1 - 20 * FT
        fire_x0 = adu_x0 - sw
        chase = 1.0
        service_x0 = adu_x0 + chase
        service_x1 = service_x0 + sw
        K.rect(msp, (fire_x0, iy0), (adu_x0, iy1), "A-WALL-FIRE")
        K.rect(msp, (service_x0, iy0), (service_x1, iy1), "A-WALL")
        K.text(msp, "2x4 FIRE WALL",
               (fire_x0 - 6, (iy0 + iy1) / 2),
               C.TEXT["note"], "A-ANNO-TEXT", rotation=90, align="MIDDLE_CENTER")
        K.text(msp, "1\" CHASE + 2x4 SERVICE WALL",
               (service_x1 + 8, (iy0 + iy1) / 2),
               C.TEXT["note"], "A-ANNO-TEXT", rotation=90, align="MIDDLE_CENTER")

        # -- ADU internal walls -------------------------------------------
        bath_w = 8.25 * FT
        bath_d = 9 * FT
        bedroom_w = 12 * FT
        bedroom_d = 16 * FT
        bedroom_y0 = iy1 - bedroom_d
        bath_y1 = bedroom_y0
        bath_y0 = bath_y1 - bath_d
        bath_x0 = service_x1
        bath_x1 = bath_x0 + bath_w
        bedroom_x1 = service_x1 + bedroom_w

        # Bedroom is 16' in the 38' direction and about 12' wide; its cut
        # corner eases down to the 8'3" bathroom width from the sketch.
        cut_y1 = bedroom_y0 + 3 * FT
        wall_segment((service_x1, bedroom_y0), (bath_x1, bedroom_y0))
        wall_segment((bedroom_x1, cut_y1), (bedroom_x1, iy1))

        # Bathroom / laundry core abuts the bedroom wall; 9' includes shower.
        K.rect(msp, (bath_x1, bath_y0), (bath_x1 + sw, bath_y1), "A-WALL")
        K.rect(msp, (bath_x0, bath_y0), (bath_x1 + sw, bath_y0 + sw), "A-WALL")

        shower_d = 36.0
        K.rect(msp, (bath_x0, bath_y1 - shower_d), (bath_x1, bath_y1), "A-OPNG")
        K.text(msp, "SHOWER", ((bath_x0 + bath_x1) / 2, bath_y1 - shower_d / 2),
               C.TEXT["note"], "A-ANNO-TEXT", align="MIDDLE_CENTER")
        K.text(msp, "HP W/D", (bath_x1 - 24, bath_y0 + 66),
               C.TEXT["note"], "A-ANNO-TEXT", align="MIDDLE_CENTER")

        # Interior doors into the bedroom and bathroom.
        idw = 30.0
        bath_door_y = bath_y0 + 63.0
        K.rect(msp, (bath_x1, bath_door_y), (bath_x1 + sw, bath_door_y + idw), "A-OPNG")
        bath_hinge = (bath_x1 + sw, bath_door_y)
        K.line(msp, bath_hinge, (bath_x1 + sw + idw, bath_door_y), "A-DOOR")
        K.arc(msp, bath_hinge, idw, 0, 90, "A-DOOR")

        # Bedroom door on the angled wall: split the wall around the opening.
        angle_p0 = (bath_x1, bedroom_y0)
        angle_p1 = (bedroom_x1, cut_y1)
        ax, ay = angle_p0
        bx, by = angle_p1
        adx, ady = bx - ax, by - ay
        alen = math.hypot(adx, ady)
        ux, uy = adx / alen, ady / alen
        nx, ny = -uy, ux
        gap0 = 8.0
        gap1 = gap0 + idw
        bed_gap0 = (ax + ux * gap0, ay + uy * gap0)
        bed_gap1 = (ax + ux * gap1, ay + uy * gap1)
        wall_segment(angle_p0, bed_gap0)
        wall_segment(bed_gap1, angle_p1)
        wall_segment(bed_gap0, bed_gap1, layer="A-OPNG")
        bed_hinge = bed_gap1
        bed_leaf = (bed_hinge[0] - nx * idw, bed_hinge[1] - ny * idw)
        K.line(msp, bed_hinge, bed_leaf, "A-DOOR")
        K.arc(msp, bed_hinge, idw, 218, 308, "A-DOOR")

        # Kitchen/counter run along the right exterior wall.
        counter_x0 = ix1 - 25.0
        counter_y0 = iy0 + 4 * FT
        counter_y1 = bedroom_y0 - 12.0
        K.rect(msp, (counter_x0, counter_y0), (ix1, counter_y1), "A-WALL")
        for label, y in [
            ("REF", counter_y0 + 18),
            ("RANGE", counter_y0 + 78),
            ("SINK", counter_y0 + 150),
            ("COUNTER", counter_y0 + 230),
        ]:
            K.text(msp, label, ((counter_x0 + ix1) / 2, y),
                   C.TEXT["note"], "A-ANNO-TEXT", rotation=90, align="MIDDLE_CENTER")

        # -- Doors / windows ----------------------------------------------
        dw = 36.0   # 3'-0" doors
        tfb = self.t_front_back   # 12" concrete (east/west walls)

        def _door_bottom_wall(x0):
            K.rect(msp, (x0, 0), (x0 + dw, tfb), "A-OPNG")
            hinge = (x0, iy0)
            K.line(msp, hinge, (x0, iy0 + dw), "A-DOOR")
            K.arc(msp, hinge, dw, 0, 90, "A-DOOR")

        def _door_top_wall(x0):
            K.rect(msp, (x0, self.depth - tfb), (x0 + dw, self.depth), "A-OPNG")
            hinge = (x0 + dw, iy1)
            K.line(msp, hinge, (x0 + dw, iy1 - dw), "A-DOOR")
            K.arc(msp, hinge, dw, 180, 270, "A-DOOR")

        def _door_right_wall(y0):
            K.rect(msp, (self.width - self.t_sides, y0), (self.width, y0 + dw), "A-OPNG")
            hinge = (ix1, y0 + dw)
            K.line(msp, hinge, (ix1 - dw, y0 + dw), "A-DOOR")
            K.arc(msp, hinge, dw, 180, 270, "A-DOOR")

        def _window_top(x0, width=58.0):
            K.rect(msp, (x0, self.depth - tfb), (x0 + width, self.depth), "A-GLAZ")

        def _window_bottom(x0, width=48.0):
            K.rect(msp, (x0, 0), (x0 + width, tfb), "A-GLAZ")

        _door_bottom_wall(ix1 - 5 * FT)          # ADU west door
        _door_right_wall(iy1 - 5 * FT)           # ADU side door at east/kitchen end
        _door_bottom_wall(fire_x0 - 5 * FT)      # maker west door near fire wall
        _window_top(ix0 + 18 * FT)
        _window_top(adu_x0 + 4 * FT, 38.0)
        _window_bottom(ix0 + 3 * FT)
        _window_bottom(ix0 + 20 * FT)
        _window_bottom(adu_x0 + 5 * FT)

        # -- Room labels ---------------------------------------------------
        def lbl(s, x, y, style="room"):
            K.text(msp, s, (x, y), C.TEXT[style], "A-ANNO-TEXT", align="MIDDLE_CENTER")

        lbl("BEDROOM", (service_x1 + bedroom_x1) / 2, (bedroom_y0 + iy1) / 2)
        lbl("LIVING", (service_x1 + ix1) / 2, (iy0 + bath_y0) / 2)
        lbl("BATH / LAUNDRY", (adu_x0 + bath_x1) / 2, (bath_y0 + bath_y1) / 2)
        lbl("KITCHEN", ix1 - 42, (counter_y0 + counter_y1) / 2)
        lbl("MAKER SPACE / CERAMICS STUDIO",
            (ix0 + fire_x0) / 2,
            (iy0 + iy1) / 2)

        lbl("MAKER SPACE", (ix0 + fire_x0) / 2, iy0 - 48, style="title")
        lbl("ADU  (20' × 36')", (adu_x0 + ix1) / 2, iy0 - 48, style="title")

    # =====================================================================
    #  STUBS for future sheets — implement from the same data
    # =====================================================================
    def draw_framing(self, msp):
        """A102: 3x16 LVL on grid + 2x12 joists @12 o.c. TODO."""
        raise NotImplementedError("Framing sheet not built yet — see CLAUDE.md")

    def draw_electrical(self, msp):
        """A103: shop power (recept @42, puck grid, panel). TODO."""
        raise NotImplementedError("Electrical sheet not built yet — see CLAUDE.md")
