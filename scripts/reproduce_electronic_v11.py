"""Export true QE band/Lowdin-PDOS evidence and symmetry-unfolded eigenvalue meshes."""
from pathlib import Path
import json,re,shutil,sys,hashlib
import xml.etree.ElementTree as ET
import numpy as np
import spglib
from ase.io import read
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'data'
HA=27.211386245988
def xml(p):
 root=ET.parse(p).getroot()
 for e in root.iter():e.tag=e.tag.split('}')[-1]
 o=root.find('output'); bs=o.find('band_structure'); ks=bs.findall('ks_energies'); at=o.find('atomic_structure')
 return dict(ef=float(bs.findtext('fermi_energy') or 'nan')*HA,e=np.array([[float(x)*HA for x in k.findtext('eigenvalues').split()] for k in ks]),k=np.array([[float(x) for x in k.findtext('k_point').split()] for k in ks]),alat=float(at.attrib['alat'])*.529177210903,cell=np.array([[float(x) for x in at.findtext('cell/'+v).split()] for v in ['a1','a2','a3']])*.529177210903)
def main():
 out={}
 for p in sorted((DATA/'electronic_raw_v11').glob('*/path.json')):
  tag=p.parent.name; meta=json.loads(p.read_text()); src=p.parent
  x=xml(src/'scf.xml'); y=xml(src/'bands.xml'); pp=src
  at=read(src/'scf.in',format='espresso-in')
  pd={}; energies=None
  for f in pp.glob('pdos.pdos_atm*'):
   m=re.search(r'pdos_atm#\d+\((\w+)\)_wfc#\d+\((\w+)\)',f.name)
   if not m:continue
   el,orb=m.groups(); a=np.loadtxt(f); energies=a[:,0]-x['ef']
   contributions={el+' '+orb:a[:,1]}
   if el=='B' and orb=='p': contributions={'B px+py':a[:,3]+a[:,4], 'B pz':a[:,2]}
   for key,val in contributions.items():pd[key]=pd.get(key,np.zeros_like(val))+val
  total=np.loadtxt(pp/'pdos.pdos_tot'); # spin-degenerate total and projections, states/eV/cell
  fs={k:float(np.interp(0,energies,v)) for k,v in pd.items()}; ptotal=sum(fs.values())
  # Reconstruct full uniform mesh from actual symmetry and time reversal. Fail on missing or inconsistent entries.
  mesh=np.array(meta['mesh']); frac=x['k']@x['cell'].T/x['alat']; grid=np.full(tuple(mesh)+(x['e'].shape[1],),np.nan)
  sym=spglib.get_symmetry((at.cell.array,at.get_scaled_positions(),at.numbers),symprec=1e-5)
  max_disagreement=0.
  for f,e in zip(frac,x['e']):
   for rot in sym['rotations']:
    for s in [1,-1]:
     q=s*f@np.linalg.inv(rot); idx=tuple(np.rint(q*mesh).astype(int)%mesh)
     assert np.max(np.abs(q*mesh-np.rint(q*mesh)))<1e-5
     if np.isfinite(grid[idx]).all():max_disagreement=max(max_disagreement,float(np.max(np.abs(grid[idx]-e))))
     grid[idx]=e
  if np.isnan(grid).any():raise ValueError(f'{tag}: incomplete symmetry reconstruction')
  assert max_disagreement<1e-3
  np.savez_compressed(DATA/f'{tag}_full_kmesh_v11.npz',eigenvalues_eV=grid-x['ef'],mesh=mesh,cell_ang=at.cell.array)
  out[tag]=dict(meta,ef_eV=x['ef'],bands_eV=(y['e']-x['ef']).T.tolist(),energy_eV=energies.tolist(),pdos={k:v.tolist() for k,v in pd.items()},total_dos=total[:,1].tolist(),total_projected_dos=total[:,2].tolist(),pdos_units='states per eV per cell, both spins',pdos_gaussian_width_eV=.12,pdos_gaussian_convention='QE exp[-(E/width)^2]/(sqrt(pi)*width)',projected_EF=fs,B_pxpy_fraction_of_projected_DOS=fs.get('B px+py',0)/ptotal,B_pxpy_fraction_of_total_DOS=fs.get('B px+py',0)/float(np.interp(0,energies,total[:,1])),symmetry_reconstruction_max_difference_eV=max_disagreement,n_full_kpoints=int(np.prod(mesh)),cell_ang=at.cell.array.tolist())
  print(tag,'n_full',np.prod(mesh),'orbital_fraction',out[tag]['B_pxpy_fraction_of_projected_DOS'])
 (DATA/'electronic_spectra_v11.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
