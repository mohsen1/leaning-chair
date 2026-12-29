"""Capacity, stiffness, failure checks and utilisation of the real chair joints with the calibrated cohesive model.
usage: joint_capacity.py pure [model ...] | shear [model ...] | cases [part nparts] | levels   (needs fea/joint/red/real_v1_*.pkl from joint_real.py and fea/joint/calibration.json from joint_fit.py)"""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,json,csv,pickle,pathlib,time
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); FEA=HERE.parent/'fea'; OUT=FEA/'joint'
import numpy as np, joint_core as jc, joint_real as jr, joint_calib as cal, joint_loads as jl
def params():
    p=json.load(open(OUT/'calibration.json'))['ash_design']; return p
def loadq(J,vecs):
    """vecs: {joint id: 6-vector} -> load vector of the model"""
    q=np.zeros(len(J.obs))
    for i,(k,nm) in enumerate(J.obs):
        v=vecs.get(J.ids[k]); q[i]=0 if v is None else v[jl.COMP.index(nm)]
    return q
def edge_forces(J,D,d,k):
    """compressive resultants of the rounded top and bottom edges of tenon k on the post (N): what tries to push the short grain off"""
    tr=J.tractions(D,d); g=J.gi; i=(J.rail[g]==k)&(J.kind[g]=='edge'); r=J.rails[k]; yc=r['yc']-r['h']/2+r['LO']+r['H']/2; f=np.maximum(-tr[:,2],0)*J.A[g]*abs(J.nv[g][:,1])/J.fac; top=J.pX[g][:,1]>yc; return float(f[i&top].sum()),float(f[i&~top].sum())
def fail(J,q,p):
    """cohesive failure load factor and the nominal tenon rupture factor for load vector q; the smaller governs"""
    R=J.solve(q,S=p['S'],Gf=p['Gf'],pcap=p['pcap']); lam=R['hist'][:,1]; n=int(np.argmax(lam)); best=(R['peak'],'glue line / wood next to it'); ten=[]
    for k,r in enumerate(J.rails):
        st=cal.tenon_stress(r,R['sec'][:,k]); i=np.argmax(st>=p['MOR']) if (st>=p['MOR']).any() else None
        if i is not None:
            x=lam[:i+1].max() if i else lam[0]*p['MOR']/st[0]
            if x<best[0]: best=(float(x),'tenon rupture')
        ten.append(float(st[:n+1].max()))
    return best,R,ten
def beam_corr(J,k,strong=True):
    """rotation of the ideal beam parts of the FE model per N.mm (rail length lr, post segment), to be removed from the total"""
    EI=jc.ASH['EL']*30**4/12; r=J.rails[k]; a=-J.post['y0']; post=a/(8*EI) if J.post.get('fix_top',True) else a/EI
    if not strong: G=(jc.ASH['GLR']+jc.ASH['GLT'])/2; Jt=.1406*30**4; post=a/(2*G*Jt) if J.post.get('fix_top',True) else a/(G*Jt)
    return r['lr']/EI+post
def wood(J,q,lam,R,p):
    """averaged (3 mm radius) wood stresses in the post at load factor lam of an elastic state"""
    el=R['el']; r=np.zeros(3*J.ng+J.nc); r[3*J.ng:]=el['p']*J.A[J.ci]*lam; s=jr.post_stress(J,q,lam,r); s90=(s[:,1]+s[:,2])/2+np.hypot((s[:,1]-s[:,2])/2,s[:,5]); return dict(t90=float(s90.max()),tauL=float(np.hypot(s[:,3],s[:,4]).max()),tauR=float(abs(s[:,5]).max()),c90=float(-(np.minimum(s[:,1],s[:,2])).min()))
def keep_rows(f,names):
    return [r for r in csv.DictReader(open(OUT/f)) if r['model'] not in names] if names and (OUT/f).exists() else []
