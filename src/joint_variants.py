"""Hidden-joint variants (outside unchanged).  Strong-axis capacity in both directions with the calibrated cohesive model.
usage: joint_variants.py [reduce | fresh | critical] -> fea/joint/variants.csv"""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,csv,pathlib
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); OUT=HERE.parent/'fea/joint'
import numpy as np, joint_core as jc, joint_real as jr, joint_capacity as cap, joint_loads as jl
A,B=['P06R'],['P07L']; F=lambda **k: {'*':k}
def ten(T=10.,H=24.,L=23.,LO=None,**k): return F(T=T,H=H,LO=(30.-H)/2 if LO is None else LO,LEN=L,MD=L+1.,**k)
V=[ # name, model ids, overrides, Joint kwargs, note
 ('A base 10x24x23',A,None,{},'joinery v1'),
 ('A length 20',A,ten(L=20.),{},'blind wall 9 mm'),('A length 25',A,ten(L=25.),{},'blind wall 4 mm'),
 ('A height 20',A,ten(H=20.),{},''),('A height 22',A,ten(H=22.),{},''),('A height 26',A,ten(H=26.),{},'2 mm shoulders top and bottom'),
 ('A thickness 8',A,ten(T=8.),{},'side walls 11 mm'),('A thickness 12',A,ten(T=12.),{},'side walls 9 mm'),
 ('A shoulder gap',A,None,dict(shoulder='open'),'shoulder does not touch: bad fit'),
 ('A shoulder glued',A,None,dict(shoulder='glued'),'glue on the shoulder, end grain to side grain'),
 ('A clearance 0.05',A,None,dict(glue=jc.kglue(.025)),'total, thickness direction'),('A clearance 0.20',A,None,dict(glue=jc.kglue(.10)),''),('A clearance 0.30',A,None,dict(glue=jc.kglue(.15)),''),
 ('A best 12x26x25',A,ten(T=12.,H=26.,L=25.),{},'largest hidden tenon: side walls 9 mm, blind wall 4 mm'),('A 12x26x23',A,ten(T=12.,H=26.),{},'side walls 9 mm, blind wall 6 mm'),
 ('A edges unglued',A,None,dict(edges=False),'only the flat cheeks bonded'),
 ('B base 10x20x23',B,None,{},'joinery v1, 7 mm cover'),('B length 25',B,ten(H=20.,L=25.,LO=3.),{},''),('B height 22',B,ten(H=22.,LO=3.),{},'5 mm cover'),('B height 22 low',B,ten(H=22.,LO=2.),{},'6 mm cover, 2 mm lower shoulder'),('B best 12x22x25',B,ten(T=12.,H=22.,L=25.,LO=3.),{},'5 mm cover, blind wall 4 mm'),('B 12x22x23',B,ten(T=12.,H=22.,LO=3.),{},'5 mm cover'),('B shoulder glued',B,None,dict(shoulder='glued'),''),
 ('FL v1',['P05L','P08f'],None,{},'corner front left: 23 + 13.5 mm'),
 ('FL interlocked',['P05L','P08f'],{'P05L':dict(LEN=13.5,MD=14.,FG=('up',23.,24.)),'P08f':dict(FG=('lo',23.,24.))},{},'both 13.5 mm full height + 23 mm half height'),
 ('FL thin 8 mm',['P05L','P08f'],{'P05L':dict(T=8.,OFF=5.),'P08f':dict(T=8.,OFF=-5.,LEN=15.5,MD=16.)},{},'8 mm tenons, 6 mm side walls, short tenon 15.5'),
 ('RL v1',['P08r','P06L'],None,{},'corner rear left: 23 + 13.5 mm'),
 ('RL interlocked',['P08r','P06L'],{'P08r':dict(LEN=13.5,MD=14.,FG=('up',23.,24.)),'P06L':dict(FG=('lo',23.,24.))},{},''),
]
def build(name,ids,ov,kw): return jr.reduce_one('var_'+name.replace(' ','_'),ids,ov,lc=5.5,obs=False,half=len(ids)==1,**kw)
if __name__=='__main__' and sys.argv[1:]==['reduce']:
    for name,ids,ov,kw,note in V: build(name,ids,ov,kw)
elif __name__=='__main__' and sys.argv[1:]==['critical']:      # the hardest worked joints under their full end forces (moment, pull, shear, torsion), full models
    p=cap.params(); L=jl.all_cases(); c=cap.json.load(open(OUT/'calibration.json'))['chosen']['campaign_factor']; f=float(np.sqrt(c['Haj']*c['Bas'])); pt={**p,'S':p['S']*f,'Gf':p['Gf']*f*f}; rows=[]
    for name,ov,lev in(('v1 10x24x23',None,p),('12x26x23',ten(T=12.,H=26.),p),('12x26x25',ten(T=12.,H=26.,L=25.),p),('v1 10x24x23, tight-fit bond',None,pt),('12x26x23, tight-fit bond',ten(T=12.,H=26.),pt)):
        J=jr.reduce_one('full_'+name.split(',')[0].replace(' ','_'),A,ov,lc=5.5,obs=False)
        for cs,t in(('S2','P09r'),('D1','P09r'),('U2','P09r'),('S2','P11r')):
            k=next(x for x in L if x.startswith(cs)); (lam,mode),R,_=cap.fail(J,cap.loadq(J,{'P06R':L[k][t]}),lev); rows.append(dict(tenon=name,case=k,joint=jr.JO[t]['id'],use_mean=round(1/float(lam),3),mode=mode)); print(rows[-1],flush=True)
    with open(OUT/'critical_joint_variants.csv','w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
elif __name__=='__main__':
    p=cap.params(); f=OUT/'variants.csv'; rows=list(csv.DictReader(open(f))) if f.exists() and 'fresh' not in sys.argv else []; have={r['variant'] for r in rows}      # finished variants are kept; 'fresh' recomputes all
    for name,ids,ov,kw,note in V:
        if name in have: continue
        J=build(name,ids,ov,kw)
        for jid in ids:
            r=dict(variant=name,joint=jid,note=note)
            for lab,s in(('M_plus',1.),('M_minus',-1.)):
                pp=dict(p)
                if kw.get('shoulder')=='glued': n=J.ng; pp['S']=np.where(J.shg,p['S_shoulder'],p['S']); pp['Gf']=np.where(J.shg,p['Gf_shoulder'],p['Gf'])
                q=cap.loadq(J,{jid:np.array([0,0,0,0,1e3*s,0])}); (lam,mode),R,t=cap.fail(J,q,pp); r[lab]=round(lam,1); r['mode'+lab[1:]]=mode; r['glue'+lab[1:]]=round(R['peak'],1); r['tenon_stress'+lab[1:]]=round(max(t),0)
                th=R['el']['theta']/J.fac/1e6; r['k_fe'+lab[1:]]=float('%.4g'%(1/(th-cap.beam_corr(J,ids.index(jid)))))
            rows.append(r); print(r,flush=True)
            with open(OUT/'variants.csv','w',newline='') as f: w=csv.DictWriter(f,rows[0]); w.writeheader(); w.writerows(rows)
