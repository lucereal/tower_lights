# CAD workspace

A Python CAD toolchain that feeds Fusion 360 through STEP files. Scripts build the parts, check them, and export them. Anything done by hand still happens in Fusion.

## Starting a new project from this template

Copy this folder, but leave out `.venv`, because a venv only works at the path where it was created. Then build a fresh one in the new folder:

```sh
C:/Python313/python.exe -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe smoke_test.py
```

## Libraries (pinned in requirements.txt)

| package     | version | role |
|-------------|---------|------|
| build123d   | 0.13.0  | parametric modeling, STEP/STL export |
| trimesh     | 5.2.0   | mesh inspection: volume, bbox, watertight, interference |
| manifold3d  | 3.5.4   | fast, robust mesh booleans (backs trimesh) |
| ocp-vscode  | 4.2.0   | live preview in VS Code (optional) |

## Tools

```sh
.venv/Scripts/python.exe smoke_test.py              # verify the toolchain
.venv/Scripts/python.exe inspect_step.py f.step     # bbox, volume, faces, round features
.venv/Scripts/python.exe inspect_mesh.py out/x.stl  # inspect a mesh
.venv/Scripts/python.exe inspect_mesh.py a.stl b.stl  # interference check
```

Part scripts go in `parts/`. Exports go in `out/`: `.step` for Fusion and `.stl` for slicing and checks.

## Conventions

- Millimeters everywhere. Use `IN = 25.4` for stock measured in inches.
- Z is up, and the origin sits on the floor at the center of the part's footprint.
- Put the parameters in one block at the top of each script. Don't hardcode values below it.
- Every generator prints its own checks: overlaps, watertightness, volume and bbox.
- When rebuilding a Fusion part, read the cylinder axes rather than the face centroids (`inspect_step.py` does this). Then diff the rebuild against the original in both directions.
