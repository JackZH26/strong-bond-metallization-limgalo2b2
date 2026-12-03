#!/usr/bin/env python3
"""Convert the reproducible browser SVG to publication PDF and PNG (CairoSVG)."""
from pathlib import Path
import hashlib
import json
import shutil
import cairosvg
import cairocffi as cairo
from cairosvg.surface import PDFSurface

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'figures/v11'
V=ROOT/'visualizations/crystal_v11'


class PDF15Surface(PDFSurface):
    """Keep the vector figure compatible with the manuscript's PDF 1.5 output."""
    def _create_surface(self, width, height):
        surface, width, height = super()._create_surface(width, height)
        surface.restrict_to_version(cairo.PDF_VERSION_1_5)
        return surface, width, height


def publish():
    source=V/'paper_figure.svg'
    g=json.loads((V/'geometry.json').read_text())
    assert hashlib.sha256((ROOT/g['source']).read_bytes()).hexdigest()==g['source_sha256']
    OUT.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,OUT/'Fig2_structure.svg')
    PDF15Surface.convert(url=str(source),write_to=str(OUT/'Fig2_structure.pdf'))
    cairosvg.svg2png(url=str(source),write_to=str(OUT/'Fig2_structure.png'),output_width=round(180/25.4*450))
    sources=[ROOT/g['source'],V/'geometry.json',V/'paper_figure.svg',ROOT/'scripts/crystal_renderer_v11.js',ROOT/'scripts/build_crystal_viewer_v11.py']
    entry={'sources':[{'file':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources],
           'width_mm':180,'formats':['PDF (vector shading and text)','SVG','PNG 450 dpi'],
           'camera':{'projection':'orthographic','azimuth_deg':-35,'elevation_deg':16},
           'display_origin_shift_fractional':[0,0,.2],'periodic_view':[2,2,1]}
    return entry


if __name__=='__main__':
    entry=publish()
    p=OUT/'manifest.json'
    manifest=json.loads(p.read_text()) if p.exists() else {}
    manifest['Fig2_structure']=entry
    p.write_text(json.dumps(manifest,indent=2)+'\n')
    print('Exported Fig2_structure.pdf / .svg / .png; updated source manifest.')
