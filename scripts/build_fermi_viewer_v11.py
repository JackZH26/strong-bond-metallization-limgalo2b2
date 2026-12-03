#!/usr/bin/env python3
"""Build the offline WebGL viewer from the frozen, unchanged Fermi surfaces."""
from pathlib import Path
import base64
import hashlib
import json
import numpy as np
from fermi_surface_mesh_v11 import extract, lighting_normals, ROOT, TAGS, HEX, GVEC

OUT = ROOT/'visualizations/fermi_v11'


def encoded(a, dtype):
    return base64.b64encode(np.asarray(a, dtype=dtype).tobytes()).decode('ascii')


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    baseline = json.loads((OUT/'baseline_geometry.json').read_text())
    data = dict(units='2pi/a', level_eV=0, display_mesh=[72, 72, 40],
                hex_vertices=HEX.tolist(), panels=[], systems=[])
    report = dict(baseline_figure_script_sha256=baseline['figure_script_sha256'],
                  geometry_unchanged=True, mesh_vertex_smoothing=False,
                  normals_only_interpolated_for_lighting=True, panels=[])
    for j, tag in enumerate(TAGS):
        x = extract(tag)
        system = {k: x[k] for k in ('tag', 'source', 'source_sha256', 'mesh', 'ratio', 'cell_ang')}
        data['systems'].append(system)
        for i, s in enumerate(x['surfaces']):
            key = f'{tag}/band_{s["band"]}'
            assert s['polygon_sha256'] == baseline['panels'][key]['polygon_sha256'], key
            t = s['triangles']
            p = t.reshape(-1, 3)
            norms = lighting_normals(t)
            assert np.isfinite(p).all() and np.isfinite(norms).all()
            assert np.max(p[:, :2] @ np.vstack([GVEC, -GVEC]).T - 2/3) < 1e-8
            assert np.max(np.abs(p[:, 2])) <= x['ratio']/2 + 1e-7
            area = np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1).sum()/2
            assert abs(area - baseline['panels'][key]['surface_area']) < 1e-12
            entry = dict(id=key, tag=tag, band=s['band'], panel=chr(97+j*3+i),
                         color=['#E69F00', '#0072B2', '#009E73'][i], ratio=x['ratio'],
                         original_mesh=x['mesh'], triangles=len(t), polygon_sha256=s['polygon_sha256'],
                         position_encoding='base64 little-endian float64 xyz triangle list',
                         positions_f64=encoded(p, '<f8'), normals_f32=encoded(norms, '<f4'))
            data['panels'].append(entry)
            report['panels'].append(dict(id=key, original_polygon_sha256=s['polygon_sha256'],
                triangles=len(t), surface_area=float(area), source_sha256=x['source_sha256'],
                max_gpu_float32_roundoff=float(np.max(np.abs(p-p.astype('f4').astype('f8'))))))
    (OUT/'meshes.json').write_text(json.dumps(data, separators=(',', ':'))+'\n')
    (OUT/'geometry_verification.json').write_text(json.dumps(report, indent=2)+'\n')
    html = (ROOT/'scripts/fermi_viewer_v11.html').read_text()
    html = html.replace('/*__FERMI_DATA__*/', 'const FERMI_DATA = '+json.dumps(data, separators=(',', ':'))+';')
    html = html.replace('/*__FERMI_RENDERER__*/', (ROOT/'scripts/fermi_renderer_v11.js').read_text())
    (OUT/'Fermi_surfaces_v11.html').write_text(html)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    build()
