"""Small fit-test prints, cut straight out of the real enclosure so they always match it.

    .venv/Scripts/python.exe parts/test_pieces.py

Every piece lies flat on the bed with its outside face down. Exports to out/test_*.stl.
"""
from build123d import *
from enclosure import OUT, W, H, PLATE_T, BTN_U, LCD_UV, REAR_BAY_Y, REAR_BAY_Z, USB_YZ, face_loc, faceplate_asm, plate, shell


def crop(part, loc, u0, u1, v0, v1, depth):
    """Cut a patch of wall, depth mm inward from its outside face, and lay it outside-down."""
    local = loc.inverse() * part
    box = Pos((u0 + u1) / 2, (v0 + v1) / 2, 0) * Box(u1 - u0, v1 - v0, 2 * depth)
    return Rot(180, 0, 0) * (local & box)


MINI_SCALE = 0.35
left = Location(Plane(origin=(-W / 2, *USB_YZ), x_dir=(0, -1, 0), z_dir=(-1, 0, 0)))
back = Location(Plane(origin=(-20, REAR_BAY_Y, REAR_BAY_Z), x_dir=(-1, 0, 0), z_dir=(0, 1, 0)))
pieces = {
    "test_lcd":      crop(faceplate_asm, face_loc("front", *LCD_UV), -33, 33, -21, 21, 9),
    "test_controls": crop(faceplate_asm, face_loc("front", BTN_U, 39.0), -24, 24, -22, 22, 12),
    "test_usb":      crop(shell, left, -16, 16, -9, 12, 10),
    "test_back":     crop(shell, back, -30, 30, -8.5, 8.5, 5),
    "test_plate":    plate & (Pos(46.5, 13.0, 0) * Box(46, 68, 80)),
    "test_buck_fit": plate & (Pos(-8.5, -32.0, 0) * Box(30, 20, 40)),
    "test_shell_mini": Pos(0, 0, (PLATE_T + H) * MINI_SCALE) * Rot(180, 0, 0) * scale(shell, MINI_SCALE),
}
for name, part in pieces.items():
    bb = part.bounding_box()
    solids = len(part.solids())
    print(f"{name:14} {bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.1f} mm  {part.volume/1000:.1f} cm^3  solids {solids}  valid {part.is_valid}")
    assert solids == 1 and part.is_valid, name
    export_stl(part, str(OUT / f"{name}.stl"))
