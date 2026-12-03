# v1.1 LaTeX and figure package

This is a scientific review draft for Scientific Reports, with seven main figures and one main table (eight display items), plus eleven supplementary figures and eight supplementary tables. The original v1.0 files remain separate.

- `main_v11.tex` and `main_v11_body.tex`: editable manuscript.
- `references_v11.bib` and `main_v11.bbl`: bibliography source and compiled references, including Nagamatsu et al. (2001).
- `main_submission_v11.tex`: flattened source with compiled references inlined; it does not require BibTeX.
- `supplementary_v11.tex`: independently numbered supplement.
- `tables_v11/`: tables generated from numerical source data.
- `figures_v11/`: separate publication PDF figures copied from `../../figures/v11/`. Figure 2 uses shaded vector spheres, rods and transparent AlO6 polyhedra from the exact archived CIF; see the [interactive crystal model and rendering notes](../../visualizations/crystal_v11/README.md). Figure 4 combines 600 dpi WebGL surface images with vector labels, preserving the original clipped polygons; see the [interactive Fermi surfaces and geometry verification](../../visualizations/fermi_v11/README.md). Other plotted figures retain vector curves and text.

Compile from this directory:

```bash
tectonic --keep-intermediates main_v11.tex
tectonic supplementary_v11.tex
```

The existing `wlscirep.cls` and bibliography style are retained. A standard LaTeX/BibTeX workflow can also be used. After regenerating plots, copy the current figure PDFs into `figures_v11/` before compiling. The standalone submission source is generated only after the bibliography is compiled.

The main and supplementary PDFs are distributed one directory above this one. The reproducibility scripts and source hashes live at repository level. Scientific limitations and corrections are listed in `../FIGURE_AUDIT_v11.md`; successful compilation does not close the unresolved physical tests.
