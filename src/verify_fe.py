"""Verification of the solid FE code (ofe.py) and of the condensed joint model (joint_core.py).
1 patch test, 2 cantilever against Timoshenko theory, 3 same linear joint in CalculiX and ofe.py, 4 same joint WITH shoulder contact in both codes,
5 condensed model against the merged-mesh model.   Output: fea/joint/verification.json.   usage: verify_fe.py [1 2 3 4 5]"""
import os; [os.environ.setdefault(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,json,pathlib,subprocess,time
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); WD=HERE.parent/'fea/joint'; WD.mkdir(parents=True,exist_ok=True)
import numpy as np, gmsh, ofe, joint_core as jc, joint_fe as jf
def block(L,b,h,lc,jitter=0):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); gmsh.model.occ.addBox(0,0,0,L,b,h); gmsh.model.occ.synchronize(); gmsh.option.setNumber('Mesh.MeshSizeMin',lc); gmsh.option.setNumber('Mesh.MeshSizeMax',lc)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2); tg,co,_=gmsh.model.mesh.getNodes(); N=np.zeros((int(tg.max())+1,3)); N[tg.astype(int)]=co.reshape(-1,3); _,_,en=gmsh.model.mesh.getElements(3); e=en[0].reshape(-1,10).astype(int)[:,[0,1,2,3,4,5,6,7,9,8]]; gmsh.finalize()
    X,(e,),_=ofe.compact(N,[e]); return X,e
def rotmat(a,b): ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b); return np.array([[ca,sa,0],[-sa,ca,0],[0,0,1.]])@np.array([[cb,0,-sb],[0,1,0],[sb,0,cb]])
def patch():
    X,e=block(40,30,20,11.); R=rotmat(.5,.3); C=ofe.cmat(jc.ASH_RT); m=ofe.Model(X,[(e,R,C)]); G=np.array([[1.,.3,-.2],[.1,-.6,.4],[.25,.15,.5]])*1e-3; ub=X@G.T
    b=np.where((abs(X-X.min(0))<1e-6).any(1)|(abs(X-X.max(0))<1e-6).any(1))[0]; bd=(b[:,None]*3+[0,1,2]).ravel(); fr=np.setdiff1d(np.arange(m.n),bd); import scipy.sparse.linalg as sl
    u=np.zeros(m.n); u[bd]=ub.ravel()[bd]; u[fr]=sl.spsolve(m.K[fr][:,fr].tocsc(),-(m.K[fr][:,bd]@u[bd])); m.u=u; S,_,_=m.stress(0)
    E=(G+G.T)/2; g=np.array([E[0,0],E[1,1],E[2,2],2*E[0,1],2*E[0,2],2*E[1,2]]); ex=C@ofe.rot(R)@g; r=dict(interior_nodes=int(len(fr)/3),max_rel_disp_error=float(abs(u-ub.ravel()).max()/abs(ub).max()),max_rel_stress_error=float(abs(S-ex).max()/abs(ex).max())); print('1 patch test',r); return r
def cantilever():
    out=[]; L,s,P=340.,30.,100.; m=jc.ASH; I=s**4/12; th=P*L**3/(3*m['EL']*I)+P*L/(5/6*m['GLR']*s*s); sg=P*(L-L/2)*(s/2)/I
    for lc in(15.,10.):
        X,e=block(L,s,s,lc); md=ofe.Model(X,[(e,np.eye(3),ofe.cmat(m))]); end=np.where(abs(X[:,0]-L)<1e-6)[0]; F=np.zeros(md.n); F[end*3+1]=-P/len(end); fx=np.where(abs(X[:,0])<1e-6)[0]; u=md.solve(F,(fx[:,None]*3+[0,1,2]).ravel()); S,p,_=md.stress(0)
        k=(abs(p[...,0]-L/2)<25)&(abs(p[...,1]-s/2)>9); fit=np.linalg.lstsq(((L-p[...,0][k])*(p[...,1][k]-s/2)*P/I)[:,None],S[...,0][k],rcond=None)[0][0]
        out.append(dict(lc=lc,dof=int(md.n),tip_mm=float(-u[end*3+1].mean()),timoshenko_mm=th,tip_ratio=float(-u[end*3+1].mean()/th),bending_stress_ratio=float(fit))); print('2 cantilever',out[-1])
    return out
