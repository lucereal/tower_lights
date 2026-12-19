"""Tower lights control enclosure: rounded two-piece retro console + slide-in bottom plate.

    .venv/Scripts/python.exe parts/enclosure.py

Trapezoidal console with a vertical front skirt, sloped front face, gentle tapered back,
large soft radii on every ridge, bend and corner. A separate flat recessed faceplate
(`enclosure_faceplate`, intended for matte charcoal finish matching the floating base and
knobs) drops into the front opening and screws into a reinforced inner flange from behind.
Boards slide into 3-wall cradles on the bottom plate above a recessed steel ballast pocket
and dual bottom intake vents; the plate screws up into four corner bosses hidden under the
rubber feet. Print the shell upside down (top on the bed) and the faceplate flat outside-down.
"""
from math import radians, sin, cos, tan
from pathlib import Path
from build123d import *

OUT = Path(__file__).resolve().parent.parent / "out"

# ── Parameters (mm) ────────────────────────────────────────────────────────
W, D, H      = 156, 110, 74     # outer: width (X), floor depth (Y), shell height
FRONT_SKIRT  = 11               # vertical front base skirt height
FRONT_LEAN   = 36               # front face lean from vertical, deg
BACK_LEAN    = 8                # back face taper from vertical, deg
WALL         = 3                # wall thickness, measured normal to the face
TOP_T        = 3
PLATE_T      = 3                # bottom plate upper registration floor
CLEAR        = 0.4              # fit clearance around boards
KNUCKLE_R                = 28.0      # front bend between skirt and slope (max ~30 before it reaches the faceplate pocket)
RIDGE_R                  = 16.0      # front and back top ridges
OUTER_SIDE_R             = 14.5      # side corners, all the way round; needs W/2 - R >= faceplate pocket half width (63)
CROWN_CUT                = 1.8       # rounds are cut off this far below their crest, so the roof-down print
                                     # starts ~27 deg off the bed instead of tangent to it
BOTTOM_FILLET            = 3.0       # rolled underside rim fillet on shell bottom
INNER_SIDE_R             = OUTER_SIDE_R - WALL  # inner cavity rounds are concentric with the outer ones
VENT_COUNT, VENT_PITCH   = 16, 6.2   # Braun-style pill vent slots on top roof
VENT_W, VENT_L, VENT_Y   = 2.2, 16.0, 18.5
VENT_LEDGE_DROP          = 2.0       # air plenum beneath vent slots to mesh/louver shelf
VENT_LEDGE_SEAT          = 1.5       # retaining wall height below mesh/louver shelf
PLINTH_SHOW, PLINTH_CLEAR = 5.0, 0.3 # inset floating base exposed height + slip clearance
PLINTH_DRAFT             = 8.0       # inward taper (deg) on exposed plinth skirt
PLINTH_NECK_H            = 1.0       # shadow-reveal neck height at Z = 0 seam
PLINTH_NECK_INSET        = 1.0       # shadow-reveal neck inward step
FOOT_D, FOOT_DEPTH       = 10.0, 1.5 # corner rubber feet hiding M3 screws

BOSS_H, BOSS_PILOT_D, PLATE_SCREW_D = 12, 2.5, 3.4   # M3 self-tap into bosses
BOSS_XY = (65.0, 43.5)                                # shifted inward so feet stay inside plinth walls

# Bottom convection intake vents (under perfboard & MOSFETs, aligned with top exhaust)
INTAKE_W, INTAKE_L, INTAKE_Y = 2.4, 20.0, 14.0
INTAKE_XS = (-50.0, -42.0, -34.0, -26.0, 34.0, 42.0, 50.0, 58.0)

# Hidden laser-cut mild steel ballast plate in base tray floor
BALLAST_T, BALLAST_RECESS = 4.5, 2.0  # sits Z = 1..5.5 (2.5 mm below PCBs, 6 mm floor below)

STANDOFF_D, STANDOFF_PILOT_D = 6, 1.9                 # M2 self-tap

# Floor parts: (name, size X, size Y, tallest incl. board, center X, center Y,
#               rail_len, back_w, lift, slide axis)
FLOOR = [
    ("perfboard", 89,   52,   21.6, -21.5,  14.0, 30.0, 16.0,  5, "y"),  # back-left, slides in from -Y
    ("mosfet_1",  38,   51,   10.0,  46.5,  14.5, 36.0, 10.0,  5, "y"),  # back-right, bottom deck (rotated)
    ("mosfet_2",  38,   51,   15.0,  46.5,  14.5, 36.0, 10.0, 17, "y"),  # back-right, upper deck (stacked)
    ("buck",      18,   12.4,  5.0, -10.0, -32.0, 10.0,  4.0,  5, "x"),  # front, low under sloped face
]
PCB_T        = 1.6
SLIDE_GAP    = 0.25                # clearance per side in Y (0.5 mm total)
SLIDE_SLOT_H = 2.0                 # vertical slot height for 1.6 mm PCB
SLIDE_LIP    = 1.2                 # inward top retaining lip
SLIDE_WALL   = 2.0                 # side rail wall thickness

