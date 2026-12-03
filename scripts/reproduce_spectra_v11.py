#!/usr/bin/env python3
"""Rebuild phonon paths and native tetrahedron a2F from archived QE dynamical matrices.
Requires numpy, scipy, QE 7.5 q2r.x/matdyn.x in QE_BIN (or PATH).
No replicated broadening files: el_ph_nsigma is explicitly six.
"""
import os,json,re,shutil,subprocess,tempfile,hashlib
from pathlib import Path
import numpy as np
from scipy.integrate import cumulative_trapezoid
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data/raw_v11'
BIN=Path(os.environ['QE_BIN']) if 'QE_BIN' in os.environ else Path(shutil.which('q2r.x') or 'q2r.x').resolve().parent
NODES=np.array([[0,0,0],[.5,0,0],[1/3,1/3,0],[0,0,0],[0,0,.5],[.5,0,.5],[1/3,1/3,.5],[0,0,.5]])
LABELS=['Gamma','M','K','Gamma','A','L','H','A']
def run(exe,inp,wd,name):
 (wd/(name+'.in')).write_text(inp)
 cp=subprocess.run([str(BIN/exe)],input=inp,text=True,cwd=wd,capture_output=True,timeout=240)
 (wd/(name+'.out')).write_text(cp.stdout+'\n'+cp.stderr)
 if cp.returncode: raise RuntimeError(name+cp.stdout[-600:])
def numeric(p,mincols=2):
 a=[]
 for line in p.read_text().splitlines():
  try: row=[float(x) for x in line.split()]
  except ValueError: continue
  if len(row)>=mincols:a.append(row)
 return np.array(a)
def main():
 out={}
 for src in sorted(RAW.iterdir()):
  if not (src/'provenance.json').exists():continue
  meta=json.loads((src/'provenance.json').read_text()); pref=meta['prefix']; dlines=(src/(pref+'.dyn1')).read_text().splitlines(); hdr=dlines[2].split(); ntyp,nat=int(hdr[0]),int(hdr[1]); alat=float(hdr[3]); cell=np.array([[float(x) for x in l.split()] for l in dlines[4:7]])
  species=[re.search("'([^']+)'",l).group(1).strip() for l in dlines[7:7+ntyp]]
  els=[species[int(l.split()[1])-1] for l in dlines[7+ntyp:7+ntyp+nat]]
  path=np.vstack([np.linspace(a,b,25)[(0 if i==0 else 1):] for i,(a,b) in enumerate(zip(NODES[:-1],NODES[1:]))]); cart=path@np.linalg.inv(cell).T
  dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cart,axis=0),axis=1))]; ticks=dist[np.arange(8)*24]
  with tempfile.TemporaryDirectory() as td:
   wd=Path(td); shutil.copytree(src,wd,dirs_exist_ok=True)
   run('q2r.x',f"&input\n fildyn='{pref}.dyn', flfrc='force.fc', zasr='crystal', la2F=.true., el_ph_nsigma=6\n/\n",wd,'q2r')
   run('matdyn.x',"&input\n flfrc='force.fc', flfrq='path.freq', asr='crystal', q_in_cryst_coord=.true.\n/\n"+str(len(path))+'\n'+'\n'.join(' '.join(map(str,q)) for q in path)+'\n',wd,'path')
   run('matdyn.x',"&input\n flfrc='force.fc', flfrq='dos.freq', fldos='phonon.dos', asr='crystal', dos=.true., nk1=24,nk2=24,nk3=12,ndos=500,la2F=.true.,el_ph_nsigma=6\n/\n",wd,'dos')
   bands=numeric(wd/'path.freq.gp',nat*3+1)[:,1:]; ph=numeric(wd/'phonon.dos'); a2=numeric(wd/'a2F.dos3',nat*3+2); omega=a2[:,0]*109737.31568508; a2val=a2[:,1]; integrand=np.divide(2*a2val,omega,out=np.zeros_like(omega),where=omega>1e-6); cum=cumulative_trapezoid(integrand,omega,initial=0)
   native=float(re.search(r'lambda\s*=\s*([\d.Ee+-]+)',(wd/'a2F.dos3').read_text()).group(1))
   pd={el:ph[:,2:][:,[i for i,e in enumerate(els) if e==el]].sum(axis=1).tolist() for el in set(els)}
   out[src.name]=dict(source_run=meta['source_run'],atom_order=els,q_grid=list(map(int,(src/(pref+'.dyn0')).read_text().splitlines()[0].split())),tick_positions=ticks.tolist(),tick_labels=LABELS,q_distance=dist.tolist(),q_crystal=path.tolist(),bands_cm1=bands.tolist(),phdos_omega_cm1=ph[:,0].tolist(),phdos_total=ph[:,1].tolist(),phdos_by_element=pd,omega_cm1=omega.tolist(),a2F=a2val.tolist(),cumulative_lambda=cum.tolist(),native_lambda=native,trapz_lambda=float(cum[-1]),min_path_cm1=float(bands.min()),sigma_Ry=.015)
   # Preserve raw postprocessing files, without absolute machine paths.
   dest=ROOT/'data/processed_v11'/src.name; dest.mkdir(parents=True,exist_ok=True)
   for n in ['q2r.in','q2r.out','path.in','path.out','path.freq','path.freq.gp','dos.in','dos.out','phonon.dos','a2F.dos3']:shutil.copy2(wd/n,dest/n)
   print(src.name,'min_path',bands.min(),'lambda',native,'trapz',cum[-1],flush=True)
 (ROOT/'data/phonon_spectra_v11.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
