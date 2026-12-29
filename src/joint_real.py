"""Condensed models of the real chair joints (geometry from chair_params) and of design variants.
usage: joint_real.py reduce [part nparts] [variant ...] -> fea/joint/red/real_<variant>_<model>.pkl
Local axes of every model: x = e, y = f, z = z of the chair frame, origin = post axis at the height of the first rail."""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,pickle,pathlib,copy
HERE=pathlib.Path(__file__).resolve().parent; RED=HERE.parent/'fea/joint/red'; RED.mkdir(parents=True,exist_ok=True); sys.path.insert(0,str(HERE))
import numpy as np, chair_params_v1 as cp, joint_core as jc, ofe, scipy.sparse as sp
from scipy.spatial import cKDTree
TAG={('P05',-1):'P05L',('P05',1):'P05R',('P06',-1):'P06L',('P06',1):'P06R',('P07',-1):'P07L',('P07',1):'P07R'}
def tag(j): return TAG.get((j['rail'],j['side'])) or j['rail']+('r' if j['side']<0 else 'f')
JO={tag(j):j for j in cp.joints()}; MEM=cp.members()
MODELS={'A':['P06R'],'A4':['P05R'],'B':['P07L'],'FL':['P05L','P08f'],'RL':['P08r','P06L']}      # FL front-left, RL rear-left shared corner
# local axes (axis, up, third) make e and z rails equivalent when the tenon is centred, so nine joints share models A and B
SAME={'P06R':('A','P06R'),'P07R':('A','P06R'),'P09r':('A','P06R'),'P10r':('A','P06R'),'P10f':('A','P06R'),'P11r':('A','P06R'),'P11f':('A','P06R'),'P05R':('A4','P05R'),'P07L':('B','P07L'),'P09f':('B','P07L'),'P05L':('FL','P05L'),'P08f':('FL','P08f'),'P08r':('RL','P08r'),'P06L':('RL','P06L')}
def rail_of(jid,lr=90.,**ov):
    j=JO[jid]; b=MEM[j['rail']]['box']; p=MEM[j['post']]['box']; pc=(sum(p[0])/2,sum(p[2])/2); x=j['dir']=='e'; o=j['tenon'][2 if x else 0]; off=sum(o)/2-(pc[1] if x else pc[0]); LO=j['tenon'][1][0]-b[1][0]
    r=dict(dir='x' if x else 'z',sgn=-j['side'],b=cp.S,h=cp.S,yc=0.,T=cp.TT,H=j['TH'],LO=LO,LEN=j['length'],MD=j['mdepth'],OFF=off,lr=lr); r.update(ov); return r
def model(ids,over=None,post_over=None):
    """over: dict joint id -> overrides, '*' for all"""
    over=over or {}; f=[sum(MEM[JO[i]['rail']]['box'][1])/2 for i in ids]; p=MEM[JO[ids[0]]['post']]['box']; flush=abs(p[1][1]-MEM[JO[ids[0]]['rail']]['box'][1][1])<1e-6; assert max(f)-min(f)<1e-6
    post=dict(w=cp.S,b=cp.S,y0=-85.,y1=cp.S/2 if flush else 85.,fix_top=not flush); post.update(post_over or {})
    return post,[rail_of(i,**{**over.get('*',{}),**over.get(i,{})}) for i in ids]
def add_stress_obs(J,R=3.0,spacing=3.0):
    """volume-averaged stresses (sphere radius R, clipped to the body) in the POST around the mortises, as linear functions of the interface state"""
    e,Rm,C=J.md.g[0]; T=ofe.rot(Rm); X=J.X; gp=[];ww=[];BB=[]; sel=e[(np.linalg.norm(X[e[:,:4]].mean(1)*[1,1,1],axis=1)<60)]
    for g in ofe.GP: B,dt=ofe.bmat(X[sel],g); l=1-g.sum(); L=[l,*g]; N=np.array([L[i]*(2*L[i]-1) for i in range(4)]+[4*L[i]*L[j] for i,j in((0,1),(1,2),(0,2),(0,3),(1,3),(2,3))]); gp.append(np.einsum('i,nij->nj',N,X[sel])); ww.append(np.abs(dt)*ofe.GW); BB.append(np.einsum('kl,nlj->nkj',C@T,B))
    gp=np.vstack(gp); ww=np.concatenate(ww); BB=np.vstack(BB); dof=np.tile((sel[:,:,None]*3+np.arange(3)).reshape(len(sel),30),(4,1)); m=len(gp)
    S=sp.csr_matrix((BB.reshape(m*6,30).ravel(),(np.repeat(np.arange(m*6),30),np.repeat(dof,6,0).ravel())),shape=(m*6,J.n)); tr=cKDTree(gp); ip=J.pX[J.gi]; lo,hi=ip.min(0)-9,ip.max(0)+9; b=J.post['b']/2; w=J.post['w']/2
    ax=[np.arange(max(lo[0],-w+1.5),min(hi[0],w-1.5)+1e-6,spacing),np.arange(max(lo[1],J.post['y0']),min(hi[1],J.post['y1']-1.5)+1e-6,spacing),np.arange(max(lo[2],-b+1.5),min(hi[2],b-1.5)+1e-6,spacing)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3); idx=tr.query_ball_point(P,R)
    # keep points whose sphere is mostly inside the post material
    vol=np.array([ww[i].sum() for i in idx]); k=[i for i in range(len(P)) if vol[i]>.35*4/3*np.pi*R**3]; r=[];c=[];v=[]
    for a,i in enumerate(k):
        q=np.array(idx[i]); wt=ww[q]/ww[q].sum()
        for h in range(6): r+= [a*6+h]*len(q); c+=(q*6+h).tolist(); v+=wt.tolist()
    A=sp.csr_matrix((v,(r,c)),shape=(len(k)*6,m*6))@S; J.oP=P[k]; J.oF=np.asarray(A@J.UF); J.oC=np.asarray(A@J.UC); return J
def post_stress(J,q,lam,r):
    """(n,6) averaged stresses LL RR TT LR LT RT in the post"""
    return (J.oF@q*lam+J.oC@r).reshape(-1,6)
# ---- variants ---------------------------------------------------------------------------------------------------------
full=lambda **k: {'*':k}
VAR={'v1':{}}
def reduce_one(name,ids,over=None,lc=5.,post_over=None,mat=jc.ASH,obs=True,**kw):
    f=RED/f'real_{name}.pkl'
    if f.exists(): return pickle.load(open(f,'rb'))
    post,rails=model(ids,over,post_over); J=jc.Joint(post,rails,lc=lc,mat=mat,**kw); J.ids=ids
    if obs: add_stress_obs(J)
    J.slim(); pickle.dump(J,open(f,'wb')); print(name,ids,J.info,'obs',len(J.oP) if obs else 0,flush=True); return J
if __name__=='__main__' and sys.argv[1]=='reduce':
    p,n=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,1); M=dict(MODELS)
    for i,(k,ids) in enumerate(M.items()):
        if i%n==p: reduce_one('v1_'+k,ids)