# USB-C panel socket on the (vertical) left wall: rear-mounted from inside so the outer cheek
# shows only a snug pill/stadium overmold recess stepping down to the connector nose.
USB_PLATE        = (20.0, 7.0, 1.5)   # fixing plate w (Y) x h (Z) x thick (mounts from inside)
USB_SCREW_C      = 15.0               # screw hole spacing, center to center
USB_PILOT_D      = 1.8                # M2 self-tap (blind from inside)
USB_OUTER_PILL   = (12.6, 6.5)        # outer pill/stadium cable overmold recess (Y x Z)
USB_OUTER_DEPTH  = 1.4                # depth of outer overmold pill recess
USB_OUTER_CHAMF  = 0.4                # crisp 45 deg rim chamfer on outer pill
USB_INNER_PILL   = (9.5, 4.2)         # inner pill/stadium connector nose opening (Y x Z)
USB_FRONT_WALL   = 2.8                # outer wall left in front of fixing plate (1.4 recess + 1.4 bezel)
USB_BEHIND       = (12.0, 7.0, 14.5)  # keep-out behind the plate: w x h x depth (16 total - 1.5 plate)
USB_YZ           = (-26.0, 14.0)      # socket center: low on front-left wall, clear of LCD & boss
USB_PAD          = (26.0, 12.0, 4.0)  # inside alignment frame/pad w x h x thick

# Separate recessed front faceplate (drops into shell opening, screws from behind into 4 M2 pilots)
FP_W, FP_H     = 124.0, 56.0
FP_R, FP_T     = 9.0, 3.0
FP_RECESS      = 1.0               # recess depth below shell outer front face
FP_CLEAR       = 0.25              # drop-in clearance per side
FP_FLANGE      = 4.0               # inner mounting flange width inside shell
FP_FLANGE_BACK = 4.5               # flange thickness behind faceplate (2.3 mm solid behind counterbore)
FP_SCREWS      = (114.0, 44.0)     # 4 corner M2 screw spacing on flange
FP_CHAMFER     = 0.8               # 45 deg chamfer on shell's outer faceplate pocket rim

# Front face, (u, v): u = X across the face, v = distance up the slant from the skirt top.
# Waveshare 2" module, see component_reference/waveshare_lcd_2inch.png. Pins at the left, seen from the front.
LCD_BOARD      = (58.5, 35.5)      # as measured (drawing says 58 x 35)
LCD_HOLES      = (53, 30)          # mounting hole spacing: 2.5 in from each edge
LCD_GLASS      = (48.3, 35)        # metal screen frame, scaled off the drawing
LCD_GLASS_H    = 2.0               # screen front above the board front
LCD_WINDOW     = (43, 32.5)        # lit area is about 41 x 31.5; the glass rests on the lip
LCD_WIN_DU     = 2.1               # lit area is off-center, away from the pins
LCD_UV         = (-24.0, 39.0)     # board center on sloped front
LCD_DEPTH      = 12                # board + header pins
LCD_BOSS       = (6.5, 6.5)        # outward-shifted rectangular bosses; clears metal screen frame
LCD_PILOT_D    = 1.9               # M2 self-tap
LCD_SKIN       = 1.2               # wall left in front of the screw pilots
LCD_WIN_R      = 2.0               # viewing window corner radius
LCD_LENS_DEPTH = 1.0               # flush cover-lens rabbet depth (for 1 mm matte smoked acrylic/glass)
LCD_LENS_LIP   = 1.5               # rabbet support lip width around viewing window
LCD_LENS_R     = 3.5               # outer cover-lens rabbet corner radius
HOLE_CHAMFER   = 0.5               # 45 deg outer rim chamfer on circular holes
# Tactile switch + cap (from fannn): 12x12x7.3 switch on 30x18 protoboard, 11.5 cap / 12.9 skirt
BTN_HOLE_D         = 12.2          # 0.35 mm/side around 11.5 mm cap; smaller than 12.9 mm skirt
BTN_STANDOFF       = 6.5           # faceplate back to protoboard front
BTN_SKIRT_POCKET_D = 13.8          # inside counterbore for 12.9 mm button flange/skirt
BTN_SKIRT_POCKET_H = 1.4           # pocket depth into back of 3 mm faceplate
BTN_POST_SPAN      = 10 * 2.54     # 25.40 mm on 0.1" protoboard grid (fits 30.5 mm board)
BTN_POST_D         = 6.5           # M2 self-tap post (2.30 mm wall around 1.9 mm pilot)
BTN_BOARD          = (30.5, 18.0, 4.0)  # protoboard + solder pins behind posts
ENC_U, POT_U, BTN_U = 22.0, 49.0, 35.5  # 27 mm knob pitch, button dead-centered between knobs
# (name, hole d, body radius, body depth behind faceplate/wall, u, v)
FRONT_HOLES = [
    ("encoder", 8,          8,        22,           ENC_U, 50.0),
    ("pot",     8,          8.5,      18,           POT_U, 50.0),
    ("button",  BTN_HOLE_D, 12.9 / 2, BTN_STANDOFF, BTN_U, 27.0),
]

# Recessed dead-horizontal rear port bay ("cable garage"): connectors exit horizontally (+Y)
REAR_BAY_W, REAR_BAY_H = 104.0, 18.0  # flat vertical bay opening width x height
REAR_BAY_Y, REAR_BAY_Z = 41.0, 52.0   # recessed backplate outer Y, port center Z
REAR_BAY_R             = 6.0          # rounded bay corner radius
# Back bay: (name, hole d, body radius, body depth, x, z)
BACK_HOLES = [
    ("power",   12, 7, 20, -40, REAR_BAY_Z),   # 12 V in, 5.5x2.1 panel jack, 11.5 thread + clearance
    ("tower_1", 12, 8, 22,   0, REAR_BAY_Z),   # GX12 aviation connector
    ("tower_2", 12, 8, 22,  40, REAR_BAY_Z),
]

# ── Geometry ───────────────────────────────────────────────────────────────
a = radians(FRONT_LEAN)
b = radians(BACK_LEAN)
FRONT_H = (H - FRONT_SKIRT) / cos(a)


