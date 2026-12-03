#!/usr/bin/env python3
"""Local-only preview and optional browser-rendered publication SVG capture.

Run this script, open http://127.0.0.1:8768/visualizations/fermi_v11/Fermi_surfaces_v11.html,
and use the viewer's export controls. The /export-paper endpoint is reserved for
reproducible local rendering; it accepts only the figure SVG and camera metadata.
"""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'visualizations/fermi_v11'


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_POST(self):
        if self.path != '/export-paper' or self.headers.get('Origin') != 'http://127.0.0.1:8768':
            self.send_error(403)
            return
        length = int(self.headers.get('Content-Length', '0'))
        if not 0 < length < 40_000_000:
            self.send_error(413)
            return
        try:
            payload = json.loads(self.rfile.read(length))
            svg = payload['svg']
            assert ET.fromstring(svg).tag == '{http://www.w3.org/2000/svg}svg'
            camera = payload['camera']
            assert set(camera) == {'az', 'el', 'zoom'}
            (OUT/'paper_figure.svg').write_text(svg)
            (OUT/'rendering.json').write_text(json.dumps({
                'projection': 'orthographic; equal Cartesian axis scales',
                'camera': camera, 'surface_image_dpi': 600,
                'vector_labels': True, 'vertex_smoothing': False,
                'palette': ['#E69F00', '#0072B2', '#009E73'],
                'lighting': 'two-sided interpolated normals; color is categorical'
            }, indent=2)+'\n')
        except (AssertionError, KeyError, ValueError, ET.ParseError) as e:
            self.send_error(400, str(e))
            return
        result = json.dumps({'saved': 'visualizations/fermi_v11/paper_figure.svg', 'bytes': len(svg.encode())}).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(result)))
        self.end_headers()
        self.wfile.write(result)


if __name__ == '__main__':
    print('Fermi-surface preview: http://127.0.0.1:8768/visualizations/fermi_v11/Fermi_surfaces_v11.html', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8768), Handler).serve_forever()
