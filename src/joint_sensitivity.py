"""How the joint demand depends on the assumed joint stiffness (frame model of demand.py, unchanged; only the spring constants are varied in memory).
-> fea/joint/demand_vs_stiffness.csv"""
import sys,csv,pathlib; HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import numpy as np, frame3d as f3, demand as dm
BASE=dict(f3.K)
def run(scale):
    f3.K.update({k:BASE[k]*scale for k in('kb','kw','kt')}); out={}
    for c in dm.CASES:
        fr,r,sf=dm.case(c); out[c]={j:float(np.hypot(sf[j][5],sf[j][4])/1000) for j in dm.JT}; out[c]['sway_mm']=float(max(np.linalg.norm(fr.u[n*6:n*6+3]) for n in fr.jn['P07'].values()))
    f3.K.update(BASE); return out
if __name__=='__main__':
    rows=[]
    for kb in(.8e6,1.5e6,3e6,6.5e6):
        o=run(kb/BASE['kb']); env={j:max(o[c][j] for c in dm.CASES) for j in dm.JT}; i=max(env,key=env.get)
        rows.append(dict(kb_Nm_rad=kb/1e3,**{j:round(v,1) for j,v in env.items()},**{'sway_'+c.split()[0]:round(o[c]['sway_mm'],1) for c in dm.CASES})); print(rows[-1])
    with open(HERE.parent/'fea/joint/demand_vs_stiffness.csv','w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
