> Current revision: see [v1.1 sources and build instructions](README_v11.md). The following describes the preserved v1.0 package, whose scientific interpretation is partly superseded.

# Scientific Reports LaTeX Submission Package (v1.0)

This directory contains the complete, submission-ready LaTeX source tree and vector PDF figures formatted to ***Scientific Reports*** (Nature Portfolio) submission guidelines using the official Overleaf class (`wlscirep.cls`, single-column, Times/Helvetica typography, `naturemag-doi.bst` numbered superscript citations).

## Directory Contents

- `main.tex` — Editable main manuscript source using BibTeX (`references.bib`).
- `references.bib` — 20 Crossref-verified references with DOIs.
- `main.bbl` — Compiled BibTeX output (required by *Scientific Reports* Editorial Manager).
- `main_submission.tex` — Standalone Editorial Manager submission file with `main.bbl` inlined (requires no `.bib` file during journal compilation).
- `supplementary.tex` — Standalone Supplementary Information source (Supplementary Notes S1–S4, Supplementary Tables S1–S5), compiled to `../supplementary_v1_scientific_reports.pdf`.
- `wlscirep.cls`, `naturemag-doi.bst`, `jabbrv.sty`, `jabbrv-ltwa-all.ldf`, `jabbrv-ltwa-en.ldf` — Official *Scientific Reports* Overleaf template class and bibliography style files.
- `figures/Fig1_paradigm_and_workflow.pdf` … `figures/Fig6_experimental_anti_mgb2_fingerprints.pdf` — Exact-bounding-box vector PDF figures converted directly from `../../figures/Fig*.svg`.

## Compiled PDFs

- **Main Manuscript PDF (13 pages):** [`../manuscript_v1_scientific_reports.pdf`](../manuscript_v1_scientific_reports.pdf)
- **Supplementary Information PDF (4 pages, separate file per journal guidelines):** [`../supplementary_v1_scientific_reports.pdf`](../supplementary_v1_scientific_reports.pdf)

## Rebuilding Locally

Using [Tectonic](https://tectonic-typesetting.github.io/):

```bash
tectonic --keep-intermediates main.tex
tectonic supplementary.tex
```

Using standard TeX Live / Overleaf (`pdflatex` + `bibtex`):

```bash
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
pdflatex supplementary.tex && pdflatex supplementary.tex
```

## Journal Submission Checklist (*Scientific Reports*)

1. Upload `main_submission.tex` (or `main.tex` + `main.bbl`), `wlscirep.cls`, `jabbrv.sty`, `jabbrv-ltwa-all.ldf`, `jabbrv-ltwa-en.ldf`, and the six individual vector figure files `figures/Fig1..6.pdf` as the main manuscript LaTeX bundle.
2. Upload `../supplementary_v1_scientific_reports.pdf` separately under **Supplementary Information** (includes full manuscript title and author block on page 1).
3. All data and code availability links point to the permanent Zenodo archive (`https://doi.org/10.5281/zenodo.24770794`; concept DOI `https://doi.org/10.5281/zenodo.24770793`).