def face_loc(face, u, v):
    """Location on a sloped face's outer surface, local +Z pointing outward."""
    if face == "front":
        origin, normal = (u, -D / 2 + v * sin(a), PLATE_T + FRONT_SKIRT + v * cos(a)), (0, -cos(a), sin(a))
    else:
        origin, normal = (u, D / 2 - v * sin(b), PLATE_T + v * cos(b)), (0, cos(b), sin(b))
    return Location(Plane(origin=origin, x_dir=(1, 0, 0) if face == "front" else (-1, 0, 0), z_dir=normal))


def behind(loc, part_at_origin_top, thickness=WALL):
    """Place a part so its top sits on the wall's inner surface."""
    return loc * Pos(0, 0, -thickness) * part_at_origin_top


def side_wedge(sx, reach, z, y0, y1):
    """45 deg slope above a block on a side wall (sx = -1 left, 1 right), so it prints roof-down unsupported."""
    xw = sx * (W / 2 - WALL)
    tri = Polygon((xw, z), (xw - sx * reach, z), (xw, z + reach), align=None)
    return Pos(0, (y0 + y1) / 2, 0) * extrude(Plane.XZ * tri, amount=abs(y1 - y0) / 2, both=True)


# Outer & inner rounded trapezoidal console (skirt extends down to z=0 around the inset plinth)
z_top = PLATE_T + H
z_crest = z_top + CROWN_CUT      # virtual roof the ridge rounds are tangent to; trimmed flat at z_top below
outer_yz = Polygon(
    (-D / 2, 0),
    (-D / 2, PLATE_T + FRONT_SKIRT),
    (-D / 2 + (z_crest - PLATE_T - FRONT_SKIRT) * tan(a), z_crest),
    (D / 2 - z_crest * tan(b), z_crest),
    (D / 2, 0),
    align=None,
)
outer_face = make_face(Plane.YZ * outer_yz)
outer_face = fillet([v for v in outer_face.vertices() if v.Z > z_crest - 0.1], radius=RIDGE_R)
outer_face = fillet([v for v in outer_face.vertices() if abs(v.Z - PLATE_T - FRONT_SKIRT) < 0.1], radius=KNUCKLE_R)
outer = extrude(outer_face, amount=W / 2, both=True)
outer_side = [e for e in outer.edges() if abs(abs(e.center().X) - W / 2) < 0.1 and e.bounding_box().max.Z > 0.5]
outer = fillet(outer_side, radius=OUTER_SIDE_R)
outer -= Pos(0, 0, z_top) * Box(2 * W, 2 * D, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))
outer = fillet([e for e in outer.edges() if e.bounding_box().max.Z < 0.1], radius=BOTTOM_FILLET)

z_itop = PLATE_T + H - TOP_T
y_itf = -D / 2 + (H - TOP_T - FRONT_SKIRT) * tan(a) + WALL / cos(a)
y_itb = D / 2 - (z_top - TOP_T) * tan(b) - WALL / cos(b)
z_iknuckle = PLATE_T + FRONT_SKIRT - WALL * tan(a / 2)
# Taper bottom 0.8 mm of inner cavity inward by 0.6 mm so the R3.0 outer bottom rim fillet
# keeps a sturdy 0.6 mm flat land at Z=0 instead of a zero-thickness knife edge.
INNER_LIP_Z, INNER_LIP_IN = 0.8, 0.6
inner_yz = Polygon(
    (-D / 2 + WALL, INNER_LIP_Z),
    (-D / 2 + WALL, z_iknuckle),
    (y_itf, z_itop),
    (y_itb, z_itop),
    (D / 2 - WALL, PLATE_T),
    (D / 2 - WALL, INNER_LIP_Z),
    align=None,
)
inner_face = make_face(Plane.YZ * inner_yz)
inner_face = fillet([v for v in inner_face.vertices() if v.Z > z_itop - 0.1], radius=RIDGE_R - WALL)
inner_face = fillet([v for v in inner_face.vertices() if abs(v.Z - z_iknuckle) < 0.1], radius=KNUCKLE_R - WALL)
inner = extrude(inner_face, amount=W / 2 - WALL, both=True)
inner_side = [e for e in inner.edges() if abs(abs(e.center().X) - (W / 2 - WALL)) < 0.1 and e.bounding_box().max.Z > INNER_LIP_Z + 0.2]
inner = fillet(inner_side, radius=INNER_SIDE_R)
inner_w, inner_d = W - 2 * WALL, D - 2 * WALL
inner_lip_cut = loft([
    Plane.XY.offset(-1.0) * RectangleRounded(inner_w - 2 * INNER_LIP_IN, inner_d - 2 * INNER_LIP_IN, INNER_SIDE_R - INNER_LIP_IN),
    Plane.XY.offset(0.0) * RectangleRounded(inner_w - 2 * INNER_LIP_IN, inner_d - 2 * INNER_LIP_IN, INNER_SIDE_R - INNER_LIP_IN),
    Plane.XY.offset(INNER_LIP_Z) * RectangleRounded(inner_w, inner_d, INNER_SIDE_R),
])
shell = outer - inner - inner_lip_cut

