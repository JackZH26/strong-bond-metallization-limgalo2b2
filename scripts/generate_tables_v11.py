"""Create manuscript tables directly from the released numerical data."""
from pathlib import Path
import json
import numpy as np
from ase.io import read
import spglib

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'manuscript/latex/tables_v11'; OUT.mkdir(exist_ok=True)
def load(n): return json.loads((ROOT/'data'/f'{n}.json').read_text())
P=load('pairing_v11'); H=load('hull_reference_v11'); E=load('electronic_spectra_v11')
labels={'limg_pbe_q332':r'LiMgAlO$_2$B$_2$ (PBE)', 'limg_pbesol_q331':r'LiMgAlO$_2$B$_2$ (PBEsol)', 'mgb2_pbe_q442':r'MgB$_2$ reference (PBE)', 'li2_pbe_q331':r'Li$_2$AlO$_2$B$_2$ (diagnostic)'}
keys=list(labels)
def table(name,caption,header,rows,cols,notes='',label=None):
 s=r'\begin{table}[htbp]\centering'+'\n'+r'\caption{'+caption+'}\n'
 if label:s+=r'\label{'+label+'}\n'
 s+=r'\small\renewcommand{\arraystretch}{1.18}\setlength{\tabcolsep}{4pt}'+'\n'+r'\begin{tabularx}{\linewidth}{@{}'+cols+r'@{}}\toprule'+'\n'
 s+=' & '.join(header)+r' \\ \midrule'+'\n'
 s+='\n'.join(' & '.join(map(str,row))+r' \\' for row in rows)
 s+='\n'+r'\bottomrule\end{tabularx}'+'\n'
 if notes:s+=r'\par\smallskip\raggedright\footnotesize '+notes+'\n'
 s+=r'\end{table}'+'\n';(OUT/(name+'.tex')).write_text(s)
rows=[]
for k in keys[:3]:
 d=P['systems'][k]['by_sigma']['0.015'];q={'limg_pbe_q332':'3/3/2','limg_pbesol_q331':'3/3/1','mgb2_pbe_q442':'4/4/2'}[k]
 rows.append([labels[k],q,f"{d['lambda_BZ']:.4f}",f"{d['omega_log_K']:.1f}",f"{d['omega_2_K']:.1f}",' / '.join(f"{d['Tc_K'][m]:.1f}" for m in ['0.10','0.12','0.13','0.15'])])
table('main_pairing',r'Direct mode-summed harmonic pairing parameters at $\sigma=0.015$ Ry.',[r'System',r'$q$ mesh',r'$\lambda$',r'$\omega_{\log}$ (K)',r'$\omega_2$ (K)',r'$T_c$ (K): $\mu^*=0.10/0.12/0.13/0.15$'],rows,'Yccccc',r'$q$ mesh is written as $n_1/n_2/n_3$. Frequencies are expressed as equivalent temperatures. These are isotropic Allen--Dynes estimates with computed second moments, not Eliashberg solutions. Experimental MgB$_2$ has $T_c\simeq39$ K. Grid and broadening sensitivity are discussed in the text.',label='tab:pairing')
rows=[]
for tag in ['LiMgAlO2B2_S2','Li2AlO2B2_S2','ref_MgB2']:
 d=E[tag];rows.append([tag.replace('_',r'\_'),r'$'+r'\times'.join(map(str,d['mesh']))+'$',str(len(d['bands_eV'])),f"{100*d['B_pxpy_fraction_of_total_DOS']:.2f}",f"{100*d['B_pxpy_fraction_of_projected_DOS']:.2f}"])
