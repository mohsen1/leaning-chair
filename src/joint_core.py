"""Reduced-order model of a glued mortise-and-tenon joint (T joint, L joint, or three-way corner). N, mm, MPa.

Each wood part (post, rail with integral tenon, optional loose tenon) is a separate orthotropic C3D10 body (ofe.py).
Bodies are connected ONLY by - glue interfaces on the cheeks and rounded edges (zero-thickness springs ks, kn = glue line stiffness)
                             - the shoulder: unilateral, frictionless contact with an optional bearing cap.
Integration of all interfaces: mid-side nodes of the 6-node surface triangles (exact for quadratics).
The large elastic problem is factorised once; its flexibility is condensed to the interface points. Contact and damage of the glue
line are then solved on small dense matrices (class Reduced), for any combination of rail-end forces.

Local axes: post along y, centred on x = z = 0.  Rail k leaves in direction 'x' or 'z' with sign sgn.
Rail load vector at the SHOULDER plane, rail cross-section centre: [N, Vy, Vt, T, Mt, My]
  N axial (+ = pull out), Vy up, Vt along the third axis, T torsion, Mt = strong-axis bending (about the third axis,
  + = rail end pushed UP, i.e. bottom of the joint opens... see SIGN below), My = weak-axis bending (about y)."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('MKL_NUM_THREADS','1')
import numpy as np, scipy.sparse as sp, scipy.linalg as sla, pypardiso, gmsh, time, itertools
import warnings, ofe
warnings.filterwarnings('ignore',message='An ill-conditioned')
def lin_factory(C):
    def lin(M,B,a,c):
        with warnings.catch_warnings():
            warnings.simplefilter('error',sla.LinAlgWarning)
            try: return sla.solve(M,B.astype(np.float32),check_finite=False).astype(float)
            except (sla.LinAlgWarning,sla.LinAlgError):
                Q=-C[np.ix_(a,a)]*c[a]; Q[np.diag_indices(len(a))]+=1; 
                try: return np.linalg.solve(Q,B)
                except np.linalg.LinAlgError: Q[np.diag_indices(len(a))]+=1e-6; return np.linalg.solve(Q,B)
    return lin
# --- elastic constants -------------------------------------------------------------------------------------------------
ASH_RT=dict(EL=13000.,ER=1500.,ET=820.,GLR=1340.,GLT=890.,GRT=270.,nLR=.30,nLT=.52,nRT=.70)      # research/material_ash.json
BEECH_RT=dict(EL=11553.,ER=2280.,ET=1160.,GLR=1640.,GLT=1080.,GRT=470.,nLR=.45,nLT=.45,nRT=.70)  # Kasal et al. 2016 (BioRes 11(3) 6836) table 1
def transverse_mean(m):
    """growth-ring direction is not controlled in the tests nor on the drawing: average R and T"""
    e=(m['ER']+m['ET'])/2; g=(m['GLR']+m['GLT'])/2; n=(m['nLR']+m['nLT'])/2
    return dict(EL=m['EL'],ER=e,ET=e,GLR=g,GLT=g,GRT=m['GRT'],nLR=n,nLT=n,nRT=.5)
ASH,BEECH=transverse_mean(ASH_RT),transverse_mean(BEECH_RT)
GLUE=dict(G=177.,E=460.,t=.05)   # PVAc, Kasal 2016 table 1; t = line thickness per side (total clearance 0.10 mm)
def kglue(t=None,G=None,E=None): t=t or GLUE['t']; return (G or GLUE['G'])/t,(E or GLUE['E'])/t
KC=2.0e4                         # contact penalty N/mm3
R_POST=np.array([[0,1.,0],[1,0,0],[0,0,1]]); R_X=np.eye(3); R_Z=np.array([[0,0,1.],[0,1,0],[1,0,0]])   # rows = L,R,T in global axes
def swapRT(R): return R[[0,2,1]]

def geometry(post,rails,lc,lmax=9.,half=False,dist=(2.5,45.)):
    """post dict(w (x), b (z), y0, y1); rails list of dict(dir,sgn,b,h,yc,T,H,LO,LEN,MD,OFF,lr[,LR,MDR]).  Returns bodies and interface triangles."""
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ
    def frame(r):   # (axis unit, third unit, shoulder coordinate)
        ax=np.array([1.,0,0]) if r['dir']=='x' else np.array([0,0,1.]); th=np.array([0,0,1.]) if r['dir']=='x' else np.array([1.,0,0]); return ax*r['sgn'],th,(post['w'] if r['dir']=='x' else post['b'])/2
    def P(r,s,y,t): a,th,x0=frame(r); return a*(x0+s)+np.array([0,y,0])+th*t       # s measured from the shoulder, outwards
    def stadium(r,s0,s1):
        q=r['T']/2; y0=r['yc']-r['h']/2+r['LO']; y1=y0+r['H']; c=r['OFF']; pt=lambda y,t: o.addPoint(*P(r,s0,y,t))
        p=[pt(y0+q,c-q),pt(y1-q,c-q),pt(y1-q,c+q),pt(y0+q,c+q),pt(y1-q,c),pt(y0+q,c),pt(y1,c),pt(y0,c)]
        l=[o.addLine(p[0],p[1]),o.addCircleArc(p[1],p[4],p[6]),o.addCircleArc(p[6],p[4],p[2]),o.addLine(p[2],p[3]),o.addCircleArc(p[3],p[5],p[7]),o.addCircleArc(p[7],p[5],p[0])]
        sf=o.addPlaneSurface([o.addCurveLoop(l)]); d=frame(r)[0]*(s1-s0); return [(k,t) for k,t in o.extrude([(2,sf)],*d) if k==3]
    def box(r,s0,s1):
        a=P(r,s0,r['yc']-r['h']/2,-r['b']/2); b=P(r,s1,r['yc']+r['h']/2,r['b']/2); lo=np.minimum(a,b); return [(3,o.addBox(*lo,*(np.maximum(a,b)-lo)))]
    def tenon(r,s0,s1,mort=False):
        """stadium tenon (or its mortise); option FG=(side,L2,M2): half-height finger that runs on past the crossing tenon"""
        t=stadium(r,s0,s1)
        if r.get('FG'):
            side,L2,M2=r['FG']; e=stadium(r,-(M2 if mort else L2),s1); ym=r['yc']-r['h']/2+r['LO']+r['H']/2; g=0. if mort else .15; lo,hi=(ym+g,ym+50) if side=='up' else (ym-50,ym-g)
            a=P(r,-100,lo,-50); b=P(r,100,hi,50); q=np.minimum(a,b); e=o.intersect(e,[(3,o.addBox(*q,*(np.maximum(a,b)-q)))])[0]; t=o.fuse(t,e)[0]
        return t
    pb=[(3,o.addBox(-post['w']/2,post['y0'],-post['b']/2,post['w'],post['y1']-post['y0'],post['b']))]; bodies=[]; owner=[]
    for k,r in enumerate(rails):
        pb=o.cut(pb,tenon(r,-r['MD'],0.,True))[0]; rb=box(r,0,r['lr'])
        if r.get('LR'): rb=o.cut(rb,stadium(r,0.,r['MDR']))[0]; bodies+=[rb,stadium(r,-r['LEN'],r['LR'])]; owner+=[('rail',k),('tenon',k)]
        else: rb=o.fuse(rb,tenon(r,-r['LEN'],0.))[0]; bodies.append(rb); owner.append(('rail',k))
    bodies=[pb]+bodies; owner=[('post',None)]+owner
    if half: big=[(3,o.addBox(-500,-500,0,1000,1000,500))]; bodies=[o.intersect(b,big,removeObject=True,removeTool=False)[0] for b in bodies]; o.remove(big,recursive=True)
    flat=[v for b in bodies for v in b]; out,mp=o.fragment(flat[:1],flat[1:]); o.synchronize(); vol={}; i=0
    for bi,b in enumerate(bodies):
        for v in b:
            for d,t in mp[i]: vol[t]=bi
            i+=1
    iface=[]
    for d,s in gmsh.model.getEntities(2):
        up=[vol[v] for v in gmsh.model.getAdjacencies(2,s)[0]]
        if len(up)==2 and up[0]!=up[1]: iface.append((s,tuple(sorted(up))))
    F=gmsh.model.mesh.field; F.add('Distance',1); F.setNumbers(1,'SurfacesList',[s for s,_ in iface]); F.setNumber(1,'Sampling',25); F.add('Threshold',2)
    for k,v in dict(InField=1,SizeMin=lc,SizeMax=lmax,DistMin=dist[0],DistMax=dist[1]).items(): F.setNumber(2,k,v)
    F.setAsBackgroundMesh(2)
    for k in('Mesh.MeshSizeExtendFromBoundary','Mesh.MeshSizeFromPoints','Mesh.MeshSizeFromCurvature'): gmsh.option.setNumber(k,0)
    gmsh.option.setNumber('Mesh.Algorithm3D',10); gmsh.option.setNumber('Mesh.RandomSeed',1); gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
    tg,co,_=gmsh.model.mesh.getNodes(); XN=np.zeros((int(tg.max())+1,3)); XN[tg.astype(int)]=co.reshape(-1,3); conn=[[] for _ in bodies]
    for v,bi in vol.items(): _,et,en=gmsh.model.mesh.getElements(3,v); conn[bi].append(en[0].reshape(-1,10).astype(int)[:,[0,1,2,3,4,5,6,7,9,8]])
    conn=[np.vstack(c) for c in conn]; tris=[]
    for s,(a,b) in iface: _,et,en=gmsh.model.mesh.getElements(2,s); tris.append((a,b,gmsh.model.getType(2,s),en[0].reshape(-1,6).astype(int)))
    gmsh.finalize(); return XN,conn,owner,tris

class Joint:
    def __init__(s,post,rails,lc=4.,mat=ASH,half=False,glue=None,shoulder='contact',edges=True,rot=False,keep=True,fix_ends=None,lmax=9.,verbose=False,mat_tenon=None,rs_shoulder=1.):
        """glue: list (per rail) or single (ks,kn). shoulder 'contact' | 'glued' (glue + contact) | 'open' (no contact at all).  rot: swap R and T."""
        t0=time.time(); XN,conn,owner,tris=geometry(post,rails,lc,half=half,lmax=lmax); s.post,s.rails,s.half,s.owner=post,rails,half,owner; f=.5 if half else 1.
        glue=glue or kglue(); X=[];groups=[];maps=[];n0=0; C=ofe.cmat(mat); Ct=ofe.cmat(mat_tenon) if mat_tenon else C
        for c,(kind,k) in zip(conn,owner):
            ids=np.unique(c); m=-np.ones(len(XN),int); m[ids]=np.arange(len(ids))+n0; n0+=len(ids); X.append(XN[ids]); maps.append(m)
            R=R_POST if kind=='post' else (R_X if rails[k]['dir']=='x' else R_Z); R=swapRT(R) if rot else R; groups.append((m[c],R,Ct if kind=='tenon' else C))
        s.X=np.vstack(X); s.md=ofe.Model(s.X,groups); n=s.md.n; s.n=n
        # ---- interface points
        acc={}
        for a,b,ty,tr in tris:       # a is always the lower body index: post, or rail (loose tenon in rail)
            ka,kb=owner[a],owner[b]
            if ka[0]=='rail' and kb[0]=='rail': continue
            k=kb[1]; r=rails[k]; ax=np.zeros(3); ax[0 if r['dir']=='x' else 2]=r['sgn']; q=XN[tr]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); ar=np.linalg.norm(nn,axis=1)/2; nn/=2*ar[:,None]
            sh=(abs(nn@ax)>.99).all() 
            if sh: kind='shoulder'; nv=np.tile(ax,(len(tr),1))
            else:
                th=np.array([0,0,1.]) if r['dir']=='x' else np.array([1.,0,0]); yc=r['yc']-r['h']/2+r['LO']+r['H']/2; hs=r['H']/2-r['T']/2; kind=('cheek' if ty=='Plane' else 'edge')+('_rail' if ka[0]=='rail' else '')
                if ty!='Plane' and not edges: continue
            for j in range(3):
                nd=tr[:,3+j]; p=XN[nd]
                if not sh:       # direction from mortise wall into the tenon
                    y=p[:,1]-yc; t=p@th-r['OFF']; c=np.clip(y,-hs,hs); nv=np.zeros_like(p); nv[:,1]=-(y-c); nv+=np.outer(-t,th); nv/=np.linalg.norm(nv,axis=1)[:,None]
                    if ty=='Plane': nv=np.outer(-np.sign(t),th)
                for i,g in enumerate(nd):
                    key=(int(g),a,b,kind); e=acc.setdefault(key,[0.,nv[i],ax,k,ar[i]]); e[0]+=ar[i]/3
        keys=list(acc); s.kind=np.array([k[3] for k in keys]); s.pX=np.array([XN[k[0]] for k in keys]); s.A=np.array([acc[k][0] for k in keys]); s.nv=np.array([acc[k][1] for k in keys]); s.ax=np.array([acc[k][2] for k in keys]); s.rail=np.array([acc[k][3] for k in keys])
        s.t2=np.cross(s.nv,s.ax); na=np.array([maps[k[1]][k[0]] for k in keys]); nb=np.array([maps[k[2]][k[0]] for k in keys]); s.na,s.nb=na,nb; m=len(keys)
        def gap(v): r=np.repeat(np.arange(m),6); c=np.stack([na*3,na*3+1,na*3+2,nb*3,nb*3+1,nb*3+2],1).ravel(); return sp.csr_matrix((np.hstack([-v,v]).ravel(),(r,c)),shape=(m,n))
        g1,g2,gn=gap(s.ax),gap(s.t2),gap(s.nv); isg=s.kind!='shoulder'; s.isg=isg; ks,kn=glue; s.ks,s.kn=ks,kn; s.shoulder=shoulder
        if shoulder=='glued': isg=np.ones(m,bool)
        s.gi=np.where(isg)[0]; s.ci=np.where(s.kind=='shoulder')[0] if shoulder!='open' else np.zeros(0,int)
        W=sp.diags(s.A[s.gi]); K=s.md.K.copy()
        gi_ks=np.full(len(s.gi),ks); gi_kn=np.full(len(s.gi),kn); s.gks,s.gkn=gi_ks,gi_kn
        # for a shoulder point normal = rail axis, tangents = y and third axis
        shg=s.kind[s.gi]=='shoulder'; s.shg=shg
        T1=s.ax.copy(); T2=s.t2.copy(); idx=s.kind=='shoulder'; T1[idx]=[0,1.,0]; T2[idx]=np.cross(s.ax[idx],T1[idx]); g1,g2=gap(T1),gap(T2); s.T1,s.T2=T1,T2
        for g,k in((g1,gi_ks),(g2,gi_ks),(gn,gi_kn)): G=g[s.gi]; K=K+G.T@sp.diags(s.A[s.gi]*k)@G
        s.G=sp.vstack([g1[s.gi],g2[s.gi],gn[s.gi],gn[s.ci]]).tocsr(); s.ng,s.nc=len(s.gi),len(s.ci)
        # ---- supports and rail-end loads (statically equivalent to unit components at the shoulder plane)
        eps=1e-6; Y=s.X[:,1]; y0,y1=post['y0'],post['y1']; ends=fix_ends or ((y0,y1) if post.get('fix_top',True) else (y0,)); np_=len(X[0]); pn=np.arange(np_)
        fx=np.concatenate([pn[abs(Y[:np_]-e)<eps] for e in ends]); fixed=(fx[:,None]*3+[0,1,2]).ravel()
        if half: fixed=np.union1d(fixed,np.where(abs(s.X[:,2])<eps)[0]*3+2)
        s.fixed=fixed; free=np.setdiff1d(np.arange(n),fixed); LV=[]; s.obs=[]
        for k,r in enumerate(rails):
            bi=owner.index(('rail',k)); d=0 if r['dir']=='x' else 2; t=2-d; xe=((post['w'] if d==0 else post['b'])/2+r['lr'])*r['sgn']; nd=maps[bi][np.unique(conn[bi])]; nd=nd[abs(s.X[nd,d]-xe)<eps]
            y=s.X[nd,1]-r['yc']; z=s.X[nd,t]; w=np.ones(len(nd))/len(nd); lr=r['lr']; sg=r['sgn']
            def unit(N=0,Vy=0,Vt=0,T=0,Mt=0,My=0):
                """components at the shoulder; end-face moments corrected by V*lr. Mt>0: compresses the TOP edge (rail end pushed up)."""
                F=np.zeros((len(nd),3)); F[:,d]+=N*w*sg; F[:,1]+=Vy*w; F[:,t]+=Vt*w; mt=Mt-Vy*lr; my=My-Vt*lr
                F[:,d]+=-sg*mt*w*y/(w*y*y).sum()
                if (w*z*z).sum()>0: F[:,d]+=-sg*my*w*z/(w*z*z).sum()
                if T: rr=(w*(y*y+z*z)).sum(); F[:,1]+=-T*w*z/rr; F[:,t]+=T*w*y/rr
                f_=np.zeros(n); f_[(nd[:,None]*3+[0,1,2]).ravel()]=F.ravel(); return f_*f
            for c in(('N','Vy','Mt') if half else('N','Vy','Vt','T','Mt','My')): LV.append(unit(**{c:1.})); s.obs.append((k,c))
        s.F=np.array(LV).T; s.free=free; A=sp.triu(K[free][:,free],format='csr'); s.ps=pypardiso.PyPardisoSolver(mtype=-2); s.ps.factorize(A); s.Aff=A
        s.UF=np.zeros_like(s.F); s.UF[free]=s._sol(s.F[free]); s.UC=np.zeros((n,s.G.shape[0]))
        GT=s.G.T.tocsr()[free].toarray()
        for a in range(0,GT.shape[1],400): s.UC[np.ix_(free,np.arange(a,min(a+400,GT.shape[1])))]=s._sol(GT[:,a:a+400])
        s.C=s.G@s.UC; s.C=(s.C+s.C.T)/2; s.D=s.G@s.UF; s.AFF=s.F.T@s.UF; s.ps.free_memory(everything=True); s.fac=f
        if not keep: s.UC=None
        s.info=dict(dof=n,npts=m,ng=s.ng,nc=s.nc,t=time.time()-t0)
        if verbose: print('   joint model dof %d glue pts %d contact pts %d  %.0fs'%(n,s.ng,s.nc,s.info['t']),flush=True)
    def _sol(s,b): return s.ps.solve(s.Aff,np.asfortranarray(b))
    def lv(s,rail=0,**c):
        v=np.zeros(len(s.obs)); 
        for i,(k,nm) in enumerate(s.obs):
            if k==rail and nm in c: v[i]=c[nm]
        return v
    def path(s,q,S=10.,Gf=.8,pcap=1e9,rn=1.0,scale=None,elastic=False,nstep=140,grow=1.05,maxit=60,law=None,drop=.85,verbose=False,friction=None):
        """Displacement-controlled loading with load direction q (vector over s.obs).  Bilinear mixed-mode cohesive law on all glue points:
        S shear strength (scalar or array per glue point), Gf fracture energy N/mm, rn = Sn/S.  pcap = bearing strength on the shoulder.
        Returns dict: lam = load factor history, peak, state at peak (relative displacements, damage, contact pressure)."""
        ng,nc=s.ng,s.nc; k0=np.r_[s.gks,s.gks,s.gkn]; A=s.A[s.gi]; S1,S2=S if isinstance(S,tuple) else (S,S); S1,S2=[np.broadcast_to(np.asarray(v,float),(ng,)) for v in(S1,S2)]; S=np.sqrt(S1*S2); Gf=np.broadcast_to(np.asarray(Gf,float),(ng,)); ef=np.maximum(2*Gf*s.gks/S**2,1.02); Sn=rn*S
        DF=s.D@q; aFF=q@s.AFF@q; C32=s.C.astype(np.float32); lin=lin_factory(s.C); secs=[]; kap=np.zeros(ng); Ac=s.A[s.ci]; cst=np.zeros(nc,int); I3=np.arange(3*ng); hist=[]; best=None
        def dam(e): e=np.maximum(e,1e-12); return np.where(e<=1,0.,np.where(e>=ef,1.,ef*(e-1)/(e*(ef-1))))
        def eq(D): 
            t=np.hypot(D[:ng]/S1,D[ng:2*ng]/S2)*s.gks; nrm=np.maximum(D[2*ng:3*ng],0)*s.gkn/Sn; return np.hypot(t,nrm)
        def state(d,D,cst,theta):
            """solve relative displacements for frozen damage d, normal-compression flags, contact states"""
            c=np.zeros(3*ng+nc); c[:ng]=d; c[ng:2*ng]=d; c[2*ng:3*ng]=np.where(D[2*ng:3*ng]>0,d,0.); c[2*ng:3*ng][s.shg&(D[2*ng:3*ng]<=0)]=1.; c[:3*ng]*=k0*np.r_[A,A,A]
            c[3*ng:]=np.where(cst==1,-KC*Ac,0.); cap=np.zeros(3*ng+nc); cap[3*ng:]=np.where(cst==2,pcap*Ac,0.); c/=1; a=np.where(c!=0)[0]; ic=np.where(cap!=0)[0]
            rhs0=s.C[:,ic]@cap[ic] if len(ic) else np.zeros(3*ng+nc)
            if len(a):
                M=(C32[np.ix_(a,a)]*(-c[a]).astype(np.float32)); M[np.diag_indices(len(a))]+=1; x=lin(M,np.stack([DF[a],rhs0[a]],1),a,c); r1=c[a]*x[:,0]; r2=c[a]*x[:,1]
                D1=DF+s.C[:,a]@r1; D2=rhs0+s.C[:,a]@r2; w1=aFF+DF[a]@r1; w2=DF[a]@r2+(DF[ic]@cap[ic] if len(ic) else 0)
            else: r1=r2=np.zeros(0); D1=DF; D2=rhs0; w1=aFF; w2=(DF[ic]@cap[ic] if len(ic) else 0)
            lam=(theta-w2)/w1; r=cap.copy(); r[a]+=lam*r1+r2; return lam,lam*D1+D2,r
        def cont(D,cst):
            if nc==0: return cst
            g=D[3*ng:]; new=np.where(g<0,1,0); new[(cst==2)&(g<0)]=2; new[(new==1)&(-KC*g>pcap)]=2; new[(new==2)&(-KC*g<=pcap*.999)]=1; return new
        # elastic solution with contact, theta = 1
        D=DF.copy(); cst=cont(D,cst)*0+(D[3*ng:]<0); d=np.zeros(ng); pc0=pcap; pcap_=pcap
        pcap=1e18
        for it in range(60):
            lam,D,r=state(d,D,cst,1.); new=(D[3*ng:]<0).astype(int)
            if (new!=cst).sum()<=max(0,int(.01*nc)): break
            cst=new
        pcap=pcap_; el=dict(k=lam,D=D/lam,p=(r[3*ng:]/Ac if nc else np.zeros(0))/lam,cst=cst.copy()); el['theta']=1/lam      # per unit load factor
        if elastic: return dict(el=el)
        # q is scaled so that lam multiplies q; first yield at
        e1=eq(el['D']).max(); th=el['theta']/e1; th*=.98
        # ---- incremental solution: Newton with consistent tangent; step halving; damped secant iteration as last resort
        k0A=np.c_[s.gks*A,s.gks*A,s.gkn*A]; DFg=DF
        def relax(D):   # glue relaxation force r = (reference - true) and its tangent blocks (ng,3,3)
            X=np.c_[D[:ng],D[ng:2*ng],D[2*ng:3*ng]]; ten=X[:,2]>0; Y=X.copy(); Y[:,2]=np.maximum(X[:,2],0); g_=np.c_[(s.gks/S1)**2*Y[:,0],(s.gks/S2)**2*Y[:,1],(s.gkn/Sn)**2*Y[:,2]]; e=np.sqrt((g_*Y).sum(1)); em=np.maximum(e,kap); d=dam(em)
            r=k0A*d[:,None]*Y; J=np.zeros((ng,3,3)); J[:,[0,1,2],[0,1,2]]=k0A*d[:,None]; J[~ten,2,2]=0
            ld=(e>kap)&(e>1)&(e<ef); dp=np.where(ld,ef/((ef-1)*np.maximum(e,1e-9)**3),0.); J+=(k0A*Y)[:,:,None]*g_[:,None,:]*dp[:,None,None]
            sh=s.shg&~ten
            if sh.any(): r[sh,2]=(k0A[sh,2]*X[sh,2]); J[sh]=0; J[sh,2,2]=k0A[sh,2]
            return r,J,e
        def newton(D,cst,theta,itmax=14):
            for it in range(itmax):
                r,J,e=relax(D); pa=np.where(abs(J).sum((1,2))>0)[0]; ca=np.where(cst==1)[0]; cc=np.where(cst==2)[0]; idx=np.r_[pa,ng+pa,2*ng+pa,3*ng+ca]; k=len(pa)
                f0=np.zeros(3*ng+nc); f0[:ng],f0[ng:2*ng],f0[2*ng:3*ng]=r[:,0],r[:,1],r[:,2]; f0[3*ng+cc]=pcap*Ac[cc]
                Xg=np.c_[D[:ng],D[ng:2*ng],D[2*ng:3*ng]]; f0[:3*ng]-=np.einsum('pab,pb->pa',J,Xg).T.ravel()
                nzf=np.where(f0!=0)[0]; b2=s.C[np.ix_(idx,nzf)]@f0[nzf] if len(nzf) else np.zeros(len(idx))
                if len(idx):
                    Cs=C32[np.ix_(idx,idx)]; M=np.zeros((len(idx),len(idx)),np.float32)
                    for be in range(3):
                        for al in range(3):
                            w=J[pa,al,be]
                            if w.any(): M[:,be*k:(be+1)*k]-=Cs[:,al*k:(al+1)*k]*w.astype(np.float32)
                    M[:,3*k:]=Cs[:,3*k:]*(KC*Ac[ca]).astype(np.float32); M[np.diag_indices(len(idx))]+=1
                    try: x=sla.solve(M,np.c_[DF[idx],b2].astype(np.float32),check_finite=False,overwrite_a=True).astype(float)
                    except sla.LinAlgError: return None
                    def back(v): 
                        z=np.zeros(3*ng+nc); V=np.c_[v[:k],v[k:2*k],v[2*k:3*k]]; q_=np.einsum('pab,pb->pa',J[pa],V); z[pa],z[ng+pa],z[2*ng+pa]=q_[:,0],q_[:,1],q_[:,2]; z[3*ng+ca]=-KC*Ac[ca]*v[3*k:]; return z
                    f1=back(x[:,0]); f2=back(x[:,1])+f0
                else: f1=np.zeros(3*ng+nc); f2=f0
                w1=aFF+DF@f1; lam=(theta-DF@f2)/w1; R_=lam*f1+f2; nz=np.where(R_!=0)[0]; Dn=lam*DF+s.C[:,nz]@R_[nz]
                r2,_,e2=relax(Dn); err=np.linalg.norm(r2.T.ravel()-R_[:3*ng])/(np.linalg.norm(R_[:3*ng])+1e-3*abs(lam)*np.linalg.norm(q)/30+1e-9); cn=cont(Dn,cst); dc=(cn!=cst).sum()
                D=Dn; cst=cn
                if not np.isfinite(lam): return None
                if it and err<2e-3 and dc<=max(0,int(.01*nc)): return lam,D,R_,cst,it
            return None
        def secant(D_,cst,theta,itmax=60):
            d=dprev.copy(); c_=cst.copy(); q0=None; w=1.
            for it in range(itmax):
                lam,D_,r=state(d,D_,c_,theta); dn=dam(np.maximum(kap,eq(D_))); cn=cont(D_,c_); ch=abs(dn-d).max(); dc=(cn!=c_).sum(); ok=ch<3e-3 and dc<=max(0,int(.01*nc)) and q0 is not None and abs(lam-q0)<3e-4*max(abs(lam),1e-9)
                w=min(1.7,w+.15) if it<30 else 1.; d=np.clip(d+w*(dn-d),dprev,1.); c_=cn; q0=lam
                if ok: return lam,D_,r,c_,it
            return lam,D_,r,c_,-1
        peak=0; g=grow; dprev=np.zeros(ng); thp=th/g; sec0=el['k']*1.02
        for st in range(nstep):
            for cut in range(5):
                sol=newton(D*(th/thp) if st else D*0+el['D']*th*el['k']*1.,cst,th)
                if (sol is not None and sol[0]/th<=1.003*sec0 and sol[0]>=.95*(hist[-1][1] if hist else 0)) or th/thp<1.012: break      # a sudden drop is only accepted after the step was refined
                th=thp*(1+(th/thp-1)/2)
            ok=lambda v: v is not None and v[0]>0 and v[0]/th<=1.003*sec0      # secant stiffness can only fall: rejects detached (spurious) solutions
            if not ok(sol) or sol[0]<.95*(hist[-1][1] if hist else 0): sol=secant(D,cst,th)       # monotone iteration from below finds the least-damaged equilibrium
            if not ok(sol) and (s.shg&(dprev<.999)).any(): kap[s.shg]=1e9; dprev=dam(kap); sol=secant(D,cst,th)     # brittle shoulder glue pops off as a whole; the tenon carries on
            if not ok(sol): break                                             # no equilibrium near the last state: the joint has failed
            lam,D,r,cst,it=sol; conv=it>=0; sec0=min(sec0,lam/th) if conv else sec0
            dm0=dprev.mean(); kap=np.maximum(kap,eq(D)); dprev=dam(kap); hist.append((th,lam if conv else min(lam,peak),float(dprev.mean()),it)); secs.append(s.mouth(D,dprev)); g=min(grow,1+(th/thp-1)*1.4)
            if conv and lam>peak: peak=lam; best=dict(D=D.copy(),d=dprev.copy(),r=r.copy(),cst=cst.copy(),th=th,lam=lam)
            if verbose: print('   step %2d th %.4g lam %.4g dmg %.3f it %d cap %d'%(st,th,lam,dprev.mean(),it,(cst==2).sum()))
            if s.shg.any(): stop=dprev[~s.shg].mean()>.85          # a glued shoulder may break first at low load; the tenon then takes over, so do not stop at the first drop
            else: stop=lam<drop*peak and conv or lam<.5*peak or dprev.mean()>.9
            if stop: break
            thp=th; th*=g
        return dict(el=el,peak=peak,first=1/e1,hist=np.array(hist),best=best,sec=np.array(secs))
    def solve(s,q,S,Gf,pcap,tol=.03,first=None,grows=(1.2,1.12,1.08,1.16,1.1)):
        """path() with several step sizes until the highest failure load is confirmed by a second run within tol; returns the highest run.
        Needed because a step without convergence can push the solution off the branch too early, which always gives a value that is too low
        (seen as a difference between the two mirror-image load directions of a symmetric joint)."""
        R=[first] if first is not None else []
        for g in grows:
            R.append(s.path(q,S=S,Gf=Gf,pcap=pcap,grow=g)); R.sort(key=lambda r: -r['peak'])
            if len(R)>1 and R[0]['peak']<=(1+tol)*R[1]['peak']: break
        R[0]['runs']=[float(x['peak']) for x in R]; return R[0]
    def mouth(s,D,d):
        """tenon section resultants at the mortise mouth, per rail: [N, Vy, Vt, T, Mt, My] (same signs as the rail load vector)"""
        tr=s.tractions(D,d); sel=np.isin(s.kind[s.gi],('cheek','edge')); f=(tr[:,:1]*s.T1[s.gi]+tr[:,1:2]*s.T2[s.gi]+tr[:,2:]*s.nv[s.gi])*s.A[s.gi][:,None]/s.fac; out=[]   # force of the tenon on the post = pull on the tenon
        for k,r in enumerate(s.rails):
            i=sel&(s.rail[s.gi]==k); F=f[i]; a=np.array([1.,0,0]) if r['dir']=='x' else np.array([0,0,1.]); t=np.array([0,0,1.]) if r['dir']=='x' else np.array([1.,0,0]); sg=r['sgn']; x0=(s.post['w'] if r['dir']=='x' else s.post['b'])/2
            p=s.pX[s.gi][i]; xs=(p@a)*sg-x0; y=p[:,1]-(r['yc']-r['h']/2+r['LO']+r['H']/2); z=p@t-r['OFF']; Fa=(F@a)*sg; Fy=F[:,1]; Ft=F@t
            out.append([Fa.sum(),Fy.sum(),Ft.sum(),(y*Ft-z*Fy).sum(),(-y*Fa+xs*Fy).sum(),(-z*Fa+xs*Ft).sum()])
        return np.array(out)
    def coarsen(s,h=5.,hc=3.5):
        """Galerkin reduction of the interface: traction constant over patches of about h x h (glue) and hc x hc (shoulder contact).
        Damage and contact are then solved with 5 to 10 times fewer unknowns; checked against the full set in joint_calib.py check."""
        import copy; J=copy.copy(s); A=s.A
        def bins(ix,b):
            r=[s.rails[k] for k in s.rail[ix]]; p=s.pX[ix]; key=[]
            for i,q,rr in zip(ix,p,r):
                a=q[0] if rr['dir']=='x' else q[2]; t=q[2] if rr['dir']=='x' else q[0]; kd=s.kind[i]; y=q[1]-rr['yc']; lim=lambda v,lo,hi: int(np.floor((v-lo)/((hi-lo)/max(1,round((hi-lo)/b))) -1e-9))
                if kd=='shoulder': key.append((s.rail[i],kd,lim(y,-rr['h']/2,rr['h']/2),lim(t,-rr['b']/2,rr['b']/2)))
                else:
                    x0=(s.post['w'] if rr['dir']=='x' else s.post['b'])/2; u=a*rr['sgn']-x0; L=rr['LEN'] if not rr.get('FG') else rr['FG'][1]; lo,hi=(-L,0.) if not kd.endswith('_rail') else (0.,rr['LR']); m=lim(u,lo,hi); yt=y-(-rr['h']/2+rr['LO']+rr['H']/2)
                    if kd.startswith('cheek'): hs=rr['H']/2-rr['T']/2; key.append((s.rail[i],kd,m,lim(yt,-hs,hs),int(t>rr['OFF'])))
                    else: key.append((s.rail[i],kd,m,int(yt>0),int(np.floor(np.arctan2(t-rr['OFF'],abs(yt)-(rr['H']/2-rr['T']/2))/(np.pi/3)+.5))))
            u={k:i for i,k in enumerate(dict.fromkeys(key))}; return np.array([u[k] for k in key]),len(u)
        def W(ix,b): g,n=bins(ix,b); a=np.bincount(g,A[ix],n); return sp.csr_matrix((A[ix]/a[g],(g,np.arange(len(ix)))),shape=(n,len(ix))),a
        Wg,ag=W(s.gi,h); Wc,ac=W(s.ci,hc) if len(s.ci) else (sp.csr_matrix((0,0)),np.zeros(0)); T=sp.block_diag([Wg,Wg,Wg,Wc]).tocsr()
        J.ng,J.nc=len(ag),len(ac); J.gi=np.arange(J.ng); J.ci=J.ng+np.arange(J.nc); J.A=np.r_[ag,ac]; first=lambda M,ix: ix[np.array([M.indices[M.indptr[i]] for i in range(M.shape[0])],int)] if M.shape[0] else np.zeros(0,int)
        f=np.r_[first(Wg,s.gi),first(Wc,s.ci)].astype(int); av=lambda V: np.vstack([Wg@V[s.gi],Wc@V[s.ci]]) if J.nc else Wg@V[s.gi]; nr=lambda V: V/np.linalg.norm(V,axis=1)[:,None]
        J.kind=s.kind[f]; J.rail=s.rail[f]; J.ax=s.ax[f]; J.pX=av(s.pX); J.nv=nr(av(s.nv)); J.T1=nr(av(s.T1)); J.T2=nr(av(s.T2)); J.shg=J.kind[J.gi]=='shoulder'; J.gks=np.full(J.ng,s.ks); J.gkn=np.full(J.ng,s.kn)
        J.C=T@s.C@T.T; J.C=(J.C+J.C.T)/2; J.D=T@s.D
        for k in('oC','UC'):
            if getattr(s,k,None) is not None: setattr(J,k,np.asarray((T@getattr(s,k).T).T))
        return J
    def slim(s):
        """drop everything but the condensed model (small, picklable)"""
        for k in('md','F','UF','UC','G','X','ps','Aff','fixed','free'): s.__dict__.pop(k,None)
        s.C=s.C.astype(np.float32) if False else s.C; return s
    def recover(s,q,lam,r):
        u=s.UF@q*lam+s.UC@r; s.md.u=u; return u
    def tractions(s,D,d=None):
        """glue tractions on the tenon side in (axial, transverse, normal) at glue points"""
        ng=s.ng; f=1-(0 if d is None else d); n=D[2*ng:3*ng]; return np.stack([D[:ng]*s.gks*f,D[ng:2*ng]*s.gks*f,np.where(n>0,n*f,n)*s.gkn],1)
