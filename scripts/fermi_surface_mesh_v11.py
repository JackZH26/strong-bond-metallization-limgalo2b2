"""Unmodified v1.1 Fermi-surface sampling and first-zone clipping.

The original figure used these 72 x 72 x 40 display samples. This module
separates that numerical construction from lighting and camera presentation.
"""
from pathlib import Path
import hashlib
import numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes

ROOT = Path(__file__).resolve().parents[1]
TAGS = ('LiMgAlO2B2_S2', 'ref_MgB2')
HEX = np.array([[2/3, 0], [1/3, 1/np.sqrt(3)], [-1/3, 1/np.sqrt(3)],
                [-2/3, 0], [-1/3, -1/np.sqrt(3)], [1/3, -1/np.sqrt(3)]])
GVEC = np.array([[1, 1/np.sqrt(3)], [0, 2/np.sqrt(3)], [1, -1/np.sqrt(3)]])


def clip_hex(triangles, gvec):
    polys = []
    for tri in triangles:
        poly = list(tri)
        for g in list(gvec) + list(-gvec):
            if not poly:
                break
            limit = np.dot(g, g)/2
            out = []
            for u, v in zip(poly, [*poly[1:], poly[0]]):
                du = limit - np.dot(u[:2], g)
                dv = limit - np.dot(v[:2], g)
                if du >= -1e-10:
                    out.append(u)
                if (du >= 0) != (dv >= 0):
                    out.append(u + (v-u)*(du/(du-dv)))
            poly = out
        if len(poly) >= 3:
            polys.append(np.array(poly))
    return polys


def polygon_hash(polys):
    h = hashlib.sha256()
    for p in polys:
        h.update(np.asarray([len(p)], dtype='<i8').tobytes())
        h.update(np.asarray(p, dtype='<f8').tobytes())
    return h.hexdigest()


def extract(tag):
    path = ROOT/'data'/f'{tag}_full_kmesh_v11.npz'
    d = np.load(path)
    vals, cell, mesh = d['eigenvalues_eV'], d['cell_ang'], d['mesh']
    alat = cell[0, 0]
    ratio = alat/cell[2, 2]
    shape = (72, 72, 40)
    xx = np.linspace(-2/3, 2/3, shape[0])
    yy = np.linspace(-1/np.sqrt(3), 1/np.sqrt(3), shape[1])
    zz = np.linspace(-ratio/2, ratio/2, shape[2])
    cart = np.stack(np.meshgrid(xx, yy, zz, indexing='ij'), axis=-1)
    fr = cart @ cell.T/alat
    coords = np.moveaxis((fr % 1)*mesh, -1, 0)
    cross = np.where((vals.min(axis=(0, 1, 2)) < 0) & (vals.max(axis=(0, 1, 2)) > 0))[0]
    assert len(cross) == 3
    surfaces = []
    for n in cross:
        v = map_coordinates(vals[:, :, :, n], coords, order=1, mode='grid-wrap')
        verts, faces, _, _ = marching_cubes(v, level=0,
            spacing=(xx[1]-xx[0], yy[1]-yy[0], zz[1]-zz[0]), allow_degenerate=False)
        verts += np.array([xx[0], yy[0], zz[0]])
        polys = clip_hex(verts[faces], GVEC)
        # A planar polygon fan changes neither the boundary nor surface area.
        triangles = np.array([np.array([p[0], p[i], p[i+1]])
                              for p in polys for i in range(1, len(p)-1)])
        surfaces.append(dict(band=int(n+1), polygons=polys, triangles=triangles,
                             polygon_sha256=polygon_hash(polys)))
    return dict(tag=tag, source=str(path.relative_to(ROOT)),
                source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                mesh=mesh.tolist(), ratio=float(ratio), cell_ang=cell.tolist(), surfaces=surfaces)


def lighting_normals(triangles):
    """Average face normals at shared positions, without moving any vertex."""
    p = triangles.reshape(-1, 3)
    face = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    _, inverse = np.unique(np.round(p, 9), axis=0, return_inverse=True)
    sums = np.zeros((inverse.max()+1, 3))
    np.add.at(sums, inverse, np.repeat(face, 3, axis=0))
    length = np.linalg.norm(sums, axis=1)
    sums /= np.where(length > 1e-25, length, 1)[:, None]
    return sums[inverse].astype('<f4')
