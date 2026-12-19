"""Side-by-side test print for two screwless/clamped 18 x 11.8 mm buck converter mounts.

    .venv/Scripts/python.exe parts/test_buck.py

Exports:
  - out/test_buck_mounts.stl : Option #2 (open-ended snap-clip cradle) + Option #4 (rails + M2 standoffs)
  - out/test_buck_clamp.stl  : Option #4 arched clamp bar (uses two M2x6 or M2x8 screws)
"""
from build123d import *
from enclosure import OUT, PLATE_T, STANDOFF_D, STANDOFF_PILOT_D

# ── Parameters (mm) ────────────────────────────────────────────────────────
BUCK_L, BUCK_W, BUCK_T = 18.0, 11.8, 1.6
LIFT = 2.0                  # air gap under PCB
CLIP_GAP = 0.25             # clearance per side on the 11.8 mm width
CLAMP_SPAN = 18.8           # M2 standoff center-to-center across Y
CLAMP_HOLE_D = 2.4          # M2 clearance hole in clamp bar

MIN_Z = (Align.CENTER, Align.CENTER, Align.MIN)
MAX_Z = (Align.CENTER, Align.CENTER, Align.MAX)

mounts = Pos(0, 0, PLATE_T / 2) * Box(64, 32, PLATE_T)

# ── Option #2 (left, cx = -16): open-ended snap-clip cradle ────────────────
cx2 = -16.0
for sy in (-1, 1):
    mounts += Pos(cx2, sy * (BUCK_W / 2 - 0.75), PLATE_T + LIFT / 2) * Box(14, 1.5, LIFT)

# Fixed lipped wall (y < 0)
y_fix = -(BUCK_W / 2 + CLIP_GAP)
fix_h = LIFT + BUCK_T + 1.0
mounts += Pos(cx2, y_fix - 1.0, PLATE_T) * Box(10, 2.0, fix_h, align=MIN_Z)
mounts += Pos(cx2, y_fix + 0.4, PLATE_T + LIFT + BUCK_T + 0.2) * Box(10, 0.8, 0.8, align=MIN_Z)

# Flexible snap-clip arm (y > 0)
y_flex = BUCK_W / 2 + CLIP_GAP
flex_h = LIFT + BUCK_T + 1.4
mounts += Pos(cx2, y_flex + 0.5, PLATE_T) * Box(10, 1.0, flex_h, align=MIN_Z)
tooth_z = PLATE_T + LIFT + BUCK_T + 0.2
tooth = Polygon((y_flex, tooth_z), (y_flex - 0.5, tooth_z), (y_flex, tooth_z + 0.8), align=None)
mounts += Pos(cx2, 0, 0) * extrude(Plane.YZ * tooth, amount=5.0, both=True)

# ── Option #4 (right, cx = +16): support rails + M2 standoffs ──────────────
cx4 = 16.0
for sy in (-1, 1):
    mounts += Pos(cx4, sy * (BUCK_W / 2 - 0.75), PLATE_T + LIFT / 2) * Box(14, 1.5, LIFT)

standoff_h = LIFT + BUCK_T - 0.2
for sy in (-1, 1):
    hy = sy * CLAMP_SPAN / 2
    mounts += Pos(cx4, hy, PLATE_T) * Cylinder(STANDOFF_D / 2, standoff_h, align=MIN_Z)
    mounts -= Pos(cx4, hy, PLATE_T + standoff_h) * Cylinder(STANDOFF_PILOT_D / 2, 5.0, align=MAX_Z)

# ── Option #4 clamp bar (separate part) ────────────────────────────────────
clamp = Pos(0, 0, 3.0) * Box(5.0, 25.0, 6.0)
clamp -= Pos(0, 0, 3.5 / 2) * Box(6.0, 9.0, 3.5)
for sy in (-1, 1):
    clamp -= Pos(0, sy * CLAMP_SPAN / 2, 3.0) * Cylinder(CLAMP_HOLE_D / 2, 7.0)

# ── Checks & Export ────────────────────────────────────────────────────────
OUT.mkdir(exist_ok=True)
for name, part in (("test_buck_mounts", mounts), ("test_buck_clamp", clamp)):
    bb = part.bounding_box()
    solids = len(part.solids())
    print(f"{name:18} {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm  {part.volume/1000:.2f} cm^3  solids {solids}  valid {part.is_valid}")
    assert solids == 1 and part.is_valid, name
    export_stl(part, str(OUT / f"{name}.stl"))