def pure(*names):
    p=params(); rows=keep_rows('capacity_pure.csv',names)
    for name,ids in jr.MODELS.items():
        if names and name not in names: continue
        J=jr.reduce_one('v1_'+name,ids)
        for k,jid in enumerate(ids):
            for lab,v in(('strong, top compressed (+)',[0,0,0,0,1e3,0]),('strong, bottom compressed (-)',[0,0,0,0,-1e3,0]),('weak (+)',[0,0,0,0,0,1e3]),('weak (-)',[0,0,0,0,0,-1e3]),('withdrawal',[1.,0,0,0,0,0])):
                q=loadq(J,{jid:np.array(v,float)}); (lam,mode),R,ten=fail(J,q,p); el=R['el']; b=R['best']; kth=None
                if 'withdrawal' not in lab:
                    th=el['theta']/1e6; kth=1/(th-beam_corr(J,k,'strong' in lab))
                    # initial stiffness and secant stiffness at 40 % of the peak are equal within the solver tolerance (linear up to there)
                et,eb=edge_forces(J,b['D'],b['d'],k); w=wood(J,q,min(lam,R['peak']),R,p); Nsh=float((b['r'][3*J.ng:][J.rail[J.ci]==k]).sum())
                rows.append(dict(model=name,joint=jid,load=lab,capacity=round(lam,2) if kth else round(lam),mode=mode,runs=' '.join('%.4g'%x for x in R['runs']),glue_line_peak=round(R['peak'],2),first_softening=round(R['first'],2),tenon_edge_stress=round(ten[k],1),k_fe_Nmm_rad=None if kth is None else float('%.4g'%kth),shoulder_force_N=round(Nsh),edge_top_N=round(et),edge_bottom_N=round(eb),**{a:round(v,2) for a,v in w.items()})); print(rows[-1],flush=True)
    with open(OUT/'capacity_pure.csv','w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
def shear(*names):
    """torsion and shear alone; a shear force at the shoulder plane needs no moment there"""
    p=params(); rows=keep_rows('capacity_shear.csv',names)
    for name,ids in jr.MODELS.items():
        if names and name not in names: continue
        J=jr.reduce_one('v1_'+name,ids)
        for jid in ids:
            for lab,v in(('torsion',[0,0,0,1e3,0,0]),('shear up (+)',[0,1.,0,0,0,0]),('shear down (-)',[0,-1.,0,0,0,0]),('shear sideways',[0,0,1.,0,0,0])):
                (lam,mode),R,t=fail(J,loadq(J,{jid:np.array(v,float)}),p); rows.append(dict(model=name,joint=jid,load=lab,capacity=round(float(lam),1),mode=mode)); print(rows[-1],flush=True)
            with open(OUT/'capacity_shear.csv','w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
def pure_table():
    T={}
    for r in csv.DictReader(open(OUT/'capacity_shear.csv')): T.setdefault((r['model'],r['joint']),{})[r['load']]=float(r['capacity'])
    for r in csv.DictReader(open(OUT/'capacity_pure.csv')): T.setdefault((r['model'],r['joint']),{})[r['load']]=float(r['capacity'])
    return T
def linear(v,c):
    """simple sum of the single-load use factors (pull-out, strong axis, weak axis, torsion, shear); used to skip lightly loaded joints and compared with the full model"""
    g=lambda s: c[s]; return max(v[0],0)/g('withdrawal')+(v[4]/1e3/g('strong, top compressed (+)') if v[4]>0 else -v[4]/1e3/g('strong, bottom compressed (-)'))+(v[5]/1e3/g('weak (+)') if v[5]>0 else -v[5]/1e3/g('weak (-)'))+abs(v[3])/1e3/g('torsion')+(v[1]/g('shear up (+)') if v[1]>0 else -v[1]/g('shear down (-)'))+abs(v[2])/g('shear sideways')
def cases(part=0,n=1,limit=.35):
    """failure load factor of every joint under the complete set of end forces of every load case (all forces grow together)"""
    p=params(); L=jl.all_cases(); rows=[]; models=jr.MODELS; cache={}; PT=pure_table()
    for ic,(c,d) in enumerate(L.items()):
        if ic%n!=part: continue
        done={}
        for jid,(m,ref) in jr.SAME.items():
            if m not in cache: cache[m]=jr.reduce_one('v1_'+m,models[m])
            J=cache[m]; ul=linear(d[jid],PT[(m,ref)]); pair=m in('FL','RL'); um=max(linear(d[i],PT[(m,i)]) for i in models[m]) if pair else ul
            if um<limit: lam,mode=1/max(ul,1e-6),'linear sum'
            elif pair:       # both rails of a shared corner act together
                if m not in done: done[m]=fail(J,loadq(J,{i:d[i] for i in models[m]}),p)[0]
                lam,mode=done[m]
            else: lam,mode=fail(J,loadq(J,{ref:d[jid]}),p)[0]
            v=d[jid]; rows.append(dict(case=c,joint=jid,N=round(v[0]),Vy=round(v[1]),Vt=round(v[2]),T_Nm=round(v[3]/1e3,2),M_strong_Nm=round(v[4]/1e3,2),M_weak_Nm=round(v[5]/1e3,2),use_linear_sum=round(ul,3),use_mean=round(1/lam,3),mode=mode))
        print(c,{r['joint']:(r['use_mean'],r['use_linear_sum']) for r in rows if r['case']==c and r['mode']!='linear sum'},flush=True)
        with open(OUT/f'load_factors_{part}.csv','w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
def levels(*names):
    """strong-axis strength at the bond level of each laboratory, and sensitivity to the bearing limit, softening energy, species factor and tenon strength"""
    p=params(); cj=json.load(open(OUT/'calibration.json')); c=cj['chosen']['campaign_factor']; tight=float(np.sqrt(c['Haj']*c['Bas'])); rows=list(csv.DictReader(open(OUT/'capacity_levels.csv'))) if (OUT/'capacity_levels.csv').exists() else []; have={(r['model'],r['joint'],r['level']) for r in rows};      # finished rows are kept; delete the csv to recompute
    sc=lambda f,**k: {**p,'S':p['S']*f,'Gf':p['Gf']*f*f,**k}
    L=[('base: Kasal level (slip fit, PVAc)',p),('Derikvand level',sc(c['Der'])),('tight-fit level (Hajdarevic, Bas)',sc(tight)),('tight fit, bearing limit +50 %',sc(tight,pcap=p['pcap']*1.5)),('bearing limit +20 %',{**p,'pcap':p['pcap']*1.2}),('bearing limit -20 %',{**p,'pcap':p['pcap']*.8}),('softening energy x2',{**p,'Gf':p['Gf']*2}),*[(f'other fit of equal quality: S {g["S"]}, Gf {g["Gf"]}',{**p,'S':g['S'],'Gf':g['Gf']}) for g in cj['groups']['Kasal 2015+2016'].values() if g['S']!=p['S']],('bond of ash 20 % weaker',sc(.8)),('bond of ash 20 % stronger',sc(1.2))]
    for name,ids in jr.MODELS.items():
        if names and name not in names: continue
        J=jr.reduce_one('v1_'+name,ids)
        for jid in ids:
            for lab,q_ in L:
                if (name!='A' and not lab.startswith('tight-fit')) or (name,jid,lab) in have: continue
                o={}
                for s,sg in(('+',1),('-',-1)): (lam,mode),R,t=fail(J,loadq(J,{jid:np.array([0,0,0,0,sg*1e3,0.])}),q_); o['M'+s]=round(float(lam),1); o['mode'+s]=mode
                rows.append(dict(model=name,joint=jid,level=lab,**o)); print(rows[-1],flush=True)
            with open(OUT/'capacity_levels.csv','w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
if __name__=='__main__':
    a=sys.argv[1:]; cases(*map(int,a[1:3])) if a[0]=='cases' else dict(pure=pure,shear=shear,levels=levels)[a[0]](*a[1:])