table('S1_electronic',r'Electronic grids and same-protocol orbital fractions at $E_F$.',['System',r'$k$ mesh','Bands',r'B $p_x+p_y$/total (\%)',r'B $p_x+p_y$/projected (\%)'],rows,'Ycccc',r'PBE-SSSP, 60/480 Ry, SCF occupations: Fermi--Dirac 0.005 Ry. All paths have 169 points. Atomic projections use a Gaussian width of 0.12 eV and energy step of 0.025 eV; both spin channels are included. These orbital fractions are not band-index fractions or gap weights.')
rows=[];lattice=[];structured={}
for setup in ['PBE_SSSP','PBEsol_ONCVPSP']:
 at=read(ROOT/'structures'/f'LiMgAlO2B2_S2_P3m1_{setup}.cif');ds=spglib.get_symmetry_dataset((at.cell.array,at.get_scaled_positions(),at.numbers),symprec=1e-4);assert ds.number==156
 lattice.append(f"{setup.replace('_','-')}: $a={at.cell.lengths()[0]:.6f}$ "+r'\AA, '+f"$c={at.cell.lengths()[2]:.6f}$ "+r'\AA')
 atomrows=[]
 for i,(el,xyz) in enumerate(zip(at.symbols,at.get_scaled_positions())):
  xy=xyz[:2];sites=np.array([[0,0],[1/3,2/3],[2/3,1/3]]);ind=np.argmin(np.linalg.norm(sites-xy,axis=1));assert np.linalg.norm(sites[ind]-xy)<1e-5
  wy='1'+'abc'[ind];atomrows.append(dict(atom=str(el),wyckoff=wy,fractional=xyz.tolist()));rows.append([setup.split('_')[0] if i==0 else '',str(el),wy,*[f'{x:.7f}' for x in xyz]])
 structured[setup]=dict(space_group=156,cell_ang=at.cell.array.tolist(),atoms=atomrows)
table('S2_structure','Crystal coordinates of the ordered LiMg candidate.',['Setup','Atom','Site','$x$','$y$','$z$'],rows,'Yccccc','; '.join(lattice)+r'. Both cells have $\alpha=\beta=90^\circ$, $\gamma=120^\circ$. Coordinates retain the CIF origin: $1a=(0,0,z)$, $1b=(1/3,2/3,z)$, $1c=(2/3,1/3,z)$. An automatic origin shift can cyclically relabel these sites; labels here refer specifically to the displayed coordinates. Occupancies are unity.')
(ROOT/'data/crystal_coordinates_v11.json').write_text(json.dumps(structured,indent=2)+'\n')
rows=[]
for k in keys:rows.append([labels[k]]+[f"{P['systems'][k]['by_sigma']['0.015']['Tc_K'][f'{m:.2f}']:.2f}" for m in np.arange(.10,.161,.01)])
table('S3_mu','Coulomb-pseudopotential sensitivity of isotropic Allen--Dynes estimates (K).',['System']+[f'{m:.2f}' for m in np.arange(.10,.161,.01)],rows,'Yccccccc',r'Column headings are $\mu^*$. The Li$_2$ row is a coarse-grid diagnostic of an unstable structure and must not be interpreted as a viable superconducting transition. All rows use $\sigma=0.015$ Ry. No error bars are implied.')
G=load('gamma_optical_v11');rows=[[m['mode'],m['symmetry'],f"{m['freq_cm1']:.2f}",f"{m['lambda_gamma']:.4f}",'Allowed / allowed'] for m in G['modes']]
table('S4_gamma',r'$\Gamma$ optical modes of LiMgAlO$_2$B$_2$--S2.',['Mode',r'$C_{3v}$ irrep',r'Frequency (cm$^{-1}$)',r'Local $\lambda_{\Gamma\nu}$','Raman / IR'],rows,'ccccY',r'PBE-SSSP, $12\times12\times4$ electronic mesh, simple EPC scheme, $\sigma=0.015$ Ry. Frequencies use crystal ASR; local coupling values retain the raw mode-index convention. Degenerate E modes are listed separately. Local $\lambda_{\Gamma\nu}$ values are not Brillouin-zone-averaged contributions. Selection rules indicate symmetry permission, not spectral intensity or observability in a metal.')
rows=[]
for p in H['pool']:
 if set(p['composition']) <= set(['Li','Mg','Al','O','B']):
  comp=''.join(el+(str(n) if n!=1 else '') for el,n in sorted(p['composition'].items()));rows.append([p['tag'].replace('_',r'\_'),comp,p['nat'],f"{p['F_cell_Ha']:.8f}",f"{p['E_Ha_per_atom']:.8f}"])