# Braun-style pill vent slots on the flat top roof + internal black mesh/louver ledge 2 mm beneath
vent_span_x = (VENT_COUNT - 1) * VENT_PITCH + VENT_W
ledge_z_bot = z_itop - VENT_LEDGE_DROP - VENT_LEDGE_SEAT
ledge_z_seat = z_itop - VENT_LEDGE_DROP
shell += Pos(0, VENT_Y, ledge_z_bot) * extrude(
    RectangleRounded(vent_span_x + 8.4, VENT_L + 8.4, 3.0),
    VENT_LEDGE_DROP + VENT_LEDGE_SEAT + 0.5,
)
shell -= Pos(0, VENT_Y, ledge_z_bot - 0.5) * extrude(
    RectangleRounded(vent_span_x + 0.8, VENT_L + 0.8, 1.5),
    VENT_LEDGE_DROP + VENT_LEDGE_SEAT + 1.0,
)
shell -= Pos(0, VENT_Y, ledge_z_bot - 0.5) * extrude(
    RectangleRounded(vent_span_x + 4.4, VENT_L + 4.4, 2.0),
    VENT_LEDGE_SEAT + 0.5,
)
for i in range(VENT_COUNT):
    vx = (i - (VENT_COUNT - 1) / 2) * VENT_PITCH
    v_loc = Pos(vx, VENT_Y, z_top)
    shell -= v_loc * extrude(Plane.XY.offset(-TOP_T - 2) * RectangleRounded(VENT_W, VENT_L, VENT_W / 2 - 0.01), TOP_T + 4)
    shell -= v_loc * loft([
        Plane.XY.offset(-0.3) * RectangleRounded(VENT_W, VENT_L, VENT_W / 2 - 0.01),
        Plane.XY.offset(0.3) * RectangleRounded(VENT_W + 1.2, VENT_L + 1.2, VENT_W / 2 + 0.59),
    ])

# Corner bosses: shifted inward to BOSS_XY so corner foot pockets stay well inside plinth walls.
boss_holes = []
bx_in, by_in = BOSS_XY[0] - 3.0, BOSS_XY[1] - 3.0
for sx in (-1, 1):
    for sy in (-1, 1):
        x_far = sx * (W / 2 + 5)
        y_far = sy * (D / 2 + 20)
        x_in_b = sx * bx_in
        y_in_b = sy * by_in
        blk = Pos((x_in_b + x_far) / 2, (y_in_b + y_far) / 2, PLATE_T + BOSS_H / 2) * Box(
            abs(x_far - x_in_b), abs(y_far - y_in_b), BOSS_H
        )
        shell += blk & outer
        shell += side_wedge(sx, W / 2 - WALL - bx_in, PLATE_T + BOSS_H, y_in_b, y_far) & outer
        boss_holes.append((sx * BOSS_XY[0], sy * BOSS_XY[1]))
for x, y in boss_holes:
    shell -= Pos(x, y, PLATE_T) * Cylinder(BOSS_PILOT_D / 2, 2 * (BOSS_H - 2), align=(Align.CENTER,) * 3)
    shell -= Pos(x, y, PLATE_T - 0.1) * Cone(
        BOSS_PILOT_D / 2 + 0.6, BOSS_PILOT_D / 2, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )

