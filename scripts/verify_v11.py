"""Scientific invariants and source integrity for the v1.1 figure package."""
from pathlib import Path
import hashlib,json,re
import xml.etree.ElementTree as ET
import numpy as np
from scipy.integrate import trapezoid
from reproduce_pairing_v11 import matrix
from reproduce_hull_v11 import main as hull_check
ROOT=Path(__file__).resolve().parents[1]
def load(n):return json.loads((ROOT/'data'/f'{n}.json').read_text())
def main():
 e=load('electronic_spectra_v11')
 for tag,d in e.items():
  a=np.load(ROOT/'data'/f'{tag}_full_kmesh_v11.npz')
  assert np.isfinite(a['eigenvalues_eV']).all()
  assert np.prod(a['mesh'])==d['n_full_kpoints']
  assert len(d['bands_eV'][0])==169
  assert d['symmetry_reconstruction_max_difference_eV']<1e-3
  fs=sum(d['projected_EF'].values());assert abs(fs*np.asarray(d['B_pxpy_fraction_of_projected_DOS'])-d['projected_EF']['B px+py'])<1e-10
  assert 0<d['B_pxpy_fraction_of_total_DOS']<1
 p=load('pairing_v11');s=load('phonon_spectra_v11')
 for tag,d in s.items():
  assert np.asarray(d['bands_cm1']).shape[0]==169
  w=np.array(d['omega_cm1']);f=np.array(d['a2F']);integrand=np.divide(2*f,w,out=np.zeros_like(w),where=w>1e-6)
  assert abs(trapezoid(integrand,w)-d['native_lambda'])<.01
  assert abs(d['trapz_lambda']-d['cumulative_lambda'][-1])<1e-10
  if tag!='li2_pbe_q331':assert d['min_path_cm1']>-.5
 base=p['systems']['limg_pbe_q332']['by_sigma']['0.015']
 assert abs(base['Tc_K']['0.10']-42.305147)<1e-5
 assert abs(p['two_band_sensitivity']['assumed_f_sigma']-0.4185)<1e-4
 for r in [1,1.2,2.72,5]:
  for t in np.linspace(0,1,21):
   for f in [.1,.4185,.5588,.5796,.95]:
    a,eff=matrix(base['lambda_BZ'],f,r,t)
    assert np.min(a)>-1e-12
    assert abs(f*a[0].sum()+(1-f)*a[1].sum()-base['lambda_BZ'])<1e-12
    if r==1:assert abs(eff-base['lambda_BZ'])<1e-12
 # Do not silently discard low positive physical modes in the stable reference sums.
 for tag,d in p['systems'].items():
  if tag=='li2_pbe_q331':continue
  for q in d['modes']:
   v=q['frequencies_cm1'][3:] if q['iq']==1 else q['frequencies_cm1']
   assert min(v)>10
 hull_check()
 h=load('hull_reference_v11');assert len(h['pool'])==38
 assert sum(set(x['composition'])<=set(['Li','Mg','Al','O','B']) for x in h['pool'])==27
 vals={}
 for label in ['ordered','mixed']:
  root=ET.parse(ROOT/'data/hull_controls_raw_v11'/label/'scf.xml').getroot();bs=root.find('.//band_structure');ef=float(bs.findtext('fermi_energy'))*27.211386245988;sw=tot=0
  for k in bs.findall('ks_energies'):
   wt=float(k.find('k_point').attrib['weight']);en=np.array(k.findtext('eigenvalues').split(),float)*27.211386245988;x=np.clip((en-ef)/(2*.015*13.605693),-40,40)
   tot+=wt*np.sum(1/(4*.015*13.605693*np.cosh(x)**2));sw+=wt
  vals[label]=round(tot/sw,4)/2
 assert abs(vals['mixed']/vals['ordered']-h['mix50']['matched_DOS_ratio'])<1e-7
 manifest=json.loads((ROOT/'figures/v11/manifest.json').read_text());assert len(manifest)==18
 for name,d in manifest.items():
  for ext in ['pdf','svg','png']:assert (ROOT/'figures/v11'/f'{name}.{ext}').stat().st_size>1000
  for src in d['sources']:assert hashlib.sha256((ROOT/src['file']).read_bytes()).hexdigest()==src['sha256'],(name,src['file'])
 for fn,rec in load('public_provenance_v11')['files'].items():assert hashlib.sha256((ROOT/fn).read_bytes()).hexdigest()==rec['distributed_sha256']
 for f in (ROOT/'manuscript/latex/tables_v11').glob('*.tex'):
  raw=f.read_bytes();assert b'\t' not in raw and b'\r' not in raw,f
 k=load('kohn_anomaly_and_defects_v11')
 assert len(k['gamma_eigenvector_matched_modes'])==18
 assert min(m['subspace_overlap'] for m in k['gamma_eigenvector_matched_modes'])>0.99
 assert abs(k['polar_C3v_band_topology']['band12_Gamma_to_A_dispersion_eV']-0.7536)<1e-3
 assert k['q_star_phase_space_sigma0015']['stars']['iq3']['sum_lambda_q']==0.0
 assert k['q_star_phase_space_sigma0015']['stars']['iq4']['sum_lambda_q']==0.0
 print('PASS: meshes, spectral integrals, pairing conservation, Kohn/C3v/defect provenance, LP hull, matched DOS, figure sources and table encoding.')
if __name__=='__main__':main()