def ccx(tag,X,groups,F,fixed,contact=None,mat=None):
    names=['G%d'%i for i in range(len(groups))]; orient={tuple(np.round(R.ravel(),6)):i for i,R in enumerate(g[1] for g in groups)}
    with open(WD/f'{tag}.inp','w') as f:
        f.write('*NODE,NSET=NALL\n'+''.join('%d,%.9g,%.9g,%.9g\n'%(i+1,*p) for i,p in enumerate(X))); k=1; start=[]
        for nm,(e,R,_) in zip(names,groups):
            start.append(k); f.write(f'*ELEMENT,TYPE=C3D10,ELSET={nm}\n'+''.join('%d,'%(k+i)+','.join(map(str,r+1))+'\n' for i,r in enumerate(e))); k+=len(e); f.write('*ORIENTATION,NAME=O%s\n%g,%g,%g,%g,%g,%g\n'%(nm,*R[0],*R[1]))
        f.write(jf.ortho_card('WOOD',mat)); f.write(''.join(f'*SOLID SECTION,ELSET={n},MATERIAL=WOOD,ORIENTATION=O{n}\n' for n in names)); f.write('*BOUNDARY\n'+''.join('%d,%d,%d\n'%(d//3+1,d%3+1,d%3+1) for d in fixed))
        if contact: 
            sl,ms=contact; f.write('*SURFACE,NAME=SR\n'+''.join('%d,S%d\n'%(start[g]+i,k) for g,i,k in sl)+'*SURFACE,NAME=SP\n'+''.join('%d,S%d\n'%(start[g]+i,k) for g,i,k in ms)+'*SURFACE INTERACTION,NAME=C\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n2e4\n*CONTACT PAIR,INTERACTION=C,TYPE=SURFACE TO SURFACE\nSR,SP\n')
        f.write('*STEP%s\n*STATIC,SOLVER=SPOOLES\n%s\n*CLOAD\n'%(',INC=60' if contact else '','0.25,1.' if contact else '1.,1.')+''.join('%d,%d,%.10g\n'%(d//3+1,d%3+1,F[d]) for d in np.where(F!=0)[0])); f.write('*NODE PRINT,NSET=NALL\nU\n'+''.join(f'*EL PRINT,ELSET={n}\nS\n' for n in names)+'*END STEP\n')
    t=time.time(); r=subprocess.run(['ccx',tag],cwd=WD,env=dict(os.environ,OMP_NUM_THREADS='1'),capture_output=True,text=True); txt=open(WD/f'{tag}.dat').read()
    if 'displacements' not in txt: print(r.stdout[-1500:]); raise SystemExit('ccx failed')
    i=txt.rindex('displacements'); body=txt[i:]; u=np.zeros(len(X)*3); S=[[] for _ in names]; cur=None
    for ln in body.split('\n')[1:]:
        q=ln.split()
        if 'stresses' in ln: cur=names.index(ln.split('for set ')[1].split()[0].upper())
        elif len(q)==4 and cur is None: u[int(q[0])*3-3:int(q[0])*3]=list(map(float,q[1:]))
        elif len(q)>=8 and cur is not None: S[cur].append(list(map(float,q[2:8])))   # printed in the local L,R,T system
    for ext in('inp','dat','frd','sta','cvg','12d'): (WD/f'{tag}.{ext}').unlink(missing_ok=True)
    out=[]
    for s_,(e,R,_) in zip(S,groups):   # CalculiX integration point order 4,1,2,3 -> ofe order; CalculiX uses T = L x R, so shear signs flip for a left-handed R matrix
        a=np.array(s_).reshape(-1,4,6)[:,[1,2,3,0]]; a[...,4:]*=np.sign(np.linalg.det(R)); out.append(a)
    return u,out,time.time()-t
def joint_mesh(lc,T=10.,H=24.,LEN=23.,OFF=0.):
    N,E=jf.mesh(T,H,LEN,OFF,lc,None,hlo=3.); x0=15.; eps=1e-6; rt=set(E['rail'][1].ravel()); tt=set(E['tenon'][1].ravel()); pt=set(E['post'][1].ravel()); mx=max(N); sh=[n for n in rt&pt if abs(N[n][0]-x0)<eps and n not in tt]; mp=np.arange(mx+1); pair=[]
    for i,n in enumerate(sh): mp[n]=mx+1+i; N[mx+1+i]=N[n]; pair.append((mx+1+i,n))
    X,(ep,er,et),m2=ofe.compact(N,[mp[E['post'][1]],E['rail'][1],E['tenon'][1]]); g=[(ep,jc.R_POST,ofe.cmat(jc.ASH_RT)),(er,jc.R_X,ofe.cmat(jc.ASH_RT)),(et,jc.R_X,ofe.cmat(jc.ASH_RT))]
    return X,g,np.array([m2[a] for a,_ in pair]),np.array([m2[b] for _,b in pair])
def loads(X,md,M=1000.):
    xe=X[:,0].max(); end=np.where(abs(X[:,0]-xe)<1e-6)[0]; y=X[end,1]; F=np.zeros(md.n); F[end*3]=-M*y/(y*y).sum(); fx=np.where((abs(X[:,1]-X[:,1].min())<1e-6)|(abs(X[:,1]-X[:,1].max())<1e-6))[0]; return F,(fx[:,None]*3+[0,1,2]).ravel(),end
def rotation(X,u,end): return float(-np.polyfit(X[end,1],u.reshape(-1,3)[end,0],1)[0])
VM=lambda S: np.sqrt((S**2)[...,:3].sum(-1)+2*(S**2)[...,3:].sum(-1))
def cross(contact=False,lc=5.):
    X,g,na,nb=joint_mesh(lc); md=ofe.Model(X,g); F,fixed,end=loads(X,md); con=None
    if contact:      # contact area by surface quadrature at mid-side nodes, as in joint_core
        fac=lambda el: [(i,k) for i,r in enumerate(el) for k,f in enumerate(jf.FACE) if all(abs(X[r[j],0]-15)<1e-6 for j in f)]; MID=[(4,5,6),(4,8,7),(5,9,8),(6,7,9)]; fr=fac(g[1][0]); fp=fac(g[0][0]); ar={}
        for i,k in fr:
            r=g[1][0][i]; p=X[r[list(jf.FACE[k])]]; a=np.linalg.norm(np.cross(p[1]-p[0],p[2]-p[0]))/2
            for q in range(4,10):
                if abs(X[r[q],0]-15)<1e-6 and any(np.allclose(X[r[q]],(X[r[m]]+X[r[n]])/2,atol=1e-6) for m,n in((jf.FACE[k][0],jf.FACE[k][1]),(jf.FACE[k][1],jf.FACE[k][2]),(jf.FACE[k][0],jf.FACE[k][2]))): ar[r[q]]=ar.get(r[q],0)+a/3
        keep=[i for i,b in enumerate(nb) if b in ar]; con=(na[keep],nb[keep],np.tile([1.,0,0],(len(keep),1)),np.array([ar[nb[i]] for i in keep]))
    t=time.time(); u=md.solve(F,fixed,contact=con,kc=2e4); to=time.time()-t; Sm=[md.stress(i)[0] for i in range(3)]; uc,Sc,tc=ccx('verif_contact' if contact else 'verif_linear',X,g,F,fixed,contact=([(1,i,k+1) for i,k in fr],[(0,i,k+1) for i,k in fp]) if contact else None,mat=jc.ASH_RT)
    rr=dict(dof=int(md.n),load='1 N.m strong axis',rotation_ofe=rotation(X,u,end),rotation_ccx=rotation(X,uc,end),disp_rel_L2_diff=float(np.linalg.norm(u-uc)/np.linalg.norm(u)),t_ofe=round(to,1),t_ccx=round(tc,1))
    # all six components at every integration point, material axes, same integration points in both codes
    for i,nm in enumerate(('post','rail','tenon')):
        a,b=VM(Sm[i]),VM(Sc[i]); rr[f'stress_{nm}_rel_L2_diff']=float(np.linalg.norm(Sm[i]-Sc[i])/np.linalg.norm(Sm[i])); rr[f'stress_{nm}_max_ofe']=float(a.max()); rr[f'stress_{nm}_max_ccx']=float(b.max())
    print('4 contact' if contact else '3 linear',rr); return rr,(X,g,md,u,end)
def condensed(lc=5.):
    """same linear joint: merged mesh against separate bodies + stiff glue springs, shoulder without contact"""
    X,g,na,nb=joint_mesh(lc); md=ofe.Model(X,g); F,fixed,end=loads(X,md); u=md.solve(F,fixed); th=rotation(X,u,end); u2=md.solve(F,fixed,contact=(na,nb,np.tile([1.,0,0],(len(na),1)),np.full(len(na),660/len(na))),kc=2e4); th2=rotation(X,u2,end); out=[]
    post=dict(w=30.,b=30.,y0=-85.,y1=85.); r=dict(dir='x',sgn=1,b=30.,h=30.,yc=0.,T=10.,H=24.,LO=3.,LEN=23.,MD=24.,OFF=0.,lr=130.)
    for ks,kn,half in((1e6,1e6,False),(1e6,1e6,True),(*jc.kglue(),True)):
        J=jc.Joint(post,[r],lc=lc,mat=jc.ASH_RT,half=half,glue=(ks,kn),shoulder='open'); J2=jc.Joint(post,[r],lc=lc,mat=jc.ASH_RT,half=half,glue=(ks,kn)); q=J.lv(Mt=1.); a=(q@J.AFF@q)*1e3/J.fac; e=J2.path(J2.lv(Mt=1.),elastic=True)['el']['theta']*1e3/J2.fac
        out.append(dict(ks=ks,half=half,rotation_open=float(a),ratio_open=float(a/th),rotation_contact=float(e),ratio_contact=float(e/th2)))
    r=dict(merged_open=th,merged_contact=th2,condensed=out); print('5 condensed',json.dumps(r,indent=1)); return r
if __name__=='__main__':
    todo=sys.argv[1:] or list('12345'); fn=WD/'verification.json'; res=json.load(open(fn)) if fn.exists() else {}
    if '1' in todo: res['patch_test']=patch()
    if '2' in todo: res['cantilever']=cantilever()
    if '3' in todo: res['calculix_linear']=cross()[0]
    if '4' in todo: res['calculix_contact']=cross(True)[0]
    if '5' in todo: res['condensed_vs_merged']=condensed()
    json.dump(res,open(fn,'w'),indent=1); print('written fea/joint/verification.json')
