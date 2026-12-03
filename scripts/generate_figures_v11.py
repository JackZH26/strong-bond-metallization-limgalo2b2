#!/usr/bin/env python3
"""Deterministic publication figures. PDF/SVG have editable vector text; PNG is 450 dpi.
Data provenance is written to figures/v11/manifest.json. No generative images or invented curves.
"""
from pathlib import Path
import json,hashlib,itertools
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from ase.io import read
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'data'; O=ROOT/'figures/v11'; O.mkdir(parents=True,exist_ok=True)
C={'blue':'#0072B2','orange':'#D55E00','green':'#009E73','purple':'#CC79A7','sky':'#56B4E9','yellow':'#E69F00','gray':'#777777','black':'#222222'}
EL={'B':C['blue'],'Li':C['purple'],'Mg':C['green'],'Al':C['yellow'],'O':C['orange']}
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Helvetica','DejaVu Sans'],'font.size':7,'axes.labelsize':7,'axes.titlesize':7,'xtick.labelsize':6.5,'ytick.labelsize':6.5,'legend.fontsize':6,'axes.linewidth':.65,'lines.linewidth':1,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'xtick.direction':'out','ytick.direction':'out','savefig.facecolor':'white','figure.facecolor':'white','mathtext.fontset':'dejavusans'})
def load(n):return json.loads((D/(n+'.json')).read_text())
def tag(ax,l):
 if getattr(ax,'name','')=='3d':ax.text2D(-.06,1.04,l,transform=ax.transAxes,fontweight='bold',fontsize=8)
 else:ax.text(-.12,1.04,l,transform=ax.transAxes,fontweight='bold',fontsize=8,va='bottom')
def path_axis(ax,x):
 ax.set_xticks(x['tick_positions'],[r'$\Gamma$' if l=='Gamma' else l for l in x['tick_labels']]);ax.set_xlim(x['tick_positions'][0],x['tick_positions'][-1]);
 for t in x['tick_positions'][1:-1]:ax.axvline(t,color='.85',lw=.5,zorder=0)
