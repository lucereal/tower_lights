"""Faceplate front-texture sandbox — 4 dense, bridge-free 45-deg V-groove patterns.

    .venv/Scripts/python.exe parts/test_faceplate_textures.py                # build all 4
    .venv/Scripts/python.exe parts/test_faceplate_textures.py hex voronoi    # build specific ones

Generates print-ready textured faceplates (matching enclosure.py 1:1, including rear
LCD bosses, button standoffs, and corner M2 bosses), previews them in ocp-vscode when
the viewer is open, and exports STEP + face-down STL files to:
    out/fp_tex_voronoi.{stl,step}
    out/fp_tex_hex.{stl,step}
    out/fp_tex_tri.{stl,step}
    out/fp_tex_chevron.{stl,step}

Every pattern uses 45-degree V-grooves (default 0.56 mm mouth on Z=0 tapering at 45 deg
to a 0.28 mm deep V-apex) so face-down FDM prints step inward purely with normal
perimeters—zero flat roofs and zero bridging strands inside the grooves.
"""
from math import cos, pi, radians, sin, sqrt
from pathlib import Path
import sys
import numpy as np
from scipy.spatial import Voronoi
from build123d import *

OUT = Path(__file__).resolve().parent.parent / "out"

# ── Texture Parameters (mm) — tweak freely and re-run ──────────────────────
V_DEPTH        = 0.28   # 45-deg V-groove depth (mouth width = 2 * V_DEPTH = 0.56 mm)
V_APEX_GAP     = 0.04   # tiny 0.04 mm crease at V-apex (avoids OCCT knife edges; fuses solid on 0.4 mm nozzle)
BORDER_MARGIN  = 2.6    # clean flat frame inset from outer faceplate edge
LCD_MARGIN     = 2.2    # clean flat frame around cover-lens rabbet
KNOB_COLLAR_R  = 9.0    # clean circular pad around encoder & pot shafts (18 mm dia)
BTN_COLLAR_R   = 8.5    # clean circular pad around pushbutton cap (17 mm dia)

VORONOI_COUNT  = 680    # dense micro-Voronoi cells (~3.3 mm avg across faceplate bbox)
VORONOI_SEED   = 42     # change for a different organic cell layout
VORONOI_RELAX  = 3      # Lloyd relaxation passes (0 = raw random, 2–3 = balanced cells)
HEX_PITCH      = 2.6    # dense micro-honeycomb pitch (~2.0 mm flat island tops)
TRI_PITCH      = 3.4    # dense micro-triangle pitch
CHEVRON_PITCH  = 1.4    # dense micro-chevron groove spacing
CHEVRON_ANGLE  = 35.0   # chevron tilt angle (deg)
CHEVRON_SPLIT  = 3.5    # X center where left/right chevrons meet (between LCD and knobs)

# ── Faceplate Geometry (synced 1:1 with parts/enclosure.py) ────────────────
FP_W, FP_H         = 120.0, 56.0
FP_R, FP_T         = 8.5, 3.0
FP_SCREWS          = (111.0, 45.0)
FRONT_H            = (74.0 - 11.0) / cos(radians(36.0))
LCD_UV             = (-24.0, 39.0)
LCD_HOLES          = (53.0, 30.0)
LCD_GLASS          = (48.3, 35.0)
LCD_GLASS_H        = 2.0
LCD_WINDOW         = (43.0, 32.5)
LCD_WIN_DU         = 2.1
LCD_BOSS           = (6.5, 6.5)
LCD_PILOT_D        = 1.9
LCD_SKIN           = 1.2
LCD_WIN_R          = 3.0
LCD_LENS_DEPTH     = 1.0
LCD_LENS_LIP       = 1.5
LCD_LENS_R         = 4.5
HOLE_CHAMFER       = 0.5
BTN_HOLE_D         = 12.2
BTN_STANDOFF       = 6.5
BTN_SKIRT_POCKET_D = 13.8
BTN_SKIRT_POCKET_H = 1.4
BTN_POST_SPAN      = 10 * 2.54
BTN_POST_D         = 6.5
STANDOFF_PILOT_D   = 1.9
ENC_U, POT_U, BTN_U = 20.5, 47.5, 34.0
FRONT_HOLES = [
    ("encoder", 8.0,        ENC_U, 50.0),
    ("pot",     8.0,        POT_U, 50.0),
    ("button",  BTN_HOLE_D, BTN_U, 27.0),
]

