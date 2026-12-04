#!/usr/bin/env python3
"""Reproduce star-weighted phonon moments, Allen-Dynes and constrained two-band sensitivities.
The 2x2 kernel is a phenomenological sensitivity model, NOT an Eliashberg solver.
"""
from pathlib import Path
import json,re,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def ad(l,w,w2,mu):
 den=l-mu*(1+.62*l)
 if den<=0:return 0.
 f1=(1+(l/(2.46*(1+3.8*mu)))**1.5)**(1/3)
 r=w2/w; f2=1+(r-1)*l*l/(l*l+(1.82*(1+6.3*mu)*r)**2)
 return f1*f2*w/1.2*math.exp(-1.04*(1+l)/den)
def matrix(l,f,r,t):
 lp=l/(f*r+1-f); ls=r*lp; sp=t*min(ls,(1-f)/f*lp); ps=sp*f/(1-f)
 a=np.array([[ls-sp,sp],[ps,lp-ps]])
 assert np.min(a)>=-1e-12 and abs(f*a[0].sum()+(1-f)*a[1].sum()-l)<1e-12
 assert abs(f*a[0,1]-(1-f)*a[1,0])<1e-12
 return a,float(np.linalg.eigvals(a).real.max())
def main():
 systems={}
 for src in (ROOT/'data/raw_v11').iterdir():
  if not (src/'provenance.json').exists():continue
  p=json.loads((src/'provenance.json').read_text())['prefix']; nq=int((src/(p+'.dyn0')).read_text().splitlines()[1]); modes=[]; stars=[]
  for iq in range(1,nq+1):
   txt=(src/f'{p}.dyn{iq}').read_text(); stars.append(len(re.findall('Dynamical  Matrix in cartesian axes',txt)))
   if not stars[-1]:stars[-1]=len(re.findall(r'Dynamical\s+Matrix in cartesian axes',txt))
   blocks=re.split(r'freq\s*\(\s*\d+\)\s*=',txt.split('Diagonalizing the dynamical matrix')[-1])[1:]; freqs=[float(re.search(r'=\s*([-\d.]+)\s*\[cm-1\]',b).group(1)) for b in blocks]
   if iq==1 and (src/(p+'.asr_crystal.out')).exists():
    f=[float(x) for x in re.findall(r'=\s*([-\d.]+)\s*\[cm-1\]',(src/(p+'.asr_crystal.out')).read_text())]
    if len(f)==len(freqs):freqs=f
   et=(src/'elph_dir'/f'elph.inp_lambda.{iq}').read_text(); bysig={}
   for block in et.split('Gaussian Broadening:')[1:]:
    sig=float(block.split()[0]); bysig[f'{sig:.3f}']=[float(v) for v in re.findall(r'lambda\(\s*\d+\)\s*=\s*([-\d.Ee+]+)',block)]
   norms=[]
   for b in blocks:
    v=re.findall(r'\(\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\)',b); a=np.array(v,dtype=float); n=(a*a).sum(axis=1);norms.append((n/n.sum()).tolist())
   modes.append(dict(iq=iq,frequencies_cm1=freqs,lambdas=bysig,displacement_participation=norms))
  bysig={}
  for sig in modes[0]['lambdas']:
   c=[]; w=[]
   for q,st in zip(modes,stars):
    for nu,(freq,lam) in enumerate(zip(q['frequencies_cm1'],q['lambdas'][sig])):
     if (q['iq']==1 and nu<3) or freq<=10 or lam<=0:continue
     c.append(lam*st/sum(stars));w.append(freq*1.438776877)
   l=sum(c); wl=math.exp(sum(v*math.log(wi) for v,wi in zip(c,w))/l); w2=math.sqrt(sum(v*wi**2 for v,wi in zip(c,w))/l)
   bysig[sig]=dict(lambda_BZ=l,omega_log_K=wl,omega_2_K=w2,Tc_K={f'{mu:.2f}':ad(l,wl,w2,mu) for mu in np.arange(.10,.1601,.01)})
  systems[src.name]=dict(star_weights=stars,by_sigma=bysig,modes=modes)
 base=systems['limg_pbe_q332']['by_sigma']['0.015']
 tg_dos=json.loads((ROOT/'data/twogap_eliashberg_calibration.json').read_text())['band_resolved_dos_0015Ry']['LiMgAlO2B2_S2_PBE']
 n_tot=tg_dos['N_tot_spin_eV_cell']; tb=tg_dos['top_bands']
 f=round(tb['13']/n_tot,4) # 0.4185: genuine continuous Gamma-A sigma cylinder (Band 13)
 f_b12_13=round((tb['12']+tb['13'])/n_tot,4) # 0.5796: Band 12 A-pockets + Band 13 cylinder (excludes Band 14 K-H pi sheets)
 scans=[]; scans_b12_13=[]
 for r in [1,1.25,1.5,2,2.5,2.72]:
  for t in [0,.22,.5,.8,1]:
   a,l=matrix(base['lambda_BZ'],f,r,t);scans.append(dict(r=r,t=t,matrix=a.tolist(),lambda_eff=l,Tc_K={f'{mu:.2f}':ad(l,base['omega_log_K'],base['omega_2_K'],mu) for mu in [.10,.12,.13,.15]}))
   a2,l2=matrix(base['lambda_BZ'],f_b12_13,r,t);scans_b12_13.append(dict(r=r,t=t,matrix=a2.tolist(),lambda_eff=l2,Tc_K={f'{mu:.2f}':ad(l2,base['omega_log_K'],base['omega_2_K'],mu) for mu in [.10,.12,.13,.15]}))
 out=dict(systems=systems,two_band_sensitivity=dict(assumed_f_sigma=f,f_bands_12_13=f_b12_13,band_sheet_dos_fractions=dict(band12_A_pockets=round(tb['12']/n_tot,4),band13_sigma_cylinder=f,band14_KH_sheets=round(tb['14']/n_tot,4)),meaning='Band-13 Gamma-A sigma-cylinder DOS share (0.4185) on the 18x18x8 mesh (0.5796 when combined with hybridized Band-12 A-pockets), replacing the mis-indexed legacy 0.8389 sum that grouped Band 13 with Band 14 K-H pi sheets.',meaning_t='Fraction of largest non-negative interband matrix element at fixed row sums; not an impurity-scattering rate.',scans=scans,scans_bands_12_13=scans_b12_13))
 (ROOT/'data/pairing_v11.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(base,indent=2))
if __name__=='__main__':main()
