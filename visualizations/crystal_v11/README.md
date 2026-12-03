# Coordinate-exact 3D crystal view

**[Open the interactive model online](https://jackzh26.github.io/strong-bond-metallization-limgalo2b2/)**. The GitHub Pages version is a byte-identical copy of the offline HTML, including all view, rotation, coordination, labeling, theme and export controls. The repository README links to it because GitHub's README renderer does not run interactive scripts.

Download `LiMgAlO2B2_S2.html` and open it in a browser. It is self-contained and works offline, with no external scripts, fonts, telemetry or network requests. The light background is the default. Dragging rotates the structure; scrolling or pinching changes the scale. Selecting an atom reveals its archived fractional coordinates, Wyckoff site and periodic neighbor distances. Controls toggle the one-cell / 2x2x1 view, AlO6 polyhedra, cell boundaries and atom labels. The publication view and the interactive view use the same renderer.

## Scientific conventions

- The sole structural source is `structures/LiMgAlO2B2_S2_P3m1_PBE_SSSP.cif`, with its SHA-256 recorded in `geometry.json`.
- Seven atoms form the primitive cell. The publication view repeats it 2x2x1 and includes neighboring images to complete the Al coordination and boron network. Images are not additional independent sites.
- A display-only origin translation uses `z_display = (z_CIF + 0.20) mod 1`. This keeps the AlO6 unit away from the vertical cell boundary. The archived coordinates and all bond lengths are unchanged.
- Each Al has six oxygen neighbors: three at 1.902613 A and three at 2.085649 A. Each B has three B neighbors at 1.722377 A. Polyhedra are convex hulls of the actual six O positions, not copied tetrahedra from another compound.
- Only B-B and Al-O nearest-neighbor links are drawn. Radii are illustrative and rod widths do not encode bond order. Omitted Li/Mg contacts do not imply absence of interactions.
- The c axis is a symmetry-allowed polar axis. No numerical polarization, ferroelectricity or switchability is implied.
- Four orthographic camera candidates were visually compared: azimuth/elevation (-35,16), (-56,13), (-56,24) and (-75,18) degrees. The chosen (-35,16) view balances layer separation with visibility of the six-oxygen coordination. The boron top view and reciprocal-space panel are independently oriented for clarity.

## Rebuild

```bash
python scripts/build_crystal_viewer_v11.py
node scripts/render_crystal_v11.cjs
python scripts/export_crystal_figure_v11.py
python scripts/publish_crystal_site.py
```

The first step requires ASE, NumPy and SciPy. The renderer uses only Node.js built-ins; it has no DOM dependencies. The final step requires CairoSVG and Cairo. Alternatively, open the HTML and use **Paper figure > Download paper SVG** to save the same `paper_figure.svg` before the final conversion step.

`paper_figure.svg` is the selected publication snapshot. Its PDF retains vector shading and text; its PNG is exported at 450 dpi and 180 mm width. The main figure-generation script reuses this checked-in SVG so a routine figure run cannot silently restore the former scatter-point sketch. Sources and camera parameters are recorded in `figures/v11/manifest.json`.

## GitHub Pages

Pages publishes the `main` branch's `/docs` folder. After updating the viewer, run `python scripts/publish_crystal_site.py` and commit the updated `docs/index.html` with its source. The empty `docs/.nojekyll` file keeps the page a plain static HTML asset. No external runtime, iframe host or rendering service is needed. `preview.png` is a browser screenshot for the README; clicking it opens the live controls.