LCD_LOCAL_X = LCD_UV[0]
LCD_LOCAL_Y = LCD_UV[1] - FRONT_H / 2
WIN_LOCAL_X = LCD_LOCAL_X + LCD_WIN_DU
WIN_LOCAL_Y = LCD_LOCAL_Y


# ── Base Faceplate & Clean Keep-Out Mask ───────────────────────────────────
def build_base_faceplate() -> Part:
    """Exact faceplate from enclosure.py (front face at z=0, rear bosses toward -z)."""
    TOP = (Align.CENTER, Align.CENTER, Align.MAX)
    fp = extrude(Plane.XY.offset(-FP_T) * RectangleRounded(FP_W, FP_H, FP_R), FP_T)
    lcd_loc = Pos(LCD_LOCAL_X, LCD_LOCAL_Y, 0)
    for ix in (-1, 1):
        for iy in (-1, 1):
            at = Pos(ix * LCD_HOLES[0] / 2, iy * LCD_HOLES[1] / 2)
            boss_u = ix * (LCD_GLASS[0] / 2 + 0.15 + LCD_BOSS[0] / 2)
            boss_v = iy * LCD_HOLES[1] / 2
            fp += lcd_loc * Pos(boss_u, boss_v, -FP_T) * Box(LCD_BOSS[0], LCD_BOSS[1], LCD_GLASS_H, align=TOP)
            fp -= lcd_loc * at * Pos(0, 0, -LCD_SKIN) * Cylinder(LCD_PILOT_D / 2, FP_T + LCD_GLASS_H, align=TOP)
            fp -= lcd_loc * at * Pos(0, 0, -FP_T - LCD_GLASS_H - 0.1) * Cone(
                LCD_PILOT_D / 2 + 0.6, LCD_PILOT_D / 2, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
            )
    win_loc = Pos(WIN_LOCAL_X, WIN_LOCAL_Y, 0)
    fp -= win_loc * extrude(Plane.XY.offset(-2 * FP_T) * RectangleRounded(*LCD_WINDOW, LCD_WIN_R), 4 * FP_T)
    fp -= win_loc * extrude(
        Plane.XY.offset(-LCD_LENS_DEPTH) * RectangleRounded(
            LCD_WINDOW[0] + 2 * LCD_LENS_LIP, LCD_WINDOW[1] + 2 * LCD_LENS_LIP, LCD_LENS_R
        ),
        LCD_LENS_DEPTH + 1.0,
    )
    fp -= win_loc * loft([
        Plane.XY.offset(-FP_T + 0.3) * RectangleRounded(LCD_WINDOW[0], LCD_WINDOW[1], LCD_WIN_R),
        Plane.XY.offset(-FP_T - 0.3) * RectangleRounded(LCD_WINDOW[0] + 1.2, LCD_WINDOW[1] + 1.2, LCD_WIN_R + 0.6),
    ])
    for _, d, u, v in FRONT_HOLES:
        loc = Pos(u, v - FRONT_H / 2, 0)
        fp -= loc * Cylinder(d / 2, 4 * FP_T)
        fp -= loc * Pos(0, 0, -HOLE_CHAMFER) * Cone(
            d / 2, d / 2 + HOLE_CHAMFER + 0.5, HOLE_CHAMFER + 0.5,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        )
    btn_loc = Pos(BTN_U, 27.0 - FRONT_H / 2, 0)
    fp -= btn_loc * Pos(0, 0, -FP_T) * Cylinder(
        BTN_SKIRT_POCKET_D / 2, BTN_SKIRT_POCKET_H, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )
    for ix in (-1, 1):
        p = btn_loc * Pos(ix * BTN_POST_SPAN / 2, 0, -FP_T)
        fp += p * Cylinder(BTN_POST_D / 2, BTN_STANDOFF, align=TOP)
        fp += p * Cone(BTN_POST_D / 2, 4.5, 2.5, align=TOP)
        fp -= p * Pos(0, 0, -BTN_STANDOFF) * Cylinder(
            STANDOFF_PILOT_D / 2, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
        fp -= p * Pos(0, 0, -BTN_STANDOFF - 0.1) * Cone(
            STANDOFF_PILOT_D / 2 + 0.6, STANDOFF_PILOT_D / 2, 0.6, align=(Align.CENTER, Align.CENTER, Align.MIN)
        )
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = Pos(sx * FP_SCREWS[0] / 2, sy * FP_SCREWS[1] / 2, -FP_T)
            fp += p * Cylinder(6.0 / 2, 2.0, align=TOP)
            fp -= p * Pos(0, 0, -2.0) * Cylinder(1.9 / 2, 3.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
            fp -= p * Pos(0, 0, -2.1) * Cone(1.9 / 2 + 0.5, 1.9 / 2, 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return fp


def build_texture_mask() -> Face:
    """2D region on z=0 where V-grooves are allowed (leaves clean borders & control collars)."""
    mask = make_face(RectangleRounded(
        FP_W - 2 * BORDER_MARGIN,
        FP_H - 2 * BORDER_MARGIN,
        max(FP_R - BORDER_MARGIN, 1.5),
    ))
    lens_keepout = Pos(WIN_LOCAL_X, WIN_LOCAL_Y) * make_face(RectangleRounded(
        LCD_WINDOW[0] + 2 * (LCD_LENS_LIP + LCD_MARGIN),
        LCD_WINDOW[1] + 2 * (LCD_LENS_LIP + LCD_MARGIN),
        LCD_LENS_R + LCD_MARGIN,
    ))
    mask = mask - lens_keepout
    for name, _, u, v in FRONT_HOLES:
        r = BTN_COLLAR_R if name == "button" else KNOB_COLLAR_R
        mask = mask - (Pos(u, v - FRONT_H / 2) * Circle(r))
    return mask


# ── Exact 2D Signed-Distance Filter (for fast border-only clipping) ────────
def rrect_sdf(xs, ys, cx, cy, hx, hy, r):
    qx = np.abs(xs - cx) - (hx - r)
    qy = np.abs(ys - cy) - (hy - r)
    return np.hypot(np.maximum(qx, 0.0), np.maximum(qy, 0.0)) + np.minimum(np.maximum(qx, qy), 0.0) - r


def cell_mask_sdf(cell: np.ndarray):
    """Return (min_sdf, max_sdf) of cell vertices against texture_mask (negative = strictly inside)."""
    xs, ys = cell[:, 0], cell[:, 1]
    ox, oy = FP_W / 2 - BORDER_MARGIN, FP_H / 2 - BORDER_MARGIN
    orad = max(FP_R - BORDER_MARGIN, 1.5)
    lx = LCD_WINDOW[0] / 2 + LCD_LENS_LIP + LCD_MARGIN
    ly = LCD_WINDOW[1] / 2 + LCD_LENS_LIP + LCD_MARGIN
    lrad = LCD_LENS_R + LCD_MARGIN

    d = rrect_sdf(xs, ys, 0.0, 0.0, ox, oy, orad)
    d = np.maximum(d, -rrect_sdf(xs, ys, WIN_LOCAL_X, WIN_LOCAL_Y, lx, ly, lrad))
    for name, _, u, v in FRONT_HOLES:
        cy = v - FRONT_H / 2
        r = BTN_COLLAR_R if name == "button" else KNOB_COLLAR_R
        d = np.maximum(d, r - np.hypot(xs - u, ys - cy))
    return float(d.min()), float(d.max())


# ── Exact 2D Convex Polygon Helpers ────────────────────────────────────────
def clip_poly_halfplane(poly: np.ndarray, a: float, b: float, c: float) -> np.ndarray:
    """Sutherland-Hodgman clip of CCW polygon to half-plane a*x + b*y <= c."""
    if len(poly) < 3:
        return np.empty((0, 2))
    out = []
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        d1 = a * p1[0] + b * p1[1] - c
        d2 = a * p2[0] + b * p2[1] - c
        in1, in2 = d1 <= 1e-9, d2 <= 1e-9
        if in1 and in2:
            out.append(p2)
        elif in1 and not in2:
            t = d1 / (d1 - d2)
            out.append(p1 + t * (p2 - p1))
        elif not in1 and in2:
            t = d1 / (d1 - d2)
            out.append(p1 + t * (p2 - p1))
            out.append(p2)
    return np.array(out) if len(out) >= 3 else np.empty((0, 2))


def inset_convex_ccw(poly: np.ndarray, dist: float) -> np.ndarray:
    """Shrink a CCW convex polygon inward by `dist` along every edge normal."""
    res = poly.copy()
    n = len(poly)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i + 1) % n]
        e = p2 - p1
        el = float(np.hypot(e[0], e[1]))
        if el < 1e-7:
            continue
        nx, ny = e[1] / el, -e[0] / el
        c = nx * p1[0] + ny * p1[1] - dist
        res = clip_poly_halfplane(res, nx, ny, c)
        if len(res) < 3:
            return np.empty((0, 2))
    return res


def poly_area_and_centroid(poly: np.ndarray):
    x, y = poly[:, 0], poly[:, 1]
    x2, y2 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y2 - x2 * y
    area = 0.5 * float(np.sum(cross))
    if abs(area) < 1e-9:
        return 0.0, poly.mean(axis=0)
    cx = float(np.sum((x + x2) * cross)) / (6.0 * area)
    cy = float(np.sum((y + y2) * cross)) / (6.0 * area)
    return area, np.array([cx, cy])


def clean_poly_pts(poly: np.ndarray, min_edge=0.06):
    if len(poly) < 3:
        return []
    pts = []
    for p in poly:
        if not pts or np.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > min_edge:
            pts.append((float(p[0]), float(p[1])))
    if len(pts) >= 2 and np.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) <= min_edge:
        pts.pop()
    if len(pts) < 3:
        return []
    area, _ = poly_area_and_centroid(np.array(pts))
    return pts if abs(area) >= 0.2 else []


