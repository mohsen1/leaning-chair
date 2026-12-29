"""Cohesive-zone prediction of all published tests on the condensed models.  usage: joint_calib.py run part nparts | fit
run: for every test and every softening parameter Gf (at S = 10 MPa) store peak moment, tenon section forces and linear-elastic traction measures."""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,pickle,json,pathlib,time
HERE=pathlib.Path(__file__).resolve().parent; RED=HERE.parent/'fea/joint/red'; CAL=HERE.parent/'fea/joint/cal'; CAL.mkdir(parents=True,exist_ok=True); sys.path.insert(0,str(HERE))
import numpy as np, joint_core as jc, joint_testdata as td
GF=(.2,.4,.8); S0=10.; PCAP=13.; RADII=(2.,3.,4.,6.,8.,12.)     # PCAP: beech fc90 about 9 MPa times 1.5 for local bearing with overhang
def section(T,H):
    r=T/2; a=H-T; A=T*a+np.pi*r*r; I=T*a**3/12+2*((np.pi/8-8/(9*np.pi))*r**4+np.pi*r*r/2*(a/2+4*r/(3*np.pi))**2); Iz=a*T**3/12+np.pi*r**4/4; return A,I/(H/2),Iz/(T/2)
def tenon_stress(r,sec):
    """edge stress in the tenon at the mouth from N, strong- and weak-axis moments (nominal, no notch factor)"""
    A,Wt,Wy=section(r['T'],r['H']); return np.abs(sec[...,0])/A+np.abs(sec[...,4])/Wt+np.abs(sec[...,5])/Wy
def patch_measures(J,D,S=(1.,1.),side='all'):
    """linear-elastic traction measures per unit load: maximum of the area-averaged traction over patches of radius R, plus mean over the cheeks"""
    g=J.gi; k=J.kind[g]; tr=J.tractions(D); tr[:,2]=np.maximum(tr[:,2],0); A=J.A[g]; p=J.pX[g]; par=np.char.endswith(k.astype(str),'_rail'); e=np.hypot(np.hypot(tr[:,0],tr[:,1]),tr[:,2]); out={}
    for nm,sel in(('post',~par),('rail',par)):
        if not sel.any(): continue
        q,t,a=p[sel],tr[sel],A[sel]; nv=J.nv[g][sel]; d=np.linalg.norm(q[:,None]-q[None],axis=2); same=(nv@nv.T)>.5; o={}
        for R in RADII:
            w=((d<=R)&same)*a; v=(w@t)/w.sum(1)[:,None]; m=np.linalg.norm(v,axis=1); o[f'R{R:g}']=float(m.max())
        ch=np.isin(k[sel],('cheek','cheek_rail')); o['point']=float(e[sel].max()); o['mean_abs']=float((np.linalg.norm(t[ch],axis=1)*a[ch]).sum()/a[ch].sum()); o['rms']=float(np.sqrt(((t[ch]**2).sum(1)*a[ch]).sum()/a[ch].sum())); out[nm]=o
    return out
def loadvec(J,t): 
    v=np.zeros(len(J.obs)); 
    for i,(k,nm) in enumerate(J.obs): v[i]=t['load'].get(nm,0.)
    return v
def one(t):
    J=pickle.load(open(RED/f"{t['model']}.pkl",'rb')); q=loadvec(J,t); el=J.path(q,elastic=True)['el']; rot=el['theta']/J.fac/1e3 if 'Mt' in t['load'] else None
    out=dict(id=t['id'],theta_per_Nm=rot,meas=patch_measures(J,el['D']),sec=J.mouth(el['D'],np.zeros(J.ng))[0].tolist(),peak={},ten={}); r=J.rails[0]
    for gf in GF:
        for pc in((PCAP,) if (gf!=.4 or t["group"] not in ("Kasal 2016 T","Bas 2024 bending","Kasal 2016 stretcher")) else (PCAP,1e9)):
            R=J.solve(q,S=S0,Gf=gf,pcap=pc); st=tenon_stress(r,R['sec'][:,0]); k=f'{gf:g}'+('' if pc<1e8 else '_nocrush'); out['peak'][k]=float(R['peak']); out['ten'][k]=[R['hist'][:,1].tolist(),st.tolist()]; out.setdefault('first',{})[k]=float(R['first'])
    return out
if __name__=='__main__' and sys.argv[1]=='run':
    p,n=int(sys.argv[2]),int(sys.argv[3])
    for i,t in list(enumerate(td.tests()))[::-1 if 'rev' in sys.argv else 1]:
        f=CAL/(t['id'].replace(' ','_')+'.json')
        if i%n!=p or f.exists(): continue
        while not (RED/f"{t['model']}.pkl").exists(): time.sleep(5)
        t0=time.time(); o=one(t); json.dump(o,open(f,'w')); print(t['id'],'test %.1f'%t['value'],{k:round(v,1) for k,v in o['peak'].items()},'%.0fs'%(time.time()-t0),flush=True)
if __name__=='__main__' and sys.argv[1]=='check':      # second and third step size for results that were stored from a single run
    p,n=int(sys.argv[2]),int(sys.argv[3])
    for i,t in enumerate(td.tests()):
        f=CAL/(t['id'].replace(' ','_')+'.json')
        if i%n!=p: continue
        o=json.load(open(f)); o.setdefault('checked',{}); J=pickle.load(open(RED/f"{t['model']}.pkl",'rb')); q=loadvec(J,t)
        for gf in GF[:2]:
            k=f'{gf:g}'
            if k in o['checked']: continue
            lam,st=o['ten'][k]; old=o['peak'][k]; R=J.solve(q,S=S0,Gf=gf,pcap=PCAP,first=dict(peak=old,hist=None)); o['checked'][k]=[round(x,2) for x in R['runs']]
            if R.get('hist') is not None: s_=tenon_stress(J.rails[0],R['sec'][:,0]); o['peak'][k]=float(R['peak']); o['ten'][k]=[R['hist'][:,1].tolist(),s_.tolist()]
        json.dump(o,open(f,'w')); print(t['id'],o['checked'],flush=True)
