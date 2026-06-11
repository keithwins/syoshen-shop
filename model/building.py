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
        """A201: proposed 1st floor — ADU (south 20') + maker space (north ~38').

        Coordinate system (per CLAUDE.md):
          X = 58' run, left=south (X=0), right=north (X=696")
          Y = 38' run, bottom=east (Y=0), top=west (Y=456")

        ADU occupies the SOUTH side: X=0 to fire wall at X=257" (20' interior).
        Fire wall runs full depth Y=0→456" (east to west).

        ADU entrance:  west wall (Y=456, top of drawing), near south/left corner.
        Second door:   south wall (X=0, left of drawing), near east/bottom corner.
        Maker space:   west wall (Y=456, top), centered in north zone.

        Private zone (bedroom+bath) is at the EAST end (low Y, far from entrance).
        Common/kitchen/living is at the WEST end (high Y, near entrance).

          Y=0  east ──── bath (8'3"×9') ─── bedroom (12'×16') ────── east
                          |    storage   |                             |
          Y=211 (priv wall, 16' from east inner) ─────────────────────|
                                                                       |
          Y=437 west ──────── common / kitchen / living ──────── west
        """
        sw = 3.5  # 2×4 stud wall thickness

        # building shell
        self._draw_concrete(msp)
        self._draw_framed_wall(msp)
        self._draw_columns(msp)

        # inner room envelope (framed wall inner faces)
        ix0, iy0 = 17.0, 19.0
        ix1, iy1 = self.width - 17.0, self.depth - 19.0   # 679", 437"

        # ── ADU / MAKER SPACE fire wall ──────────────────────────────────
        # 20' clear interior from south framing inner face to fire wall
        adu_x = ix0 + 20 * 12   # 17 + 240 = 257"
        K.rect(msp, (adu_x, iy0), (adu_x + sw, iy1), "A-WALL-FIRE")
        K.text(msp, "2x4 FIRE WALL",
               (adu_x + sw + 6, (iy0 + iy1) / 2),
               C.TEXT["note"], "A-ANNO-TEXT", rotation=90, align="MIDDLE_CENTER")

        # ── ADU INTERNAL WALLS ───────────────────────────────────────────
        # Private zone: EAST end of ADU (low Y), 16' deep from east inner face.
        # Bedroom: L-shaped, takes most of private zone.
        # Bathroom: 8'3" wide × 9' deep, tucked against FIRE WALL (north) and
        #   PRIVATE/COMMON WALL (west) — shares those walls, needs only 2 new walls.
        bath_w = 99.0    # 8'3" clear X
        bath_d = 108.0   # 9'0" clear Y

        # private/common divider: horizontal wall 16' from east inner face
        priv_y = iy0 + 16 * 12         # 19 + 192 = 211"
        K.rect(msp, (ix0, priv_y), (adu_x, priv_y + sw), "A-WALL")

        # bathroom south wall (vertical): 8'3" clear from fire wall inner face (adu_x)
        bath_x = adu_x - bath_w - sw   # 257 - 99 - 3.5 = 154.5" — outer south face
        K.rect(msp, (bath_x, bath_east_y := priv_y - bath_d - sw),
               (bath_x + sw, priv_y), "A-WALL")

        # bathroom east wall (horizontal): 9' clear from private/common wall inner face
        # bath_east_y already computed above via walrus; outer face toward Y=0
        K.rect(msp, (bath_x, bath_east_y), (adu_x, bath_east_y + sw), "A-WALL")

        # ── DOORS ────────────────────────────────────────────────────────
        dw = 36.0   # 3'-0" doors
        ts  = self.t_sides        # 10" concrete (south wall)
        tfb = self.t_front_back   # 12" concrete (east/west walls)

        def _door_west_wall(x0):
            """Opening in west (top, Y=depth) wall; hinge at left (low-X) corner."""
            K.rect(msp, (x0, self.depth - tfb), (x0 + dw, self.depth), "A-OPNG")
            hinge = (x0, iy1)
            K.line(msp, hinge, (x0, iy1 - dw), "A-DOOR")   # leaf, open into room
            K.arc(msp, hinge, dw, 270, 360, "A-DOOR")       # swing CCW: down→right

        def _door_south_wall(y0):
            """Opening in south (left, X=0) wall; hinge at bottom (low-Y) corner."""
            K.rect(msp, (0, y0), (ts, y0 + dw), "A-OPNG")
            hinge = (ix0, y0)
            K.line(msp, hinge, (ix0 + dw, y0), "A-DOOR")   # leaf, open into room
            K.arc(msp, hinge, dw, 0, 90, "A-DOOR")          # swing CCW: right→up

        # ADU private entrance: west wall near south (left) corner
        _door_west_wall(ix0 + 12.0)

        # ADU secondary door: south wall near east (bottom) corner
        _door_south_wall(iy0 + 12.0)

        # Maker space entrance: west wall, centered in north zone
        ms_cx = (adu_x + sw + ix1) / 2
        _door_west_wall(ms_cx - dw / 2)

        # Interior door from common into private zone, near south side
        int_x = ix0 + 12.0
        K.rect(msp, (int_x, priv_y), (int_x + dw, priv_y + sw), "A-OPNG")
        int_hinge = (int_x, priv_y)
        K.line(msp, int_hinge, (int_x, priv_y - dw), "A-DOOR")
        K.arc(msp, int_hinge, dw, 270, 360, "A-DOOR")   # swings east into private zone

        # ── ROOM LABELS ──────────────────────────────────────────────────
        def lbl(s, x, y, style="room"):
            K.text(msp, s, (x, y), C.TEXT[style], "A-ANNO-TEXT", align="MIDDLE_CENTER")

        # Common / kitchen / living (west zone, near entrance)
        lbl("COMMON / KITCHEN / LIVING",
            (ix0 + adu_x) / 2,
            (priv_y + sw + iy1) / 2)

        # Bedroom: L-shaped; label in the main south portion
        lbl("BEDROOM",
            (ix0 + bath_x) / 2,
            (iy0 + priv_y) / 2)

        # Bathroom: NW corner of private zone, against fire wall + private/common wall
        lbl("BATH / LAUNDRY / MECH",
            (bath_x + sw + adu_x) / 2,
            (bath_east_y + sw + priv_y) / 2)

        # Maker space
        lbl("MAKER SPACE / CERAMICS STUDIO",
            (adu_x + sw + ix1) / 2,
            (iy0 + iy1) / 2)

        # Zone headers outside east wall (bottom of drawing)
        lbl("ADU  (20' × 36')",
            (ix0 + adu_x) / 2, iy0 - 48, style="title")
        lbl("MAKER SPACE",
            (adu_x + sw + ix1) / 2, iy0 - 48, style="title")

    # =====================================================================
    #  STUBS for future sheets — implement from the same data
    # =====================================================================
    def draw_framing(self, msp):
        """A102: 3x16 LVL on grid + 2x12 joists @12 o.c. TODO."""
        raise NotImplementedError("Framing sheet not built yet — see CLAUDE.md")

    def draw_electrical(self, msp):
        """A103: shop power (recept @42, puck grid, panel). TODO."""
        raise NotImplementedError("Electrical sheet not built yet — see CLAUDE.md")