def cell_to_v_frustum(cell: np.ndarray):
    """Build a 45-deg beveled cell frustum rising from z = -V_DEPTH (full cell) to z = 0 (inset by V_DEPTH)."""
    bot_pts = clean_poly_pts(inset_convex_ccw(cell, V_APEX_GAP / 2.0))
    top_pts = clean_poly_pts(inset_convex_ccw(cell, V_DEPTH))
    if not bot_pts or not top_pts:
        return None
    f_bot = make_face(Polygon(*bot_pts, align=None))
    f_top = make_face(Polygon(*top_pts, align=None))
    root_pad = Pos(0, 0, -V_DEPTH - 0.1) * extrude(f_bot, amount=0.1)
    bevel = loft([Plane.XY.offset(-V_DEPTH) * f_bot, Plane.XY * f_top], ruled=True)
    return root_pad + bevel


# ── Pattern Builders (fast SDF pre-filter + border-only clipping) ──────────
def apply_frustums_to_mask(base_fp: Part, mask: Face, inner_frustums: list, border_frustums: list) -> Part:
    """Recess texture_mask by V_DEPTH, clip only border frustums, and fuse everything cleanly."""
    mask_prism = Pos(0, 0, -V_DEPTH - 0.15) * extrude(mask, amount=V_DEPTH + 0.3)
    tray_cut = Pos(0, 0, -V_DEPTH) * extrude(mask, amount=V_DEPTH + 0.2)
    solids = list(inner_frustums)
    if border_frustums:
        clipped = Compound(border_frustums) & mask_prism
        solids.extend(clipped.solids())
    return (base_fp - tray_cut) + Compound(solids)