def save(fig,name,sources):
 fig.savefig(O/(name+'.pdf'));fig.savefig(O/(name+'.svg'));fig.savefig(O/(name+'.png'),dpi=450)
 plt.close(fig); manifest[name]={'sources':[{"file":str(p.relative_to(ROOT)),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in sources],"width_mm":180,"formats":["PDF","SVG","PNG 450 dpi"]}
def src(*n):return [D/(s+'.json') for s in n]
def sub(rows=1,cols=2,h=2.65,**kw):return plt.subplots(rows,cols,figsize=(180/25.4,h),layout='constrained',**kw)
manifest={}
P=load('pairing_v11'); H=load('hull38_pressure_defects_epitaxy'); NEW=load('hull_reference_v11'); G=load('p3m1_s2_gamma_and_al_ga_controls'); Z=load('zone_boundary_A_M_disorder_cdw'); COMP=load('compute_ledger_summary')
S=load('phonon_spectra_v11') if (D/'phonon_spectra_v11.json').exists() else {}
E=load('electronic_spectra_v11') if (D/'electronic_spectra_v11.json').exists() else {}
# Fig 1: compact method with observational compute comparison.
f=plt.figure(figsize=(180/25.4,3.8),layout='constrained');gs=f.add_gridspec(2,2,height_ratios=[1,.9]);a=f.add_subplot(gs[0,:]);a.set_axis_off();tag(a,'a')
boxes=[('Physical principle','Strong-bond electrons at $E_F$'),('Mechanistic proposal','LLM hypothesis + alternatives'),('DFT / DFPT tests','Structure, carriers, pairing'),('Evidence decision','Retain, revise or falsify')]
for i,(title,body) in enumerate(boxes):
 x=.01+i*.25;a.text(x+.112,.65,title,ha='center',va='center',weight='bold',transform=a.transAxes);a.text(x+.112,.42,body,ha='center',va='center',transform=a.transAxes,fontsize=6.5)
 a.plot([x,x+.225,x+.225,x,x],[.25,.25,.82,.82,.25],color=C['blue'],lw=.8,transform=a.transAxes)
 if i<3:a.annotate('',xy=(x+.248,.54),xytext=(x+.227,.54),xycoords='axes fraction',arrowprops=dict(arrowstyle='->',lw=.8))
a.text(.5,.06,'Scientific contract + provenance harness + bounded desktop calculations',ha='center',transform=a.transAxes)
for j,(key,yl) in enumerate([('runs','Archived QE runs'),('wall_hours','Accumulated job wall time (h)')]):
 ax=f.add_subplot(gs[1,j]);tag(ax,chr(98+j));vs=[COMP['phase_comparison'][k][key] for k in COMP['phase_comparison']];ax.bar([0,1],vs,color=[C['gray'],C['blue']],width=.52);ax.set_xticks([0,1],['Phase I\nEarly harness','Phase II\n4-MPI harness']);ax.set_ylabel(yl);ax.set_ylim(0,max(vs)*1.22)
 for x,v in enumerate(vs):ax.text(x,v+max(vs)*.035,f'{v:g}',ha='center')
save(f,'Fig1_workflow',src('compute_ledger_summary'))
# Fig 2: structure from exact CIF, boron net, reciprocal cell.
at=read(ROOT/'structures/LiMgAlO2B2_S2_P3m1_PBE_SSSP.cif');cell=at.cell.array
f=plt.figure(figsize=(180/25.4,3.25),layout='constrained');gs=f.add_gridspec(1,3,width_ratios=[1.05,1,1]);a=f.add_subplot(gs[0],projection='3d');tag(a,'a')
frac=at.get_scaled_positions(); pos=at.positions
for j,el in enumerate(at.symbols):a.scatter(*pos[j],s=35 if el!='O' else 27,color=EL[el],edgecolor='white',linewidth=.35,depthshade=False)
for v in itertools.product([0,1],repeat=3):
 for k in range(3):
  if v[k]==0:
   w=list(v);w[k]=1;edge=np.array([v,w])@cell;a.plot(*edge.T,color='.45',lw=.55)
a.set(xlabel='$x$ (Å)',ylabel='$y$ (Å)',zlabel='$z$ (Å)',xticks=[0,2],yticks=[0,2],zticks=[0,4,8]);a.view_init(16,-65);a.set_box_aspect((1,1,2.2));a.grid(False)
for axx in [a.xaxis,a.yaxis,a.zaxis]:axx.pane.fill=False
b=f.add_subplot(gs[1]);tag(b,'b');bp=[]
for i,j in itertools.product(range(-1,3),repeat=2):
 for q,el in zip(frac,at.symbols):
  if el=='B':bp.append((q+np.array([i,j,0]))@cell)
bp=np.array(bp)
for i,x in enumerate(bp):
 for y in bp[i+1:]:
  if 1.65<np.linalg.norm(x-y)<1.8:b.plot([x[0],y[0]],[x[1],y[1]],color=C['blue'],lw=.9)
b.scatter(bp[:,0],bp[:,1],s=18,color=EL['B'],zorder=3);b.set_xlim(-1.6,4.5);b.set_ylim(-.3,5.8);b.set_aspect('equal');b.set(xlabel='$x$ (Å)',ylabel='$y$ (Å)');b.text(.04,.96,'B–B = 1.722 Å',va='top',transform=b.transAxes)
c=f.add_subplot(gs[2],projection='3d');tag(c,'c')
a_c=cell[0,0]/cell[2,2];vertices=np.array([[2/3,0],[1/3,1/np.sqrt(3)],[-1/3,1/np.sqrt(3)],[-2/3,0],[-1/3,-1/np.sqrt(3)],[1/3,-1/np.sqrt(3)]])
for z in [-a_c/2,a_c/2]:
 vv=np.c_[vertices,np.full(6,z)];c.plot(*np.vstack([vv,vv[0]]).T,color='.4',lw=.7)
for v in vertices:c.plot([v[0]]*2,[v[1]]*2,[-a_c/2,a_c/2],color='.4',lw=.7)
nodes=np.array([[0,0,0],[.5,1/(2*np.sqrt(3)),0],[1/3,1/np.sqrt(3),0],[0,0,0],[0,0,a_c/2],[.5,1/(2*np.sqrt(3)),a_c/2],[1/3,1/np.sqrt(3),a_c/2],[0,0,a_c/2]])
c.plot(*nodes.T,color=C['orange'],lw=1.2)
for v,l in zip(nodes,['Γ','M','K','','A','L','H','']):
 if l:c.text(*v,l,fontsize=6.5)
c.set_axis_off();c.set_box_aspect((1,1,.55));c.view_init(22,-65);c.text2D(.08,.03,r'Reciprocal units: $2\pi/a$',transform=c.transAxes)
f.legend([Line2D([],[],marker='o',color='none',markerfacecolor=col,markeredgecolor='none') for col in EL.values()],list(EL),loc='outside lower center',ncol=5,frameon=False)
save(f,'Fig2_structure',[ROOT/'structures/LiMgAlO2B2_S2_P3m1_PBE_SSSP.cif'])
# Electronic panels: scalar-relativistic, actual Lowdin orbital projections.
def electronic(tag0,name):
 if tag0 not in E:return
 d=E[tag0];f,axs=sub(1,2,h=3.3,gridspec_kw={'width_ratios':[1.4,1]});a,b=axs;tag(a,'a');tag(b,'b');
 for band in d['bands_eV']:a.plot(d['distance_2pi_over_a'],band,color=C['black'],lw=.65)
 path_axis(a,d);a.set_ylim(-6,5);a.axhline(0,color=C['orange'],ls='--',lw=.75);a.set_ylabel('$E-E_F$ (eV)');a.set_xlabel('Wave vector')
 en=np.array(d['energy_eV']);b.plot(en,d['total_dos'],color=C['black'],label='Total',lw=1.1)
 groups={'B $p_x+p_y$':['B px+py'],'B $p_z$':['B pz'],'O $p$':['O p'],'Al $s+p$':['Al s','Al p'],'Li / Mg':[k for k in d['pdos'] if k.startswith(('Li ','Mg '))]}
 for (label,keys),col in zip(groups.items(),[C['blue'],C['sky'],C['orange'],C['yellow'],C['green']]):
  if any(k in d['pdos'] for k in keys):b.plot(en,np.sum([d['pdos'][k] for k in keys if k in d['pdos']],axis=0),label=label,color=col)
 b.axvline(0,color='.4',lw=.7,ls='--');b.set_xlim(-12,5);b.set_ylim(bottom=0);b.set(xlabel='$E-E_F$ (eV)',ylabel='DOS (states eV$^{-1}$ cell$^{-1}$; both spins)');b.legend(frameon=False,loc='upper left');save(f,name,src('electronic_spectra_v11'))
electronic('LiMgAlO2B2_S2','Fig3_electronic');electronic('ref_MgB2','FigS3_mgb2_electronic');electronic('Li2AlO2B2_S2','FigS5_li2_electronic')
# Individual Fermi sheets avoid hiding one band behind another.
def clip_hex(triangles, gvec):
 polys=[]
 for tri in triangles:
  poly=list(tri)
  for g in list(gvec)+list(-gvec):
   if not poly:break
   limit=np.dot(g,g)/2; out=[]
   for u,v in zip(poly,[*poly[1:],poly[0]]):
    du=limit-np.dot(u[:2],g);dv=limit-np.dot(v[:2],g)
    if du>=-1e-10:out.append(u)
    if (du>=0)!=(dv>=0):out.append(u+(v-u)*(du/(du-dv)))
   poly=out
  if len(poly)>=3:polys.append(np.array(poly))
 return polys
if all(t in E for t in ['LiMgAlO2B2_S2','ref_MgB2']):
 f=plt.figure(figsize=(180/25.4,4.4),layout='constrained')
 for j,t in enumerate(['LiMgAlO2B2_S2','ref_MgB2']):
  d=np.load(D/f'{t}_full_kmesh_v11.npz');vals=d['eigenvalues_eV'];cell=d['cell_ang'];alat=cell[0,0];ratio=alat/cell[2,2];mesh=d['mesh'];shape=(72,72,40)
  xx=np.linspace(-2/3,2/3,shape[0]);yy=np.linspace(-1/np.sqrt(3),1/np.sqrt(3),shape[1]);zz=np.linspace(-ratio/2,ratio/2,shape[2]);cart=np.stack(np.meshgrid(xx,yy,zz,indexing='ij'),axis=-1);fr=cart@cell.T/alat;coords=np.moveaxis((fr%1)*mesh,-1,0);gvec=np.array([[1,1/np.sqrt(3)],[0,2/np.sqrt(3)],[1,-1/np.sqrt(3)]])
  cross=np.where((vals.min(axis=(0,1,2))<0)&(vals.max(axis=(0,1,2))>0))[0];assert len(cross)==3
  for i,(n,col) in enumerate(zip(cross,[C['orange'],C['blue'],C['green']])):
   a=f.add_subplot(2,3,j*3+i+1,projection='3d');tag(a,chr(97+j*3+i))
   v=map_coordinates(vals[:,:,:,n],coords,order=1,mode='grid-wrap');verts,faces,_,_=marching_cubes(v,level=0,spacing=(xx[1]-xx[0],yy[1]-yy[0],zz[1]-zz[0]),allow_degenerate=False);verts+=np.array([xx[0],yy[0],zz[0]])
   a.add_collection3d(Poly3DCollection(clip_hex(verts[faces],gvec),facecolor=col,edgecolor='none',alpha=.9),autolim=False)
   for z in [-ratio/2,ratio/2]:vv=np.c_[vertices,np.full(6,z)];a.plot(*np.vstack([vv,vv[0]]).T,color='.3',lw=.5)
   for v0 in vertices:a.plot([v0[0]]*2,[v0[1]]*2,[-ratio/2,ratio/2],color='.3',lw=.5)
   a.set(xlim=(-.7,.7),ylim=(-.6,.6),zlim=(-ratio/2,ratio/2));a.set_axis_off();a.set_box_aspect((1,1,max(.35,ratio)));a.view_init(22,-58)
   a.text2D(.5,.98,('LiMgAlO$_2$B$_2$–S2' if j==0 else 'MgB$_2$ reference')+f' | band {n+1}',ha='center',transform=a.transAxes,fontsize=6.5)
 f.supxlabel(r'First Brillouin zone; reciprocal coordinates in $2\pi/a$',fontsize=7)
 save(f,'Fig4_fermi_surfaces',[D/f'{t}_full_kmesh_v11.npz' for t in ['LiMgAlO2B2_S2','ref_MgB2']])
# Shared-frequency phonon/DOS/a2F panels follow the reference paper's evidence hierarchy.
def phonon(key,name,limits=(-30,1050)):
 if key not in S:return
 d=S[key];f,axs=sub(1,3,h=3.2,gridspec_kw={'width_ratios':[2.25,1,1.1]},sharey=True);a,b,c=axs
 for ax,l in zip(axs,'abc'):tag(ax,l)
 for band in np.array(d['bands_cm1']).T:a.plot(d['q_distance'],band,color=C['black'],lw=.65)
 path_axis(a,d);a.axhline(0,color='.4',ls='--',lw=.6);a.set_ylim(*limits);a.set(ylabel='Frequency (cm$^{-1}$)',xlabel='Wave vector')
 b.plot(d['phdos_total'],d['phdos_omega_cm1'],color=C['black'],label='Total')
 for el,v in d['phdos_by_element'].items():b.plot(v,d['phdos_omega_cm1'],color=EL[el],label=el,lw=.8)
 b.set(xlabel='Phonon DOS\n(states / cm$^{-1}$ / cell)',xlim=(0,None));b.legend(frameon=False,loc='upper right',handlelength=1.2)
 c.plot(d['a2F'],d['omega_cm1'],color=C['blue'],label=r'$\alpha^2F$');c.set(xlabel=r'$\alpha^2F(\omega)$',xlim=(0,None));cx=c.twiny();cx.plot(d['cumulative_lambda'],d['omega_cm1'],color=C['orange'],ls='--');cx.set_xlabel(r'$\lambda(\omega)$');cx.spines['top'].set_visible(True);cx.set_xlim(0,max(1.,d['native_lambda']*1.12));c.text(.05,.96,r'$\lambda_{\rm int}=$'+f"{d['native_lambda']:.3f}",va='top',transform=c.transAxes,fontsize=6.5)
 if key=='li2_pbe_q331':a.plot(d['tick_positions'][1],-257.8,'v',color=C['orange']);a.annotate('Direct M: −257.8',xy=(d['tick_positions'][1],-257.8),xytext=(.35,-190),arrowprops={'arrowstyle':'-','lw':.6},fontsize=6.5);a.set_ylim(-290,1050)
 save(f,name,src('phonon_spectra_v11'))
phonon('limg_pbe_q332','Fig5_phonon_epc');phonon('mgb2_pbe_q442','FigS4_mgb2_phonon',(-20,950));phonon('li2_pbe_q331','FigS6_li2_phonon');phonon('limg_pbesol_q331','FigS8_independent_phonon')
# Fig 6: main isotope-free pairing estimates at fixed sigma and explicitly separate benchmark.
f,axs=sub(1,2,h=2.85);a,b=axs;tag(a,'a');tag(b,'b')
keys=['limg_pbe_q332','limg_pbesol_q331','mgb2_pbe_q442'];labels=['LiMg: PBE $3×3×2$','LiMg: PBEsol $3×3×1$','MgB$_2$: PBE $4×4×2$']
for key,label,col,sty in zip(keys,labels,[C['blue'],C['green'],C['gray']],['-','--',':']):
 d=P['systems'][key]['by_sigma']['0.015'];a.plot([float(x) for x in d['Tc_K']],list(d['Tc_K'].values()),sty,color=col,label=label)
a.axhline(39,color=C['orange'],ls='-.',lw=.8,label='MgB$_2$ experiment: 39 K');a.set(xlabel=r'Coulomb pseudopotential $\mu^*$',ylabel='$T_c$ (K)',ylim=(0,55));a.legend(frameon=False,loc='lower left',fontsize=6)
x=np.arange(3);ls=[P['systems'][k]['by_sigma']['0.015']['lambda_BZ'] for k in keys];b.bar(x,ls,color=[C['blue'],C['green'],C['gray']],width=.5);b.set_xticks(x,['LiMg\nPBE','LiMg\nPBEsol','MgB$_2$\nPBE']);b.set(ylabel=r'$\lambda$ (dimensionless)',ylim=(0,1.05));
for i,v in enumerate(ls):b.text(i,v+.035,f'{v:.3f}',ha='center')
save(f,'Fig6_pairing',src('pairing_v11'))
# Fig 7: finite-pool metastability, pressure, defect energies. Separate thermodynamic scopes.
f,axs=sub(1,3,h=2.95);a,b,c=axs
for ax,l in zip(axs,'abc'):tag(ax,l)
a.bar([0,1,2],[NEW['candidates'][t]['hull']['E_hull_meV_per_atom'] for t in ['LiMgAlO2B2_S2','Li2AlO2B2_S2','NaMgAlO2B2_S2']],color=[C['blue'],C['orange'],C['gray']],width=.5);a.set_xticks([0,1,2],['LiMg','Li$_2$','NaMg']);a.set_ylabel('$E_{\\mathrm{hull}}$ (meV atom$^{-1}$)');a.set_ylim(0,210)
hp=H['module2_high_pressure_enthalpy']['candidate_hull_vs_P'];xx=sorted(map(int,hp));
for t,col,lab in [('LiMgAlO2B2_S2',C['blue'],'LiMg'),('Li2AlO2B2_S2',C['orange'],'Li$_2$')]:b.plot(xx,[hp[str(x)][t]['H_hull_meV_per_atom'] for x in xx],'o-',ms=3,color=col,label=lab)
b.set(xlabel='Pressure (GPa)',ylabel='$H_{\\mathrm{hull}}$ (meV atom$^{-1}$)');b.legend(frameon=False)
defs=H['module4_defects_disorder_afm']['LiMgAlO2B2_S2'];names=['V_O1_vacancy','V_O2_vacancy','antisite_Li_Al','antisite_Li_Mg'];
for i,n in enumerate(names):
 v=defs[n];c.plot([i,i],[v['Ef_O_poor_eV'],v['Ef_O_rich_eV']],color=C['blue'],lw=2);c.plot(i,v['Ef_O_poor_eV'],'o',ms=3,color=C['blue']);c.plot(i,v['Ef_O_rich_eV'],'s',ms=3,color=C['orange'])
c.axhline(0,color='.4',ls='--',lw=.6);c.set_xticks(range(4),['$V_{O1}$','$V_{O2}$','Li/Al','Li/Mg'],rotation=25);c.set_ylabel('Defect formation energy (eV)');c.legend([Line2D([],[],marker='o',ls='',color=C['blue']),Line2D([],[],marker='s',ls='',color=C['orange'])],['O-poor','O-rich'],frameon=False)
save(f,'Fig7_stability',src('hull_reference_v11','hull38_pressure_defects_epitaxy'))
# Fig 8: XRD sticks and symmetry-mode frequencies (not invented Raman intensities).
f,axs=sub(1,2,h=3.15);a,b=axs;tag(a,'a');tag(b,'b');xd=load('xrd_fingerprints_limgalo2b2_li2alo2b2');rm=load('raman_ir_fingerprints_limgalo2b2')
for j,(t,col,lab) in enumerate([('LiMgAlO2B2_S2',C['blue'],'LiMgAlO$_2$B$_2$–S2'),('MgB2_ref',C['gray'],'MgB$_2$ reference')]):
 peaks=xd[t]['top_peaks'];off=125*(1-j);a.vlines([p['two_theta_deg'] for p in peaks],off,[off+p['intensity'] for p in peaks],color=col,lw=1);a.text(77,off+85,lab,ha='right',fontsize=6.5)
a.annotate('(001) 10.36°',xy=(10.358,225),xytext=(20,240),arrowprops={'arrowstyle':'-','lw':.6},fontsize=6.5);a.set(xlim=(5,80),ylim=(-5,260),xlabel=r'$2\theta$ (degrees; Cu K$\alpha$)',ylabel='Relative intensity (offset; each maximum = 100)')
for y,sym,col in [(0,'A1',C['orange']),(1,'E ',C['blue'])]:
 fs=sorted({m['freq_cm1'] for m in rm['modes'] if m['symmetry_C3v'].startswith(sym)})
 b.vlines(fs,y-.23,y+.23,color=col,lw=1.5)
b.set(xlim=(70,820),ylim=(-.55,1.6),yticks=[0,1],yticklabels=['$A_1$','$E$'],xlabel='Calculated Γ optical frequency (cm$^{-1}$)');b.text(.03,.97,'Allowed-mode markers; no intensity prediction',va='top',transform=b.transAxes,fontsize=6.5)
save(f,'FigS11_fingerprints',src('xrd_fingerprints_limgalo2b2_li2alo2b2','raman_ir_fingerprints_limgalo2b2'))
# S1: causal Al/Ga controls and prototype descent.
f,axs=sub(1,2,h=2.8);a,b=axs;tag(a,'a');tag(b,'b')
for i,(al,ga) in enumerate([('LiMgAlO2B2_S2','LiMgGaO2B2_S2'),('Li2AlO2B2_S2','Li2GaO2B2_S2')]):
 va=G['candidates'][al]['dos']['N_EF_per_cell'];vg=G['ga_controls'][ga]['dos']['N_EF_per_cell'];a.bar(i-.16,va,.3,color=C['blue'],label='Al spacer' if i==0 else None);a.bar(i+.16,vg,.3,color=C['yellow'],label='Ga spacer' if i==0 else None)
a.set_xticks([0,1],['LiMg','Li$_2$']);a.set_ylabel('$N(E_F)$ (states eV$^{-1}$ spin$^{-1}$ cell$^{-1}$)');a.legend(frameon=False)
b.bar([0,1,2],[G['candidates'][t]['dE_S2_minus_O1_meV_per_atom'] for t in ['LiMgAlO2B2_S2','Li2AlO2B2_S2','NaMgAlO2B2_S2']],color=[C['blue'],C['orange'],C['gray']],width=.5);b.set_xticks([0,1,2],['LiMg','Li$_2$','NaMg']);b.set_ylabel('$E_{S2}-E_{O1}$ (meV atom$^{-1}$)');b.axhline(0,color='.4',lw=.6)
save(f,'FigS1_controls',src('p3m1_s2_gamma_and_al_ga_controls'))
# S2: stage compute record, no model ranking.
f,axs=sub(1,2,h=2.75);a,b=axs;tag(a,'a');tag(b,'b');st=[x for x in COMP['by_stage'] if 'Phase I:' not in x];st=sorted(st,key=lambda x:x.split(':')[0]);labs=['Al$_8$O$_8$CN','Interfaces','Six routes','S2 search','Independent tests']
a.barh(labs,[COMP['by_stage'][x]['runs'] for x in st],color=C['blue']);a.set_xlabel('Archived QE runs');b.barh(labs,[COMP['by_stage'][x]['wall_hours'] for x in st],color=C['gray']);b.set_xlabel('Accumulated job wall time (h)');save(f,'FigS2_compute_audit',src('compute_ledger_summary'))
# S7: broadening sensitivity, explicitly not convergence proof.
f,axs=sub(1,2,h=2.85);a,b=axs;tag(a,'a');tag(b,'b')
for key,lab,col,sty in zip(keys,labels,[C['blue'],C['green'],C['gray']],['o-','s--','^:']):
 d=P['systems'][key]['by_sigma'];xx=[float(k) for k in d];a.plot(xx,[v['lambda_BZ'] for v in d.values()],sty,color=col,ms=3,label=lab);b.plot(xx,[v['Tc_K']['0.10'] for v in d.values()],sty,color=col,ms=3)
a.set(xlabel='Electronic broadening σ (Ry)',ylabel=r'$\lambda$');b.set(xlabel='Electronic broadening σ (Ry)',ylabel=r'$T_c$ (K; $\mu^*=0.10$)');a.legend(frameon=False,fontsize=6)
for ax in axs:ax.axvline(.015,color='.7',ls='--',lw=.7)
save(f,'FigS7_broadening',src('pairing_v11'))
# S9: displacement-participation-weighted modal contributions, not unique element EPC.
f,axs=sub(1,2,h=2.9);a,b=axs;tag(a,'a');tag(b,'b');d=P['systems']['limg_pbe_q332'];els=S.get('limg_pbe_q332',{}).get('atom_order',['Al','O','O','Li','B','B','Mg']);bins=[(0,150),(150,400),(400,600),(600,2000)];win={el:np.zeros(4) for el in EL}
for q,st in zip(d['modes'],d['star_weights']):
 for nu,(freq,lam,norm) in enumerate(zip(q['frequencies_cm1'],q['lambdas']['0.015'],q['displacement_participation'])):
  if q['iq']==1 and nu<3:continue
  for j,(lo,hi) in enumerate(bins):
   if lo<=freq<hi:
    for el,w in zip(els,norm):win[el][j]+=lam*st/sum(d['star_weights'])*w
bottom=np.zeros(4)
for el in EL:a.bar(np.arange(4),win[el],bottom=bottom,color=EL[el],label=el,width=.6);bottom+=win[el]
a.set_xticks(range(4),['<150','150–400','400–600','>600']);a.set(xlabel='Frequency window (cm$^{-1}$)',ylabel='Participation-weighted λ contribution');a.legend(frameon=False,ncol=3)
b.bar(range(4),win['Li'],color=EL['Li'],width=.6);b.set_xticks(range(4),['<150','150–400','400–600','>600']);b.set(xlabel='Frequency window (cm$^{-1}$)',ylabel='Li participation-weighted λ contribution');b.set_ylim(0,.185);pct=100*win['Li'][2]/sum(win['Li']);b.text(2,win['Li'][2]+.01,f'{pct:.1f}%',ha='center');save(f,'FigS9_mode_participation',src('pairing_v11','phonon_spectra_v11'))
# S10: constrained model sensitivities, fixed total lambda and detailed balance.
f,axs=sub(1,2,h=2.85);a,b=axs;tag(a,'a');tag(b,'b');scan=P['two_band_sensitivity']['scans']
for r,col in zip([1.,1.5,2.72],[C['gray'],C['green'],C['blue']]):
 v=[v for v in scan if v['r']==r];a.plot([v['t'] for v in v],[v['Tc_K']['0.12'] for v in v],'o-',ms=3,color=col,label=f'r = {r:g}')
a.set(xlabel='Normalized interband pairing fraction t',ylabel=r'Model $T_c$ (K; $\mu^*=0.12$)');a.legend(frameon=False)
for mu,col in zip(['0.10','0.13','0.15'],[C['blue'],C['orange'],C['green']]):
 v=[v for v in scan if v['t']==.5];b.plot([v['r'] for v in v],[v['Tc_K'][mu] for v in v],'o-',ms=3,color=col,label=r'$\mu^*=$'+mu)
b.set(xlabel='Assumed row-coupling ratio r',ylabel='Model $T_c$ (K)');b.legend(frameon=False);save(f,'FigS10_two_band_sensitivity',src('pairing_v11'))
(O/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Generated',len(manifest),'figures:',', '.join(manifest))
