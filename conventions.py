"""
conventions.py — single source of truth for drawing standards.

Everything that defines "how a sheet should look" lives here so that every
script and every Claude Code session produces consistent output. Change a
convention in one place; regenerate everything.

Coordinate system: origin (0,0) at the OUTER LOWER-LEFT corner of the
building. X increases to the right, Y increases up. Units are INCHES.
"""

# ---- File format ------------------------------------------------------------
DXF_VERSION = "R2013"      # ASCII DXF, agreed standard for the QCAD <-> Claude loop
INSUNITS = 1               # 1 = inches (DXF header $INSUNITS)

# ---- Plotting / text sizing -------------------------------------------------
# Text is stored in MODEL space at real-world size. To read correctly when
# plotted, model text height = plotted height * plot scale factor.
# Plot scale factor = (12 / plotted_feet_per_inch). 1/4"=1'-0" -> 48.
PLOT_SCALE = 48            # 1/4" = 1'-0"  (change to 64 for 3/16", 96 for 1/8")

def model_height(plotted_inches: float, plot_scale: float = PLOT_SCALE) -> float:
    """Convert a desired PLOTTED text height (inches on paper) to model inches."""
    return plotted_inches * plot_scale

# Common plotted heights -> model heights (at PLOT_SCALE)
TEXT = {
    "note":  model_height(3/32),   # 4.5"  general notes
    "room":  model_height(1/8),    # 6.0"  room names
    "title": model_height(3/16),   # 9.0"  sheet/major titles
    "dim":   model_height(3/32),   # 4.5"  dimension text
}

# ---- Layers -----------------------------------------------------------------
# name: (aci_color, linetype, description)
# ACI: 1 red 2 yellow 3 green 4 cyan 5 blue 6 magenta 7 white/black 8 dark-gray 30 orange
LAYERS = {
    "A-WALL-CONC": (8,  "CONTINUOUS", "Concrete walls / foundation (poche)"),
    "A-WALL":      (7,  "CONTINUOUS", "Framed (2x4) walls"),
    "A-WALL-FIRE": (1,  "CONTINUOUS", "2x4 fire-rated wall assembly"),
    "A-COLS":      (1,  "CONTINUOUS", "Lally columns"),
    "A-FNDN":      (30, "CONTINUOUS", "Footings & poured buttresses"),
    "A-OPNG":      (4,  "CONTINUOUS", "Wall openings / infill"),
    "A-DOOR":      (3,  "CONTINUOUS", "Doors & swings"),
    "A-GLAZ":      (4,  "CONTINUOUS", "Windows (future)"),
    "A-GRID":      (5,  "CENTER",     "Column grid"),
    "A-ANNO-TEXT": (2,  "CONTINUOUS", "Notes & labels"),
    "A-ANNO-DIMS": (6,  "CONTINUOUS", "Dimensions"),
    "A-ANNO-NOTE": (2,  "CONTINUOUS", "Leaders"),
    "S-BEAM":      (1,  "CONTINUOUS", "Framing: LVL / beams (future sheets)"),
    "S-JOIST":     (8,  "CONTINUOUS", "Framing: joists (future sheets)"),
    "REF-UNDERLAY":(8,  "CONTINUOUS", "Imported PDF reference geometry"),
    "REF-TEXT":    (8,  "CONTINUOUS", "Imported PDF reference text"),
    "SHEET":       (8,  "CONTINUOUS", "Border / title block (imported)"),
}