def build_voronoi(base_fp: Part, mask: Face) -> Part:
    rng = np.random.default_rng(VORONOI_SEED)
    hw, hh = FP_W / 2 + 4.0, FP_H / 2 + 4.0
    pts = np.column_stack([rng.uniform(-hw, hw, VORONOI_COUNT), rng.uniform(-hh, hh, VORONOI_COUNT)])

    def bounded(seed_pts):
        mirrored = np.vstack([
            seed_pts,
            np.column_stack([2 * hw - seed_pts[:, 0], seed_pts[:, 1]]),
            np.column_stack([-2 * hw - seed_pts[:, 0], seed_pts[:, 1]]),
            np.column_stack([seed_pts[:, 0], 2 * hh - seed_pts[:, 1]]),
            np.column_stack([seed_pts[:, 0], -2 * hh - seed_pts[:, 1]]),
        ])
        vor = Voronoi(mirrored)
        cells = []
        for idx in range(len(seed_pts)):
            reg = vor.regions[vor.point_region[idx]]
            if not reg or -1 in reg:
                continue
            poly = vor.vertices[reg]
            area, _ = poly_area_and_centroid(poly)
            if area < 0:
                poly = poly[::-1]
            poly = clip_poly_halfplane(poly,  1,  0, hw)
            poly = clip_poly_halfplane(poly, -1,  0, hw)
            poly = clip_poly_halfplane(poly,  0,  1, hh)
            poly = clip_poly_halfplane(poly,  0, -1, hh)
            if len(poly) >= 3:
                cells.append(poly)
        return cells

    for _ in range(VORONOI_RELAX):
        cells = bounded(pts)
        pts = np.array([poly_area_and_centroid(c)[1] for c in cells])

    inner_f, border_f = [], []
    for cell in bounded(pts):
        dmin, dmax = cell_mask_sdf(cell)
        if dmin > 0.05:
            continue
        fr = cell_to_v_frustum(cell)
        if fr is None:
            continue
        (inner_f if dmax < -0.05 else border_f).append(fr)
    return apply_frustums_to_mask(base_fp, mask, inner_f, border_f)


