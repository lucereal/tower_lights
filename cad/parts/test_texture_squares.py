"""Small flat squares for judging the faceplate textures — quick to print.

    .venv/Scripts/python.exe parts/test_texture_squares.py             # all 4
    .venv/Scripts/python.exe parts/test_texture_squares.py hex tri     # specific ones

Same pattern code and full-scale grooves as test_faceplate_textures.py, but on a plain
square with no holes or bosses. Exports face-down to out/tex_square_<name>.stl.
"""
import sys
import numpy as np
from build123d import *
import test_faceplate_textures as T

SIZE   = 28.0   # half the 56 mm faceplate height
THICK  = 1.5    # half the 3 mm faceplate thickness
BORDER = 1.5    # flat frame around the texture

# Keep the Voronoi cell size the same as on the full faceplate (seeds per mm^2).
T.VORONOI_COUNT = round(T.VORONOI_COUNT * (SIZE + 8) ** 2 / ((T.FP_W + 8) * (T.FP_H + 8)))
T.FP_W = T.FP_H = SIZE
T.CHEVRON_SPLIT = 0.0


def square_sdf(cell):
    d = np.abs(cell).max(axis=1) - (SIZE / 2 - BORDER)
    return float(d.min()), float(d.max())


T.cell_mask_sdf = square_sdf

BUILDERS = {"voronoi": T.build_voronoi, "hex": T.build_hex,
            "tri": T.build_tri, "chevron": T.build_chevron}


def main():
    base = Pos(0, 0, -THICK / 2) * Box(SIZE, SIZE, THICK)
    mask = make_face(Rectangle(SIZE - 2 * BORDER, SIZE - 2 * BORDER))
    T.OUT.mkdir(exist_ok=True)
    for name in sys.argv[1:] or BUILDERS:
        part = Rot(180, 0, 0) * BUILDERS[name](base, mask)
        part = Pos(0, 0, -part.bounding_box().min.Z) * part
        assert len(part.solids()) == 1 and part.is_valid, f"{name} invalid!"
        export_stl(part, str(T.OUT / f"tex_square_{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
        s = part.bounding_box().size
        print(f"tex_square_{name}: {s.X:.2f} x {s.Y:.2f} x {s.Z:.2f} mm, "
              f"{part.volume / 1000:.2f} cm^3, grooves {base.volume - part.volume:.1f} mm^3", flush=True)


if __name__ == "__main__":
    main()