# Two-piece recessed front faceplate + shell opening & reinforced inner mounting flange
# Loft the upper (+v) outer edge of the flange outward so it prints upside-down at <= 45 deg.
fp_loc = face_loc("front", 0, FRONT_H / 2) * Pos(0, 0, -FP_RECESS)
flange_w = FP_W + 2 * FP_FLANGE
flange_h = FP_H + 2 * FP_FLANGE
flange_top_ext = 3.5
flange = fp_loc * loft([
    Plane.XY.offset(-FP_T - FP_FLANGE_BACK) * RectangleRounded(flange_w, flange_h, FP_R + 2),
    Plane.XY.offset(FP_RECESS - 0.5) * Pos(0, flange_top_ext / 2) * RectangleRounded(
        flange_w, flange_h + flange_top_ext, FP_R + 2
    ),
])
shell += flange & outer
shell -= fp_loc * extrude(
    Plane.XY.offset(-FP_T) * RectangleRounded(FP_W + 2 * FP_CLEAR, FP_H + 2 * FP_CLEAR, FP_R),
    FP_T + FP_RECESS + 2.0,
)
shell -= fp_loc * loft([
    Plane.XY.offset(FP_RECESS - FP_CHAMFER) * RectangleRounded(FP_W + 2 * FP_CLEAR, FP_H + 2 * FP_CLEAR, FP_R),
    Plane.XY.offset(FP_RECESS + 0.5) * RectangleRounded(
        FP_W + 2 * FP_CLEAR + 2 * (FP_CHAMFER + 0.5),
        FP_H + 2 * FP_CLEAR + 2 * (FP_CHAMFER + 0.5),
        FP_R + FP_CHAMFER + 0.5,
    ),
])
shell -= fp_loc * extrude(
    Plane.XY.offset(-FP_T - FP_FLANGE_BACK - 2.0) * RectangleRounded(
        FP_W - 2 * FP_FLANGE, FP_H - 2 * FP_FLANGE, max(FP_R - 2, 1.5)
    ),
    FP_FLANGE_BACK + 2.0 + FP_T,
)
# Add 4 circular corner mounting ears so each M2 counterbore & through-hole is 100% enclosed 360 deg
# with 2.3 mm of solid backing plastic behind the faceplate boss.
for sx in (-1, 1):
    for sy in (-1, 1):
        ear = fp_loc * Pos(sx * FP_SCREWS[0] / 2, sy * FP_SCREWS[1] / 2, -FP_T) * Cylinder(
            4.6, FP_FLANGE_BACK, align=(Align.CENTER, Align.CENTER, Align.MAX)
        )
        shell += ear & outer
        shell -= fp_loc * Pos(sx * FP_SCREWS[0] / 2, sy * FP_SCREWS[1] / 2, -FP_T - FP_FLANGE_BACK - 1.0) * Cylinder(
            2.4 / 2, FP_FLANGE_BACK + 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        shell -= fp_loc * Pos(sx * FP_SCREWS[0] / 2, sy * FP_SCREWS[1] / 2, -FP_T) * Cylinder(
            6.5 / 2, 2.2, align=(Align.CENTER, Align.CENTER, Align.MAX)
        )

# Build the drop-in faceplate in local coords (front at z=0, back at z=-FP_T)
TOP = (Align.CENTER, Align.CENTER, Align.MAX)
fp_local = extrude(Plane.XY.offset(-FP_T) * RectangleRounded(FP_W, FP_H, FP_R), FP_T)
lcd_local_loc = Pos(LCD_UV[0], LCD_UV[1] - FRONT_H / 2, 0)
for ix in (-1, 1):
    for iy in (-1, 1):
        at = Pos(ix * LCD_HOLES[0] / 2, iy * LCD_HOLES[1] / 2)
        boss_u = ix * (LCD_GLASS[0] / 2 + 0.15 + LCD_BOSS[0] / 2)
        boss_v = iy * LCD_HOLES[1] / 2
        fp_local += lcd_local_loc * Pos(boss_u, boss_v, -FP_T) * Box(LCD_BOSS[0], LCD_BOSS[1], LCD_GLASS_H, align=TOP)
        fp_local -= lcd_local_loc * at * Pos(0, 0, -LCD_SKIN) * Cylinder(LCD_PILOT_D / 2, FP_T + LCD_GLASS_H, align=TOP)
        fp_local -= lcd_local_loc * at * Pos(0, 0, -FP_T - LCD_GLASS_H - 0.1) * Cone(
            LCD_PILOT_D / 2 + 0.6, LCD_PILOT_D / 2, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
win_loc = lcd_local_loc * Pos(LCD_WIN_DU, 0)
# Flush cover-lens rabbet (1.0 mm deep for matte smoked acrylic/glass lens) + viewing aperture
fp_local -= win_loc * extrude(Plane.XY.offset(-2 * FP_T) * RectangleRounded(*LCD_WINDOW, LCD_WIN_R), 4 * FP_T)
fp_local -= win_loc * extrude(
    Plane.XY.offset(-LCD_LENS_DEPTH) * RectangleRounded(
        LCD_WINDOW[0] + 2 * LCD_LENS_LIP, LCD_WINDOW[1] + 2 * LCD_LENS_LIP, LCD_LENS_R
    ),
    LCD_LENS_DEPTH + 1.0,
)
# Tiny inner back chamfer on viewing window to prevent oblique vignetting
fp_local -= win_loc * loft([
    Plane.XY.offset(-FP_T + 0.3) * RectangleRounded(LCD_WINDOW[0], LCD_WINDOW[1], LCD_WIN_R),
    Plane.XY.offset(-FP_T - 0.3) * RectangleRounded(LCD_WINDOW[0] + 1.2, LCD_WINDOW[1] + 1.2, LCD_WIN_R + 0.6),
])

keepouts = {
    "lcd_glass": fp_loc * lcd_local_loc * Pos(0, 0, -FP_T) * Box(*LCD_GLASS, LCD_GLASS_H, align=TOP),
    "lcd_board": fp_loc * lcd_local_loc * Pos(0, 0, -FP_T - LCD_GLASS_H) * Box(*LCD_BOARD, LCD_DEPTH, align=TOP),
}
for name, d, r, depth, u, v in FRONT_HOLES:
    loc = Pos(u, v - FRONT_H / 2, 0)
    fp_local -= loc * Cylinder(d / 2, 4 * FP_T)
    fp_local -= loc * Pos(0, 0, -HOLE_CHAMFER) * Cone(
        d / 2, d / 2 + HOLE_CHAMFER + 0.5, HOLE_CHAMFER + 0.5,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    keepouts[name] = fp_loc * loc * Pos(0, 0, -FP_T) * Cylinder(r, depth, align=TOP)

btn_loc = Pos(BTN_U, 27.0 - FRONT_H / 2, 0)
fp_local -= btn_loc * Pos(0, 0, -FP_T) * Cylinder(
    BTN_SKIRT_POCKET_D / 2, BTN_SKIRT_POCKET_H, align=(Align.CENTER, Align.CENTER, Align.MIN)
)
for ix in (-1, 1):
    p = btn_loc * Pos(ix * BTN_POST_SPAN / 2, 0, -FP_T)
    fp_local += p * Cylinder(BTN_POST_D / 2, BTN_STANDOFF, align=TOP)
    fp_local += p * Cone(BTN_POST_D / 2, 4.5, 2.5, align=TOP)
    fp_local -= p * Pos(0, 0, -BTN_STANDOFF) * Cylinder(
        STANDOFF_PILOT_D / 2, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    fp_local -= p * Pos(0, 0, -BTN_STANDOFF - 0.1) * Cone(
        STANDOFF_PILOT_D / 2 + 0.6, STANDOFF_PILOT_D / 2, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
keepouts["button_board"] = fp_loc * btn_loc * Pos(0, 0, -FP_T - BTN_STANDOFF) * Box(*BTN_BOARD, align=TOP)

for sx in (-1, 1):
    for sy in (-1, 1):
        p = Pos(sx * FP_SCREWS[0] / 2, sy * FP_SCREWS[1] / 2, -FP_T)
        fp_local += p * Cylinder(6.0 / 2, 2.0, align=TOP)
        fp_local -= p * Pos(0, 0, -2.0) * Cylinder(1.9 / 2, 3.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
        fp_local -= p * Pos(0, 0, -2.1) * Cone(1.9 / 2 + 0.5, 1.9 / 2, 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN))

faceplate_asm = fp_loc * fp_local
faceplate_print = Rot(180, 0, 0) * fp_local

# Recessed dead-horizontal rear port bay ("cable garage") with 45 deg printable sills
z_bay_lo = REAR_BAY_Z - REAR_BAY_H / 2
z_bay_hi = REAR_BAY_Z + REAR_BAY_H / 2
y_bay_in = REAR_BAY_Y - WALL
bay_wall_diag = WALL * (2**0.5 - 1)  # extra vertical margin so 45 deg walls stay >= WALL thick
y_bay_far = D / 2 + 6.0
bay_add_yz = Polygon(
    (y_bay_in, z_bay_lo - bay_wall_diag),
    (y_bay_in, z_bay_hi + bay_wall_diag),
    (y_bay_far, z_bay_hi + bay_wall_diag + (y_bay_far - y_bay_in)),
    (y_bay_far, z_bay_lo - bay_wall_diag - (y_bay_far - y_bay_in)),
    align=None,
)
bay_add = extrude(make_face(Plane.YZ * bay_add_yz), amount=REAR_BAY_W / 2 + WALL, both=True)
shell += bay_add & outer

bay_cut_yz = Polygon(
    (REAR_BAY_Y, z_bay_lo),
    (REAR_BAY_Y, z_bay_hi),
    (y_bay_far, z_bay_hi),
    (y_bay_far, z_bay_lo - (y_bay_far - REAR_BAY_Y)),
    align=None,
)
bay_cut = extrude(make_face(Plane.YZ * bay_cut_yz), amount=REAR_BAY_W / 2, both=True)
bay_cut_verts = [
    e for e in bay_cut.edges()
    if abs(abs(e.center().X) - REAR_BAY_W / 2) < 0.1 and abs(e.center().Y - REAR_BAY_Y) < 0.1
]
bay_cut = fillet(bay_cut_verts, radius=REAR_BAY_R)
shell -= bay_cut

for name, d, r, depth, bx, bz in BACK_HOLES:
    loc = Location(Plane(origin=(bx, REAR_BAY_Y, bz), x_dir=(-1, 0, 0), z_dir=(0, 1, 0)))
    shell -= loc * Cylinder(d / 2, 4 * WALL)
    shell -= loc * Pos(0, 0, -HOLE_CHAMFER) * Cone(
        d / 2, d / 2 + HOLE_CHAMFER + 0.5, HOLE_CHAMFER + 0.5,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    keepouts[name] = behind(loc, Cylinder(r, depth, align=TOP))


def add_slide_cradle(plate, cx, cy, sx, sy, lift, rail_len, back_w, axis="x", slot_h=SLIDE_SLOT_H, keeper_od=6.5, keeper_dh=0.0, with_keeper=True):
    """3-wall slide-in cradle with open corners/ends, lead-in chamfers, and an M2 keeper post."""
    min_z = (Align.CENTER, Align.CENTER, Align.MIN)
    max_z = (Align.CENTER, Align.CENTER, Align.MAX)
    board_len, board_w = (sx, sy) if axis == "x" else (sy, sx)
    wall_h = lift + slot_h + 1.2
    x_end = rail_len / 2
    adds, subs = [], []
    shelf_w = 1.6  # sits inside the 1.4 mm PCB edge margin (+ 0.25 mm gap), clear of lower-deck components
    for iy in (-1, 1):
        y_in = iy * (board_w / 2 + SLIDE_GAP)
        adds.append(Pos(0, y_in + iy * SLIDE_WALL / 2, PLATE_T) * Box(rail_len, SLIDE_WALL, wall_h, align=min_z))
        if lift <= 3:
            adds.append(Pos(0, y_in - iy * shelf_w / 2, PLATE_T) * Box(rail_len, shelf_w, lift, align=min_z))
        else:
            adds.append(Pos(0, y_in - iy * shelf_w / 2, PLATE_T + lift - 2.0) * Box(rail_len, shelf_w, 2.0, align=min_z))
            tri = Polygon(
                (y_in, PLATE_T + lift - 2.0),
                (y_in - iy * shelf_w, PLATE_T + lift - 2.0),
                (y_in, PLATE_T + lift - 2.0 - shelf_w),
                align=None,
            )
            adds.append(extrude(Plane.YZ * tri, amount=rail_len / 2, both=True))
        adds.append(Pos(0, y_in - iy * SLIDE_LIP / 2, PLATE_T + lift + slot_h) * Box(
            rail_len, SLIDE_LIP, 1.2, align=min_z
        ))
        lead = Polygon(
            (x_end + 0.1, y_in - 0.1 * iy),
            (x_end + 0.1, y_in + 0.9 * iy),
            (x_end - 0.9, y_in - 0.1 * iy),
            align=None,
        )
        subs.append(Pos(0, 0, PLATE_T + lift) * extrude(Plane.XY * lead, amount=slot_h))
    adds.append(Pos(-board_len / 2 - SLIDE_GAP - 1.0, 0, PLATE_T) * Box(2.0, back_w, wall_h, align=min_z))
    if with_keeper:
        kx, kh = board_len / 2 + keeper_od / 2 + 0.4, lift + PCB_T + keeper_dh
        adds.append(Pos(kx, 0, PLATE_T) * Cylinder(keeper_od / 2, kh, align=min_z))
        adds.append(Pos(kx, 0, PLATE_T) * Cone(4.5, keeper_od / 2, min(kh * 0.45, 4.5), align=min_z))
        subs.append(Pos(kx, 0, PLATE_T + kh) * Cylinder(STANDOFF_PILOT_D / 2, min(kh + 1.5, 8.0), align=max_z))
        subs.append(Pos(kx, 0, PLATE_T + kh + 0.1) * Cone(STANDOFF_PILOT_D / 2, STANDOFF_PILOT_D / 2 + 0.6, 0.6, align=max_z))
    loc = Pos(cx, cy, 0) * (Rot(0, 0, -90) if axis == "y" else Location())
    for a_part in adds:
        plate += loc * a_part
    for s_part in subs:
        plate -= loc * s_part
    return plate


# Inset floating plinth base: 1.0 mm shadow-reveal neck at Z=0, 8 deg tapered skirt below,
# 45 deg support-free transition up into the shell's slip-fit registration shelf.
plinth_w = W - 2 * WALL - 2 * PLINTH_CLEAR
plinth_d = D - 2 * WALL - 2 * PLINTH_CLEAR
r_reg = INNER_SIDE_R - PLINTH_CLEAR
neck_w = plinth_w - 2 * PLINTH_NECK_INSET
neck_d = plinth_d - 2 * PLINTH_NECK_INSET
r_neck = r_reg - PLINTH_NECK_INSET
draft = (PLINTH_SHOW - PLINTH_NECK_H) * tan(radians(PLINTH_DRAFT))
bot_w = neck_w - 2 * draft
bot_d = neck_d - 2 * draft
r_bot = max(r_neck - draft, 1.5)

plate = loft([
    Plane.XY.offset(-PLINTH_SHOW) * RectangleRounded(bot_w, bot_d, r_bot),
    Plane.XY.offset(-PLINTH_NECK_H) * RectangleRounded(neck_w, neck_d, r_neck),
])
plate += extrude(Plane.XY.offset(-PLINTH_NECK_H) * RectangleRounded(neck_w, neck_d, r_neck), PLINTH_NECK_H)
plate += loft([
    Plane.XY.offset(0.0) * RectangleRounded(neck_w, neck_d, r_neck),
    Plane.XY.offset(PLINTH_NECK_INSET) * RectangleRounded(plinth_w, plinth_d, r_reg),
])
plate += extrude(Plane.XY.offset(PLINTH_NECK_INSET) * RectangleRounded(plinth_w, plinth_d, r_reg), PLATE_T - PLINTH_NECK_INSET)

for x, y in boss_holes:
    plate -= Pos(x, y, -PLINTH_SHOW) * Cylinder(PLATE_SCREW_D / 2, PLINTH_SHOW + PLATE_T + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate -= Pos(x, y, -PLINTH_SHOW) * Cylinder(6.4 / 2, 4.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    plate -= Pos(x, y, -PLINTH_SHOW) * Cylinder(FOOT_D / 2, FOOT_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))

# Hidden laser-cut steel ballast plate pocket recessed 2 mm into base tray floor (Z = 1..3);
# 4.5 mm steel plate sits Z = 1..5.5 (2.5 mm below PCBs, 6 mm solid plinth floor beneath).
def make_ballast_face():
    rects = [
        ((-59.0, 17.0), (-7.0, 37.0)),     # under perfboard
        ((8.0, 52.0), (-39.0, -20.0)),     # front-right wing (clears mosfet keeper & corner boss)
        ((8.0, 17.0), (-21.0, -6.0)),      # right bridge
        ((-54.0, -28.0), (-39.0, -6.0)),   # front-left wing + bridge (clears perfboard keeper & buck)
    ]
    face = None
    for (x0, x1), (y0, y1) in rects:
        r = Pos((x0 + x1) / 2, (y0 + y1) / 2) * Rectangle(x1 - x0, y1 - y0)
        face = r if face is None else face + r
    return fillet(face.vertices(), radius=2.0)

ballast_pocket_face = make_ballast_face()
plate -= extrude(Plane.XY.offset(PLATE_T - BALLAST_RECESS) * ballast_pocket_face, BALLAST_RECESS + 1.0)

ballast_steel_face = offset(ballast_pocket_face, -CLEAR)
ballast_solid = extrude(Plane.XY.offset(PLATE_T - BALLAST_RECESS) * ballast_steel_face, BALLAST_T)

# Dual bottom convection intake vent banks directly under perfboard & MOSFETs (Y = 4..24)
for ix in INTAKE_XS:
    plate -= Pos(ix, INTAKE_Y, -PLINTH_SHOW - 1) * extrude(
        RectangleRounded(INTAKE_W, INTAKE_L, INTAKE_W / 2 - 0.01), PLINTH_SHOW + PLATE_T + 2
    )
    if ix < 0:
        ballast_solid -= Pos(ix, INTAKE_Y, 0) * extrude(
            RectangleRounded(INTAKE_W + 1.2, INTAKE_L + 1.2, (INTAKE_W + 1.2) / 2 - 0.01), PLATE_T + BALLAST_T + 2
        )
keepouts["ballast_plate"] = ballast_solid

for name, sx, sy, h, cx, cy, rail_len, back_w, lift, axis in FLOOR:
    z0 = PLATE_T + lift
    comp_sx = sx - (2 * (SLIDE_LIP + 0.2) if axis == "y" else 0)
    comp_sy = sy - (2 * (SLIDE_LIP + 0.2) if axis == "x" else 0)
    keepouts[name] = (
        Pos(cx, cy, z0) * Box(sx, sy, PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        + Pos(cx, cy, z0 + PCB_T) * Box(
            comp_sx, comp_sy, h - PCB_T, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
    )
    plate = add_slide_cradle(
        plate, cx, cy, sx, sy, lift, rail_len, back_w, axis,
        slot_h=2.4 if name == "buck" else SLIDE_SLOT_H,
        keeper_dh=-2.0 if name.startswith("mosfet") else 0.0,
        with_keeper=(name != "mosfet_1"),
    )

# USB-C socket: rear-mounted from inside into an inverted-U alignment pocket (open on -Z so it
# prints upside-down with zero floating cantilever) so the outer left wall shows only a snug pill.
uy, uz = USB_YZ
x_in = -W / 2 + WALL
x_plate_front = -W / 2 + USB_FRONT_WALL
uw, uh = USB_PLATE[0] + CLEAR, USB_PLATE[1] + CLEAR
z_pad_top = uz + USB_PAD[1] / 2
z_pkt_bot = uz - uh / 2
shell += Pos(x_in, uy, z_pkt_bot) * Box(
    USB_PAD[2], USB_PAD[0], z_pad_top - z_pkt_bot, align=(Align.MIN, Align.CENTER, Align.MIN)
)
shell += side_wedge(-1, USB_PAD[2], z_pad_top, uy - USB_PAD[0] / 2, uy + USB_PAD[0] / 2)
# Inside inverted-U pocket for 20 x 7 x 1.5 mm fixing plate + clearance (open at bottom -Z)
shell -= Pos(x_plate_front, uy, z_pkt_bot - 0.5) * Box(
    USB_PAD[2] + WALL, uw, uh + 0.5, align=(Align.MIN, Align.CENTER, Align.MIN)
)
# Snug pill/stadium outer overmold recess (with crisp 0.4 mm outer rim chamfer)
ow, oh = USB_OUTER_PILL
shell -= extrude(
    Plane.YZ.offset(-W / 2 - 0.5) * Pos(uy, uz) * RectangleRounded(ow, oh, oh / 2 - 0.01),
    USB_OUTER_DEPTH + 0.5,
)
shell -= loft([
    Plane.YZ.offset(-W / 2 + USB_OUTER_CHAMF) * Pos(uy, uz) * RectangleRounded(ow, oh, oh / 2 - 0.01),
    Plane.YZ.offset(-W / 2 - 0.5) * Pos(uy, uz) * RectangleRounded(
        ow + 2 * (USB_OUTER_CHAMF + 0.5), oh + 2 * (USB_OUTER_CHAMF + 0.5), oh / 2 + USB_OUTER_CHAMF + 0.49
    ),
])
# Snug pill/stadium inner connector nose aperture through the remaining bezel wall
iw, ih = USB_INNER_PILL
shell -= extrude(
    Plane.YZ.offset(-W / 2 - 0.5) * Pos(uy, uz) * RectangleRounded(iw, ih, ih / 2 - 0.01),
    USB_FRONT_WALL + 1.5,
)
# Blind M2 screw pilots from inside fixing plate seat (2.0 mm deep, leaving 0.8 mm unbroken outer skin)
usb_pilot_depth = USB_FRONT_WALL - 0.8
for dy in (-USB_SCREW_C / 2, USB_SCREW_C / 2):
    shell -= Pos(x_plate_front, uy + dy, uz) * Rot(0, -90, 0) * Cylinder(
        USB_PILOT_D / 2, usb_pilot_depth, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    shell -= Pos(x_plate_front + 0.1, uy + dy, uz) * Rot(0, -90, 0) * Cone(
        USB_PILOT_D / 2 + 0.5, USB_PILOT_D / 2, 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
x_plate_back = x_plate_front + USB_PLATE[2]
keepouts["usb_shell"] = Pos(x_plate_back, uy, uz) * Box(USB_BEHIND[2], USB_INNER_PILL[0] - 0.5, USB_INNER_PILL[1] - 0.2, align=(Align.MIN, Align.CENTER, Align.CENTER))
keepouts["usb_pins"] = Pos(x_plate_back, uy, uz) * Box(USB_BEHIND[2], USB_BEHIND[0], USB_BEHIND[1], align=(Align.MIN, Align.CENTER, Align.CENTER))

# ── Checks ─────────────────────────────────────────────────────────────────
print(f"shell      valid {shell.is_valid}  solids {len(shell.solids())}  vol {shell.volume/1000:.1f} cm^3")
print(f"faceplate  valid {faceplate_print.is_valid}  solids {len(faceplate_print.solids())}  vol {faceplate_print.volume/1000:.1f} cm^3")
print(f"plate      valid {plate.is_valid}  solids {len(plate.solids())}  vol {plate.volume/1000:.1f} cm^3")
print(f"ballast    vol {ballast_solid.volume/1000:.1f} cm^3  mass {ballast_solid.volume * 7.85 / 1000:.0f} g (mild steel)")
bb = (shell + plate).bounding_box()
print(f"overall bbox {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")

for a_name, b_name, a_part, b_part in (
    ("shell", "faceplate", shell, faceplate_asm),
    ("shell", "plate", shell, plate),
    ("faceplate", "plate", faceplate_asm, plate),
):
    hit = (a_part & b_part).volume
    if hit > 0.5:
        print(f"  PART CLASH {a_name} x {b_name}: {hit:.1f} mm^3")

problems = 0
names = list(keepouts)
for i, n in enumerate(names):
    for other, shape in [("shell", shell), ("faceplate", faceplate_asm), ("plate", plate)] + [(m, keepouts[m]) for m in names[i + 1:]]:
        hit = (keepouts[n] & shape).volume
        if hit > 0.5 and {n, other} != {"usb_shell", "usb_pins"}:
            print(f"  CLASH {n} x {other}: {hit:.1f} mm^3")
            problems += 1
print(f"keep-out clashes: {problems}")

# ── Export ─────────────────────────────────────────────────────────────────
OUT.mkdir(exist_ok=True)
for name, part in (("enclosure_shell", shell), ("enclosure_faceplate", faceplate_print), ("enclosure_plate", plate)):
    export_step(part, str(OUT / f"{name}.step"))
    export_stl(part, str(OUT / f"{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
export_step(Compound([shell, faceplate_asm, plate] + list(keepouts.values())), str(OUT / "enclosure_assembly.step"))
