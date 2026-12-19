"""Measure a STEP file: bodies, bbox, volume, faces, and round features.

    .venv/Scripts/python.exe inspect_step.py desktop_fan_3.step
"""
import sys

from build123d import *

IN = 25.4


def main(path):
    shape = import_step(path)
    solids = shape.solids()
    bb = shape.bounding_box()
    vol = sum(s.volume for s in solids)

    print(f"{path}")
    print(f"  solids    : {len(solids)}   valid: {shape.is_valid}")
    print(f"  volume    : {vol:,.1f} mm^3  ({vol/1000:.1f} cm^3)")
    print(f"  bbox mm   : {bb.size.X:.3f} x {bb.size.Y:.3f} x {bb.size.Z:.3f}")
    print(f"  bbox in   : {bb.size.X/IN:.3f} x {bb.size.Y/IN:.3f} x {bb.size.Z/IN:.3f}")
    print(f"  min / max : ({bb.min.X:.2f}, {bb.min.Y:.2f}, {bb.min.Z:.2f})"
          f" / ({bb.max.X:.2f}, {bb.max.Y:.2f}, {bb.max.Z:.2f})")

    faces = shape.faces()
    planes = sum(1 for f in faces if f.geom_type == GeomType.PLANE)
    print(f"  faces     : {len(faces)} ({planes} planar)   edges: {len(shape.edges())}")

    # Round features. Group by radius and read the AXIS OF ROTATION -- a face
    # centroid is not on the axis for a partial arc, so it misreports position.
    cyls = [f for f in faces if f.geom_type == GeomType.CYLINDER]
    by_r = {}
    for f in cyls:
        by_r.setdefault(round(f.radius, 3), []).append(f)

    for r, fs in sorted(by_r.items()):
        area = sum(f.area for f in fs)
        print(f"\n  r={r:.3f}  d={2*r:.3f} mm ({2*r/IN:.4f} in)  "
              f"x{len(fs)} face(s)  area={area:,.1f} mm^2")
        if r < 5 and len(fs) > 8:
            print("    (many small equal-radius faces: edge fillets)")
            continue
        for f in fs:
            ax = f.axis_of_rotation
            p, v = ax.position, ax.direction
            d = (abs(v.X), abs(v.Y), abs(v.Z))
            name = ("X" if d[0] > 0.9 else "Y" if d[1] > 0.9
                    else "Z" if d[2] > 0.9 else "skew")
            fb = f.bounding_box()
            L = (fb.size.X if name == "X" else
                 fb.size.Y if name == "Y" else fb.size.Z)
            sweep = f.area / (r * L) * 57.2958 if L > 1e-6 else 0.0
            tag = "  (full round)" if sweep > 355 else ""
            print(f"    axis {name} at ({p.X:.2f}, {p.Y:.2f}, {p.Z:.2f})  "
                  f"length {L:.2f} mm  sweep {sweep:.0f} deg{tag}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "desktop_fan_3.step"))
