"""Orthotropic linear solid FE with 10-node tets, MKL PARDISO, node-pair unilateral contact (active set). N, mm, MPa.
Independent of CalculiX; cross-checked against it in verify_fe.py."""
import numpy as np, scipy.sparse as sp, pypardiso
GP=np.array([[.5854101966,.1381966011,.1381966011],[.1381966011,.5854101966,.1381966011],[.1381966011,.1381966011,.5854101966],[.1381966011]*3]); GW=1/24
def cmat(m):
    S=np.zeros((6,6)); S[0,0],S[1,1],S[2,2]=1/m['EL'],1/m['ER'],1/m['ET']; S[0,1]=S[1,0]=-m['nLR']/m['EL']; S[0,2]=S[2,0]=-m['nLT']/m['EL']; S[1,2]=S[2,1]=-m['nRT']/m['ER']
    S[3,3],S[4,4],S[5,5]=1/m['GLR'],1/m['GLT'],1/m['GRT']; return np.linalg.inv(S)   # order LL RR TT LR LT RT
def rot(R):  # strain transform global->material, engineering shears, order 11 22 33 12 13 23
    T=np.zeros((6,6)); I=[(0,0),(1,1),(2,2),(0,1),(0,2),(1,2)]
    for a,(i,j) in enumerate(I):
        for b,(k,l) in enumerate(I):
            T[a,b]=R[i,k]*R[j,l] if k==l else (R[i,k]*R[j,l]+R[i,l]*R[j,k])/1.
            if k!=l: T[a,b]=(R[i,k]*R[j,l]+R[i,l]*R[j,k])/2
            if i!=j: T[a,b]*=2
    return T
def dN(g):
    x,y,z=g; l=1-x-y-z; d=np.zeros((10,3)); G=np.array([[-1,-1,-1],[1,0,0],[0,1,0],[0,0,1.]]); L=[l,x,y,z]
    for i in range(4): d[i]=(4*L[i]-1)*G[i]
    for k,(i,j) in enumerate(((0,1),(1,2),(0,2),(0,3),(1,3),(2,3))): d[4+k]=4*(L[i]*G[j]+L[j]*G[i])
    return d
def bmat(X,g):
    J=np.einsum('ia,nib->nab',dN(g),X); dt=np.linalg.det(J); D=np.einsum('ia,nab->nib',dN(g),np.linalg.inv(J).transpose(0,2,1)); n=len(X); B=np.zeros((n,6,30)); x,y,z=D[...,0],D[...,1],D[...,2]
    B[:,0,0::3]=x;B[:,1,1::3]=y;B[:,2,2::3]=z;B[:,3,0::3]=y;B[:,3,1::3]=x;B[:,4,0::3]=z;B[:,4,2::3]=x;B[:,5,1::3]=z;B[:,5,2::3]=y; return B,dt
class Model:
    """X nodes (n,3); groups: list of (conn (m,10) ccx order, R rows = material axes L,R,T in global, C)"""
    def __init__(s,X,groups):
        s.X=X; s.g=groups; n=3*len(X); rows=[];cols=[];vals=[]
        for el,R,C in groups:
            T=rot(R); D=T.T@C@T
            for a in range(0,len(el),20000):
                e=el[a:a+20000]; ke=0
                for g in GP: B,dt=bmat(X[e],g); ke=ke+np.einsum('nki,kl,nlj,n->nij',B,D,B,np.abs(dt)*GW,optimize=True)
                dof=(e[:,:,None]*3+np.arange(3)).reshape(len(e),30); rows.append(np.repeat(dof,30,1).ravel()); cols.append(np.tile(dof,(1,30)).ravel()); vals.append(ke.ravel())
        s.K=sp.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(n,n)); s.n=n
    def solve(s,F,fixed,springs=None,contact=None,kc=2e5,maxit=30,verbose=False):
        """F (n,) ; fixed: dof idx ; springs: sparse extra stiffness ; contact: list (na,nb,normal,area): gap opens when (ub-ua).normal>0"""
        free=np.setdiff1d(np.arange(s.n),fixed); K0=s.K+(springs if springs is not None else 0); act=None
        if contact is not None:
            na,nb,nv,ar=contact; act=np.ones(len(na),bool)
        for it in range(maxit):
            K=K0
            if act is not None and act.any():
                a,b,v,w=na[act],nb[act],nv[act],ar[act]*kc; m=len(a); r=np.repeat(np.arange(m),6); c=np.stack([a*3,a*3+1,a*3+2,b*3,b*3+1,b*3+2],1).ravel(); d=np.hstack([-v,v]).ravel(); G=sp.csr_matrix((d,(r,c)),shape=(m,s.n)); K=K0+G.T@sp.diags(w)@G
            A=sp.triu(K[free][:,free],format='csr'); ps=pypardiso.PyPardisoSolver(mtype=-2 if springs is None else -2); u=np.zeros(s.n); u[free]=ps.solve(A,F[free]); ps.free_memory(everything=True)
            if act is None: break
            gap=np.einsum('ij,ij->i',u.reshape(-1,3)[nb]-u.reshape(-1,3)[na],nv); new=gap<0
            if verbose: print('  contact it',it,act.sum(),'->',new.sum())
            if (new==act).all() or (new!=act).sum()<=1: break
            act=new
        s.u=u; s.act=act; return u
    def stress(s,gi,where='gp'):
        el,R,C=s.g[gi]; T=rot(R); ue=s.u.reshape(-1,3)[el].reshape(len(el),30); out=[];pos=[];w=[]
        for g in GP: B,dt=bmat(s.X[el],g); out.append(np.einsum('kl,nl->nk',C@T,np.einsum('nki,ni->nk',B,ue))); l=1-g.sum(); L=[l,*g]; N=np.array([L[i]*(2*L[i]-1) for i in range(4)]+[4*L[i]*L[j] for i,j in((0,1),(1,2),(0,2),(0,3),(1,3),(2,3))]); pos.append(np.einsum('i,nij->nj',N,s.X[el])); w.append(np.abs(dt)*GW)
        return np.stack(out,1),np.stack(pos,1),np.stack(w,1)   # (nel,4,6) in material axes LL RR TT LR LT RT
def compact(N,conns):
    ids=np.unique(np.concatenate([c.ravel() for c in conns])); mp=-np.ones(ids.max()+1,int); mp[ids]=np.arange(len(ids)); return np.array([N[i] for i in ids]),[mp[c] for c in conns],mp