assert len(rows)==27
table('S5_hull','Composition-compatible Li--Mg--Al--O--B reference energies.',['Reference entry','Cell composition','$N$',r'$F_{\rm cell}$ (Ha)','$F/N$ (Ha/atom)'],rows,'Ycrrr',r'The full JSON contains 38 entries; 11 with other elements cannot enter the closed Li--Mg--Al--O--B decomposition. Energies inherit the archived PBE protocol and finite electronic occupation width. This finite pool is not exhaustive. Candidate total energies and decomposition weights are supplied in the same JSON; \texttt{reproduce\_hull\_v11.py} repeats the linear program. Printed decimal places preserve computational input precision, not physical accuracy.')
M=H['mix50'];rows=[['Maximum atomic force',f"{M['max_force_ev_ang']:.5f}",r'eV \AA$^{-1}$'],['Hydrostatic pressure',f"{M['pressure_kbar']:.2f}",'kbar'],['Mixed minus ordered energy',f"{M['energy_difference_meV_atom']:.3f}",r'meV atom$^{-1}$'],['Ordered DOS per B$_2$',f"{M['ordered_matched_N_EF_per_B2']:.5f}",r'states eV$^{-1}$ spin$^{-1}$'],['Mixed DOS per B$_2$',f"{M['N_EF_per_B2']:.5f}",r'states eV$^{-1}$ spin$^{-1}$'],['Mixed / ordered DOS',f"{M['matched_DOS_ratio']:.5f}",'dimensionless'],[r'Mixed-cell $\Gamma$ phonons','Incomplete','No stability conclusion']]
table('S6_disorder','Periodic 50/50 Li/Mg exchange configuration and matched ordered control.',['Quantity','Value','Unit / status'],rows,'Ycc',r'Both DOS values use the same $6\times12\times4$ mesh and Fermi--Dirac derivative width $0.015$ Ry (0.204085 eV). Cells are separately relaxed. This single periodic arrangement does not sample configurational thermodynamics or random-alloy scattering. The incomplete 42-perturbation phonon calculation is retained as unresolved, not promoted to a completed stability test.')
table('S7_models','LLM and harness provenance: observational history, not model benchmarking.',['Phase','Recorded identifier','Harness and interpretation'],[['I',r'\texttt{GPT-Astra6}','Early Codex harness; 344 archived jobs, 92.650 job-hours.'],['II',r'\texttt{Gemini 4 Carbon} / \texttt{Gemini 4 Neon}','Cindy and strategy v6, four-MPI k-pools; 421 jobs, 39.961 job-hours.'],['Revision','Session-recorded GPT execution','Supplementary SCF, path and actual atomic projection calculations; no model-ranking experiment.']],'cL{4.2cm}Y',r'Names reproduce environment identifiers and do not establish immutable provider model versions. Provider snapshot IDs, deterministic sampling settings and a complete verbatim prompt--response corpus are unavailable in the public archive. The contract and card schema are public; narrative decisions are not presented as verbatim LLM reasoning.')
rows=[[r'$\Gamma$ optical','115.11','94.79','103.36 / 101.75','67.26'],[r'$q=(1/3,0,0)$','156.95','165.01','132.80','106.03'],['K','236.36','251.31','275.48','284.00'],['M (direct)','180.74','190.42','-257.80','Not run'],['A (direct / grid)','62.97','47.97','81.76','-31.32'],[r'$(1/3,0,1/2)$','156.21','Not run','Not run','Not run'],['H','235.09','Not run','Not run','Not run']]
table('S8_direct','Selected direct phonon minima (cm$^{-1}$) and scope of independent checks.',['Point','LiMg PBE','LiMg PBEsol',r'Li$_2$ PBE',r'Li$_2$ PBEsol'],rows,'Ycccc',r'At $\Gamma$, values exclude the three translational modes. LiMg PBE $\Gamma=115.11$ belongs to the 3D-grid calculation; $113.66$ in Table S4 belongs to the separate $12\times12\times4$ simple-EPC run. The archived $112.91$ mode-participation analysis is a further calculation and is not substituted for either. The two Li$_2$ PBE $\Gamma$ values retain separate archived grid settings. Direct M/A tests must not be replaced by interpolation from a $3\times3\times1$ grid. Sources: the archived zone-boundary, independent-verification and 3D-grid JSON datasets.')
print('Generated main Table 1 and Supplementary Tables S1-S8.')
