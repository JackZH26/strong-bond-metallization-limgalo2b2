# Interactive Fermi surfaces

**[Open the six-panel 3D comparison](https://jackzh26.github.io/strong-bond-metallization-limgalo2b2/fermi/)** or download `Fermi_surfaces_v11.html` and open it locally. The HTML is self-contained; WebGL and a modern browser are required, with no CDN, external JavaScript or telemetry.

The light-background view supports linked or independent rotation, top and side views, keyboard arrow rotation, wheel/pinch zoom, zone and axis toggles, the actual triangle-mesh overlay, automatic rotation, a dark theme and publication export. The model's 13 controls remain available on GitHub Pages. All six panels share the same camera in linked mode.

## Scientific preservation

- The candidate uses the archived `18 x 18 x 8` eigenvalue mesh and energy-ordered bands 12, 13 and 14. MgB2 uses `24 x 24 x 16` and bands 3, 4 and 5.
- The original `72 x 72 x 40` display sampling, periodic trilinear interpolation, marching-cubes level `E - EF = 0` and hexagonal-zone clipping are unchanged. This is display sampling, not a new DFT convergence calculation.
- `baseline_geometry.json` records the independently evaluated original figure polygons before its renderer was replaced. `build_fermi_viewer_v11.py` requires every reconstructed polygon hash and total surface area to match that baseline.
- `meshes.json` stores the triangle positions as little-endian float64, base64 encoded. Planar clipped polygons are triangulated without changing their boundaries or area. The GPU conversion to float32 has maximum roundoff below `3e-8` in reciprocal units; see `geometry_verification.json`.
- No vertex smoothing, mesh simplification, artificial caps or fitted cylinders are used. Averaging vertex normals changes lighting only. Thin zone rods have centerlines at the exact zone edges and provide readable enclosure strokes at high resolution.
- Orthographic projection uses equal scales on the Cartesian reciprocal axes. The true `a/c` height is retained. This avoids visual stretching along the stacking direction.
- The amber (`#E69F00`), blue (`#0072B2`) and teal (`#009E73`) palette identifies band indices within each material. Colors and highlights do not encode orbital purity, superconducting gaps or a scalar observable.

## Publication figure

The shared camera is azimuth -35 degrees, elevation 28 degrees. Views at (-58,22), (-35,28) and (-45,18) were compared. The selected view shows the hexagonal zone and boundary sheets without obscuring the MgB2 connections.

`paper_figure.svg` contains six 600 dpi WebGL images with vector panel labels, band labels and annotations. The PDF preserves these vector labels and the embedded high-resolution surface images; it is not a pure-vector surface drawing. The exported PNG is 4252 pixels wide at the intended 180 mm figure width. These outputs replace `figures/v11/Fig4_fermi_surfaces.*`.

## Rebuild

```bash
python scripts/build_fermi_viewer_v11.py
python scripts/serve_fermi_preview.py
```

Open the printed local URL and use **Paper figure**, **Export figure SVG** or **Export figure PNG**. Exporting captures the current shared camera and a fixed publication zoom. To update the checked-in figure, save the exported SVG as `visualizations/fermi_v11/paper_figure.svg` and record the camera in `rendering.json`, then run:

```bash
python scripts/export_fermi_figure_v11.py
python scripts/publish_crystal_site.py
```

The optional local `/export-paper` POST endpoint accepts the SVG and camera record from the same local page. It is bound to loopback, not part of the published site. NumPy, SciPy and scikit-image are used for geometry; CairoSVG and Cairo convert the publication SVG. No JavaScript package installation is needed.

The standard figure script reuses this checked publication SVG, so a routine rebuild cannot restore the former flat rendering. Figure provenance and rendering settings are recorded in `figures/v11/manifest.json`.
