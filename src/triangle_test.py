"""Tests the designer's claim: does the seat/rail triangle stiffen the frame against sideways racking? Frame model, joint stiffness 3e6 N.mm/rad."""
import os as _os; ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/src')
import numpy as np, json, frame3d as f3, demand as D, chair_params as cp
def rack(theta=None,seat=True,P=0.,H=100.,**kw):
    fr=f3.chair(theta,**kw); fr.gnd={}
    if not seat: fr.sp=[(a,b,R,np.where(np.arange(6)==1,k,1e-3*np.maximum(k,1)) if t.startswith('seat') else k,t) for a,b,R,k,t in fr.sp]  # seat still rests on the rails but transmits no horizontal tie
    if P: f3.seat_load(fr,P,D.XS,D.A_Z)
    q='P08' if H>0 else 'P09'; fr.load(fr.jn[q][.5],[H,0,0,0,0,0])
    fr,r,a=D.solve_contact(fr,[('P02',0),('P04',0)] if H>0 else [('P01',0),('P03',0)]) if False else (None,)*3 if False else solve_lin(fr); return fr
def solve_lin(fr):
    fr.bc=[(fr.post[p]['foot'],1) for p in fr.post]+[(fr.post['P02']['foot'],0),(fr.post['P04']['foot'],0),(fr.post['P02']['foot'],2)]; fr.solve(); return fr,None,None
def go(theta,seat,P,H,tie=1.):
    fr=f3.chair(theta); fr.sp=[(a,b,R,np.r_[k[0]*tie,k[1:]] if t.startswith('seat') else k,t) for a,b,R,k,t in fr.sp]      # tie: factor on the left-right spring between seat and rail
    if not seat: fr.sp=[(a,b,R,(np.array([1e-3,k[1],1e-3,1e-3,1e-3,1e-3]) if t.startswith('seat') and t!='seatP080' else k),t) for a,b,R,k,t in fr.sp]
    if P: f3.seat_load(fr,P,D.XS,D.A_Z)
    if H: fr.load(fr.jn['P08'][.5],[H,0,0,0,0,0])
    solve_lin(fr); sf=fr.spring_forces(); ux=lambda q: fr.u[fr.jn[q][.5]*6]
    N=sum(sf[k][0] for k in sf if k.startswith('seatP09')); M={j:round(float(sf[j][5])/1000,1) for j in('P05L','P05R','P06L','P06R','P07L','P07R')}
    return ux('P05'),N,M
OUT={}
for th in (0.01,9.5,10.,19.):
    a=go(th,True,0,100)[0]; b=go(th,False,0,100)[0]; OUT[f'lean {th:g}']={'with':100/a,'without':100/b}; print(f'lean {th:5.2f}: racking stiffness with seat tie {100/a:6.1f} N/mm, without {100/b:6.1f} N/mm, ratio {b/a:.2f}')
for seat in(True,False):
    u,N,M=go(10.,seat,1300,0); print('1300 N seat load, seat tie',seat,': sideways sway at rail %.2f mm, tie force in seat %.0f N, joint moments'%(u,N),M)
# the gain depends on how stiff the glued joints are: the softer the joints, the more the triangle helps (same ratio of the springs, lean 10 deg)
K0=dict(f3.K); OUT['by_joint_stiffness']=[]
for kb in (5e5,1e6,2e6,3e6,5e6,1e7):
    f3.K.update(kb=kb,kw=.6*kb,kt=.4*kb); a=go(10.,True,0,100)[0]; b=go(10.,False,0,100)[0]; a2=go(10.,True,0,100,.1)[0]; OUT['by_joint_stiffness'].append({'joint_stiffness_Nm_per_rad':kb/1000,'with':round(100/a,1),'without':round(100/b,1),'gain_percent':round(100*(b/a-1)),'gain_percent_soft_tie':round(100*(b/a2-1))}); print('joint stiffness %5.0f N.m/rad: with seat tie %.1f N/mm, without %.1f N/mm, gain %.0f %%; with a ten times softer tie between seat and rail %.0f %%'%(kb/1000,100/a,100/b,100*(b/a-1),100*(b/a2-1)))
f3.K.update(K0)
# why the solid model (global_triangle.py) gains less: joint springs fitted to the solid model, and a softer tie between seat and rail
CP=ROOT+'/fea/global/frame_calibration.json'; OUT['fitted_springs']=[]
if _os.path.exists(CP):
    import global_frame as gf
    c=json.load(open(CP))['values']; b0=dict(f3.K); b0['kax']=b0['ksh']=c['kax_ksh']; b0['kt']=c['kt']; ks=gf.kset({j:c['kb_'+j] for j in gf.JT},c['kw_all'],b0)
    def push(seat,tie):
        fr=f3.chair(10.,k=ks,seat_fix=c['seat_rot'])
        fr.sp=[(a,b,R,(np.r_[k[0]*tie,k[1:]] if seat else np.array([1e-3,k[1],1e-3,1e-3,1e-3,1e-3]) if t!='seatP080' else k) if t.startswith('seat') else k,t) for a,b,R,k,t in fr.sp]
        fr.load(fr.jn['P08'][.5],[100.,0,0,0,0,0]); solve_lin(fr); return 100/fr.u[fr.jn['P05'][.5]*6]
    for tie in (1.,.3,.1): A,B=push(True,tie),push(False,1.); OUT['fitted_springs'].append({'seat_tie_factor':tie,'with':round(A,1),'without':round(B,1),'gain_percent':round(100*(A/B-1))}); print('springs fitted to the solid model, seat tie x %.1f: with %.1f N/mm, without %.1f N/mm, gain %.0f %%'%(tie,A,B,100*(A/B-1)))
json.dump(OUT,open(ROOT+'/fea/global/triangle_beam.json','w'),indent=1)
