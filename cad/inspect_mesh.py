"""Inspect an STL/3MF/OBJ, or two of them for interference.

    .venv/Scripts/python.exe inspect_mesh.py out/printer_table.stl
    .venv/Scripts/python.exe inspect_mesh.py part_a.stl part_b.stl
"""
import sys
import trimesh

IN = 25.4


def report(path):
    m = trimesh.load(path)
    bodies = m.split(only_watertight=False)
    vol = sum(abs(b.volume) for b in bodies)
    print(f"\n{path}")
    print(f"  bodies      : {len(bodies)}  (all watertight: "
          f"{all(b.is_watertight for b in bodies)})")
    print(f"  volume      : {vol:,.1f} mm^3  ({vol / 1e6:.3f} dm^3)")
    print(f"  bbox mm     : {' x '.join(f'{e:.2f}' for e in m.extents)}")
    print(f"  bbox in     : {' x '.join(f'{e / IN:.3f}' for e in m.extents)}")
    print(f"  area        : {m.area:,.1f} mm^2")
    print(f"  triangles   : {len(m.faces):,}")
    return m


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    meshes = [report(p) for p in argv]
    if len(meshes) == 2:
        hit = meshes[0].intersection(meshes[1])
        v = abs(hit.volume) if hit is not None and not hit.is_empty else 0.0
        print(f"\ninterference : {v:,.3f} mm^3"
              f"{'  -- CLEAR' if v < 1e-6 else '  -- PARTS COLLIDE'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
