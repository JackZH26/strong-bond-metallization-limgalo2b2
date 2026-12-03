#!/usr/bin/env python3
"""Build an offline, coordinate-exact SVG crystal viewer and its geometry record.

The rendering uses shaded spheres, segmented rods and transparent coordination
polyhedra. No generated imagery or fitted atomic positions are used.
"""
from pathlib import Path
import hashlib
import itertools
import json
import numpy as np
from ase.io import read
from scipy.spatial import ConvexHull

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'visualizations/crystal_v11'
SOURCE = ROOT / 'structures/LiMgAlO2B2_S2_P3m1_PBE_SSSP.cif'


def build():
    at = read(SOURCE)
    cell = at.cell.array
    raw = at.get_scaled_positions()
    shifted = raw.copy()
    shifted[:, 2] = (shifted[:, 2] + .2) % 1
    syms = at.get_chemical_symbols()
    coords = json.loads((ROOT / 'data/crystal_coordinates_v11.json').read_text())['PBE_SSSP']
    atoms = [dict(id=i, element=el, fractional=raw[i].tolist(),
                  display_fractional=shifted[i].tolist(), wyckoff=coords['atoms'][i]['wyckoff'])
             for i, el in enumerate(syms)]
    for i, a in enumerate(atoms):
        a['neighbors'] = []
        for j, b in enumerate(atoms):
            for shift in itertools.product(range(-1, 2), repeat=3):
                dv = (raw[j] + shift - raw[i]) @ cell
                dist = float(np.linalg.norm(dv))
                if .1 < dist < 2.65:
                    a['neighbors'].append(dict(atom=j, element=b['element'], shift=list(shift), distance_ang=dist))
        a['neighbors'].sort(key=lambda b: b['distance_ang'])
    ao = [b['distance_ang'] for b in atoms[0]['neighbors'] if b['element'] == 'O']
    bb = [b['distance_ang'] for b in atoms[4]['neighbors'] if b['element'] == 'B']
    assert len(ao) == 6 and len(bb) == 3
    assert np.ptp(bb) < 1e-7
    scenes = {}
    for n in (1, 2, 3):
        instances = {}

        def add(i, shift):
            key = (i, *shift)
            if key not in instances:
                fr = shifted[i] + np.array(shift)
                instances[key] = dict(id=len(instances), base=i, element=syms[i],
                                      fractional=fr.tolist(), xyz=(fr @ cell).tolist(), shift=list(shift))
            return instances[key]['id']

        core = [(i, (ix, iy, 0)) for ix, iy in itertools.product(range(n), repeat=2) for i in range(7)]
        for i, s in core:
            add(i, s)
        polys = []
        # Complete the actual nearest-neighbor AlO6 and B honeycomb at boundaries.
        for i, s in core:
            if syms[i] not in ('Al', 'B'):
                continue
            p = shifted[i] + np.array(s)
            neighbors = []
            for j, el in enumerate(syms):
                if (syms[i] == 'Al' and el != 'O') or (syms[i] == 'B' and el != 'B'):
                    continue
                cutoff = 2.15 if syms[i] == 'Al' else 1.80
                for ds in itertools.product(range(-1, 2), repeat=2):
                    shift = (s[0] + ds[0], s[1] + ds[1], 0)
                    d = np.linalg.norm((shifted[j] + shift - p) @ cell)
                    if .1 < d < cutoff:
                        neighbors.append(add(j, shift))
            if syms[i] == 'Al':
                assert len(neighbors) == 6
                by_id = {a['id']: a for a in instances.values()}
                points = np.array([by_id[k]['xyz'] for k in neighbors])
                faces = [[neighbors[int(j)] for j in face] for face in ConvexHull(points).simplices]
                polys.append(dict(center=add(i, s), vertices=neighbors, faces=faces))
        aa = sorted(instances.values(), key=lambda a: a['id'])
        bonds = []
        for i, a in enumerate(aa):
            for b in aa[i+1:]:
                d = float(np.linalg.norm(np.array(a['xyz']) - b['xyz']))
                pair = sorted([a['element'], b['element']])
                if (pair == ['B', 'B'] and .1 < d < 1.8) or (pair == ['Al', 'O'] and .1 < d < 2.15):
                    bonds.append(dict(i=a['id'], j=b['id'], distance_ang=d))
        scenes[str(n)] = dict(atoms=aa, bonds=bonds, polyhedra=polys, repeats=[n, n, 1])
    data = dict(formula='LiMgAlO2B2-S2', space_group='P3m1', space_group_number=156,
                source=str(SOURCE.relative_to(ROOT)), source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                cell_ang=cell.tolist(), a_ang=float(at.cell.lengths()[0]), c_ang=float(at.cell.lengths()[2]),
                origin_shift_fractional=[0, 0, .2], atoms=atoms, scenes=scenes,
                bond_lengths_ang=dict(B_B=float(np.mean(bb)), Al_O_short=min(ao), Al_O_long=max(ao)),
                interpretation='Radii are illustrative. Rods show selected B-B and Al-O nearest neighbors, not bond orders. +c is the symmetry-allowed polar axis, not a measured polarization. Display z = (archived z + 0.20) mod 1. Periodic images complete boundary coordination.')
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'geometry.json').write_text(json.dumps(data, indent=2) + '\n')
    html = (ROOT / 'scripts/crystal_viewer_v11.html').read_text()
    js = (ROOT / 'scripts/crystal_renderer_v11.js').read_text()
    html = html.replace('/*__GEOMETRY__*/', 'const CRYSTAL_DATA = ' + json.dumps(data) + ';')
    html = html.replace('/*__RENDERER__*/', js)
    (OUT / 'LiMgAlO2B2_S2.html').write_text(html)
    print(json.dumps({'atoms_per_primitive_cell': len(at), 'Al_O_coordination': len(ao),
                      'B_B_coordination': len(bb), 'bond_lengths_ang': data['bond_lengths_ang'],
                      'viewer': str((OUT / 'LiMgAlO2B2_S2.html').relative_to(ROOT))}, indent=2))


if __name__ == '__main__':
    build()
