"""Repeat the finite-reference-pool convex-hull calculation from public energies."""
from pathlib import Path
import json
import numpy as np
from scipy.optimize import linprog
ROOT=Path(__file__).resolve().parents[1]
def main():
 d=json.loads((ROOT/'data/hull_reference_v11.json').read_text())
 for tag,c in d['candidates'].items():
  elements=sorted(c['composition']);pool=[p for p in d['pool'] if set(p['composition'])<=set(elements)]
  a=np.array([[p['composition'].get(el,0)/p['nat'] for p in pool] for el in elements]);b=np.array([c['composition'][el]/c['nat'] for el in elements])
  energies=np.array([p['F_cell_Ha']/p['nat'] for p in pool])
  r=linprog(energies,A_eq=a,b_eq=b,bounds=(0,None),method='highs')
  assert r.success,r.message
  value=(c['F_cell_Ha']/c['nat']-r.fun)*27.211386245988*1000
  assert abs(value-c['hull']['E_hull_meV_per_atom'])<.02
  assert np.max(np.abs(a@r.x-b))<1e-8 and abs(r.x.sum()-1)<1e-8
  print(f'{tag}: {value:.5f} meV/atom; {len(pool)} composition-compatible references')
  print({p['tag']:round(float(w),8) for p,w in zip(pool,r.x) if w>1e-7})
if __name__=='__main__':main()
