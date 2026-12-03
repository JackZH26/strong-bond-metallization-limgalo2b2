#!/usr/bin/env python3
"""Publish the browser-rendered Fermi figure with vector labels and 600 dpi scenes."""
from pathlib import Path
import hashlib
import json
import shutil
import xml.etree.ElementTree as ET
import cairosvg
from PIL import Image
from export_crystal_figure_v11 import PDF15Surface

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'figures/v11'
V = ROOT/'visualizations/fermi_v11'


def publish():
    source = V/'paper_figure.svg'
    data = json.loads((V/'meshes.json').read_text())
    for system in data['systems']:
        assert hashlib.sha256((ROOT/system['source']).read_bytes()).hexdigest() == system['source_sha256']
    svg = ET.parse(source).getroot()
    assert len(svg.findall('{http://www.w3.org/2000/svg}image')) == 6
    assert len(svg.findall('{http://www.w3.org/2000/svg}text')) >= 18
    shutil.copy2(source, OUT/'Fig4_fermi_surfaces.svg')
    PDF15Surface.convert(url=str(source), write_to=str(OUT/'Fig4_fermi_surfaces.pdf'))
    cairosvg.svg2png(url=str(source), write_to=str(OUT/'Fig4_fermi_surfaces.png'), output_width=round(180/25.4*600))
    with Image.open(OUT/'Fig4_fermi_surfaces.png') as image:
        image.save(OUT/'Fig4_fermi_surfaces.png', dpi=(600, 600))
    sources = [ROOT/s['source'] for s in data['systems']] + [
        V/'baseline_geometry.json', V/'geometry_verification.json', V/'meshes.json', V/'rendering.json', source,
        ROOT/'scripts/fermi_surface_mesh_v11.py', ROOT/'scripts/fermi_renderer_v11.js', ROOT/'scripts/build_fermi_viewer_v11.py']
    return dict(sources=[{'file':str(p.relative_to(ROOT)), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources],
                width_mm=180, formats=['PDF (600 dpi WebGL surfaces; vector labels)', 'SVG (embedded surface PNGs; vector labels)', 'PNG 600 dpi'],
                rendering=json.loads((V/'rendering.json').read_text()), geometry_unchanged=True)


if __name__ == '__main__':
    entry = publish()
    path = OUT/'manifest.json'
    manifest = json.loads(path.read_text())
    manifest['Fig4_fermi_surfaces'] = entry
    path.write_text(json.dumps(manifest,indent=2)+'\n')
    print('Published shaded Fermi surfaces as PDF, SVG and 600 dpi PNG.')