def build_hex(base_fp: Part, mask: Face) -> Part:
    r_out = (HEX_PITCH / 2.0) / cos(pi / 6.0)
    proto_poly = np.array([
        [r_out * cos(radians(60 * k + 30)), r_out * sin(radians(60 * k + 30))]
        for k in range(6)
    ])
    proto_frustum = cell_to_v_frustum(proto_poly)
    dx = HEX_PITCH
    dy = HEX_PITCH * sqrt(3) / 2.0
    hw, hh = FP_W / 2 + dx, FP_H / 2 + dy
    inner_f, border_f = [], []
    row = 0
    y = -hh
    while y <= hh:
        x = -hw + ((dx / 2.0) if (row % 2) else 0.0)
        while x <= hw:
            cell = proto_poly + np.array([x, y])
            dmin, dmax = cell_mask_sdf(cell)
            if dmin <= 0.05:
                fr = Pos(x, y, 0) * proto_frustum
                (inner_f if dmax < -0.05 else border_f).append(fr)
            x += dx
        y += dy
        row += 1
    return apply_frustums_to_mask(base_fp, mask, inner_f, border_f)


def build_tri(base_fp: Part, mask: Face) -> Part:
    s = TRI_PITCH
    h = s * sqrt(3) / 2.0
    up_poly = np.array([[0.0, 0.0], [s, 0.0], [s / 2.0, h]])
    dn_poly = np.array([[s / 2.0, h], [s, 0.0], [1.5 * s, h]])
    up_fr = cell_to_v_frustum(up_poly)
    dn_fr = cell_to_v_frustum(dn_poly)
    hw, hh = FP_W / 2 + s, FP_H / 2 + h
    inner_f, border_f = [], []
    row = 0
    y = -hh
    while y <= hh:
        x = -hw - s + ((s / 2.0) if (row % 2) else 0.0)
        while x <= hw + s:
            for poly, proto in ((up_poly, up_fr), (dn_poly, dn_fr)):
                cell = poly + np.array([x, y])
                dmin, dmax = cell_mask_sdf(cell)
                if dmin <= 0.05:
                    fr = Pos(x, y, 0) * proto
                    (inner_f if dmax < -0.05 else border_f).append(fr)
            x += s
        y += h
        row += 1
    return apply_frustums_to_mask(base_fp, mask, inner_f, border_f)


