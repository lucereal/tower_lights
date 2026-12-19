"""Verify the CAD toolchain: build123d modeling -> STEP/STL export -> trimesh inspection."""
from build123d import *
import trimesh, manifold3d, numpy as np

# A bracket: 60x40x6 plate, two M5 holes, one filleted edge.
with BuildPart() as bracket:
    Box(60, 40, 6)
    with Locations((-18, 0, 0), (18, 0, 0)):
        Hole(2.5)
    fillet(bracket.edges().filter_by(Axis.Z), radius=5)

export_step(bracket.part, "out/smoke_bracket.step")
export_stl(bracket.part, "out/smoke_bracket.stl")

m = trimesh.load("out/smoke_bracket.stl")
print(f"build123d  volume : {bracket.part.volume:>10.2f} mm^3")
print(f"trimesh    volume : {m.volume:>10.2f} mm^3")
print(f"watertight        : {m.is_watertight}")
print(f"bbox              : {np.round(m.extents, 3)}")
print(f"boolean engines    : {list(trimesh.boolean.engines) if hasattr(trimesh.boolean, 'engines') else 'n/a'}")