def build_chevron(base_fp: Part, mask: Face) -> Part:
    """Subtract 45-deg V-trough chevron grooves clipped cleanly to texture_mask."""
    ang = radians(CHEVRON_ANGLE)
    diag_len = FP_W + FP_H + 40.0
    step_y = CHEVRON_PITCH / cos(ang)
    half_span = FP_H / 2 + FP_W * sin(ang) + 20.0

    v_prof = make_face(Plane.YZ * Polygon(
        (-V_DEPTH - 0.05, 0.05),
        ( V_DEPTH + 0.05, 0.05),
        ( 0.0,           -V_DEPTH),
        align=None,
    ))
    bar = extrude(v_prof, amount=diag_len / 2.0, both=True)

    mask_prism = Pos(0, 0, -V_DEPTH - 0.2) * extrude(mask, amount=V_DEPTH + 0.4)
    left_box = Pos(CHEVRON_SPLIT - FP_W, 0, 0) * Box(2 * FP_W, 2 * FP_H, 4.0)
    right_box = Pos(CHEVRON_SPLIT + FP_W, 0, 0) * Box(2 * FP_W, 2 * FP_H, 4.0)

    bars_l, bars_r = [], []
    y = -half_span
    while y <= half_span:
        bars_l.append(Pos(CHEVRON_SPLIT, y, 0) * Rot(0, 0, -CHEVRON_ANGLE) * bar)
        bars_r.append(Pos(CHEVRON_SPLIT, y, 0) * Rot(0, 0,  CHEVRON_ANGLE) * bar)
        y += step_y

    cut_l = Compound(bars_l) & (mask_prism & left_box)
    cut_r = Compound(bars_r) & (mask_prism & right_box)
    return base_fp - cut_l - cut_r


# ── Build, Verify & Export ─────────────────────────────────────────────────
def main():
    base_fp = build_base_faceplate()
    mask = build_texture_mask()

    all_builders = {
        "voronoi": build_voronoi,
        "hex":     build_hex,
        "tri":     build_tri,
        "chevron": build_chevron,
    }
    requested = sys.argv[1:] if len(sys.argv) > 1 else list(all_builders.keys())

    OUT.mkdir(exist_ok=True)
    variants = {}
    for name in requested:
        fn = all_builders[name]
        print(f"Building fp_tex_{name} (dense 45-deg V-grooves, {V_DEPTH:.2f} mm deep)...", flush=True)
        part = fn(base_fp, mask)
        part_print = Rot(180, 0, 0) * part
        solids = len(part_print.solids())
        print(
            f"  fp_tex_{name:8} valid={part_print.is_valid}  solids={solids}  "
            f"vol={part_print.volume/1000:.2f} cm^3  (removed {(base_fp.volume - part.volume):.1f} mm^3)",
            flush=True,
        )
        assert solids == 1 and part_print.is_valid, f"{name} invalid!"
        export_stl(part_print, str(OUT / f"fp_tex_{name}.stl"), tolerance=0.01, angular_tolerance=0.1)
        export_step(part_print, str(OUT / f"fp_tex_{name}.step"))
        variants[name] = part

    grid_positions = [
        ("voronoi", (-70,  36, 0)),
        ("hex",     ( 70,  36, 0)),
        ("tri",     (-70, -36, 0)),
        ("chevron", ( 70, -36, 0)),
    ]
    shown = [(n, p) for n, p in grid_positions if n in variants]
    try:
        from ocp_vscode import show
        show(
            *[Pos(*pos) * variants[name] for name, pos in shown],
            names=[f"fp_tex_{name}" for name, _ in shown],
        )
        print("Sent dense V-groove faceplates to OCP CAD Viewer.")
    except Exception as ex:
        print(f"(OCP CAD Viewer not open — skipped live preview: {ex})")


if __name__ == "__main__":
    main()
