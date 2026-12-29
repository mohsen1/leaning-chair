"""3D beam-frame solver with semi-rigid mortise-and-tenon joints (own code, NumPy). Units N, mm, MPa.
Global axes: X right, Y up, Z front (GLB). Each rail-to-post joint: rigid offset post axis -> shoulder face, then a 6-dof spring."""
import os as _os; ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/src')
import numpy as np, chair_params as cp
MAT=dict(E=13000.,G=1100.)      # research/material_ash.json mean, 12 % MC (G = mean of GLR, GLT)
K=dict(kax=6e4,ksh=6e4,kb=3e6,kw=1.8e6,kt=1.2e6)  # joint springs: axial, shear N/mm; strong bending, weak bending, torsion N.mm/rad
class Frame:
    def __init__(s): s.X=[]; s.el=[]; s.sp=[]; s.bc=[]; s.F={}
    def node(s,p): s.X.append(np.array(p,float)); return len(s.X)-1
    def beam(s,a,b,sec,up,tag,E=None,G=None): s.el.append((a,b,sec,np.array(up,float),tag,E,G))
    def spring(s,a,b,R,k,tag): s.sp.append((a,b,np.array(R,float),np.array(k,float),tag))
    def load(s,n,f): s.F[n]=s.F.get(n,np.zeros(6))+np.array(f,float)
    @staticmethod
    def kel(E,G,A,Iy,Iz,J,L,ky=5/6):
        k=np.zeros((12,12)); a=E*A/L; t=G*J/L
        k[0,0]=k[6,6]=a; k[0,6]=k[6,0]=-a; k[3,3]=k[9,9]=t; k[3,9]=k[9,3]=-t
        for I,(v,r),sg in((Iz,(1,5),1),(Iy,(2,4),-1)):
            p=12*E*I/(G*A*ky*L*L); c=E*I/(1+p); m=np.array([[12/L**3,sg*6/L**2,-12/L**3,sg*6/L**2],[sg*6/L**2,(4+p)/L,-sg*6/L**2,(2-p)/L],[-12/L**3,-sg*6/L**2,12/L**3,-sg*6/L**2],[sg*6/L**2,(2-p)/L,-sg*6/L**2,(4+p)/L]])*c
            ix=[v,r,v+6,r+6]; k[np.ix_(ix,ix)]+=m
        return k
    def solve(s):
        n=len(s.X)*6; Kg=np.zeros((n,n)); f=np.zeros(n); s.rec=[]
        for a,b,(bw,hh),up,tag,E,G in s.el:   # bw along local y, hh along local z(up)
            d=s.X[b]-s.X[a]; L=np.linalg.norm(d); x=d/L; y=np.cross(up,x); y/=np.linalg.norm(y); z=np.cross(x,y); R=np.array([x,y,z]); T=np.kron(np.eye(4),R)
            A=bw*hh; Iz=hh*bw**3/12; Iy=bw*hh**3/12; mn,mx=min(bw,hh),max(bw,hh); J=mx*mn**3*(1/3-.21*mn/mx*(1-mn**4/12/mx**4))
            k=s.kel(E or MAT['E'],G or MAT['G'],A,Iy,Iz,J,L); ix=np.r_[a*6:a*6+6,b*6:b*6+6]; Kg[np.ix_(ix,ix)]+=T.T@k@T; s.rec.append((k,T,ix,tag))
        for a,b,R,k,tag in s.sp:
            T=np.kron(np.eye(2),R); kk=T.T@np.diag(k)@T; ia,ib=np.arange(6)+a*6,np.arange(6)+b*6
            Kg[np.ix_(ia,ia)]+=kk; Kg[np.ix_(ib,ib)]+=kk; Kg[np.ix_(ia,ib)]-=kk; Kg[np.ix_(ib,ia)]-=kk
        for nd,F in s.F.items(): f[nd*6:nd*6+6]+=F
        s.K0=Kg.copy(); 
        for nd,do in s.bc: Kg[nd*6+do,nd*6+do]+=1e9 if do<3 else 1e13
        s.u=np.linalg.solve(Kg,f); s.f=f; s.res=np.abs(Kg@s.u-f).max(); return s
    def reactions(s): return {(nd,do):-(1e9 if do<3 else 1e13)*s.u[nd*6+do] for nd,do in s.bc}
    def spring_forces(s):
        out={}
        for a,b,R,k,tag in s.sp: T=np.kron(np.eye(2),R); du=T@(s.u[b*6:b*6+6]-s.u[a*6:a*6+6]); out[tag]=k*du   # force on rail end, local (axis,f/up,third)
        return out
def chair(theta=None,k=K,seat_fix=0.,feet='roller',nsub=4,sec=None,drop=None):
    """seat_fix: rotational stiffness (N.mm/rad) of each seat loose-tenon about Z; 0 = pinned (conservative)"""
    S=sec or cp.S; d=cp.derived(theta); E,F_,Z=map(np.array,(d['E'],d['F'],d['Z'])); W=lambda e,f,z: np.array(cp.to_world((e,f,z),theta)); fr=Frame(); M=cp.members(theta); h=d['h']; R3=np.array([E,F_,Z])
    sec=(S,S); post={}; 
    for pid,e0,f0,top,z in(('P01',0,0,800,-185),('P02',370,h,800+h,-185),('P03',0,0,445,185),('P04',370,h,445+h,185)):
        fs={f0,top}; loc={}
        for q,m in M.items():
            if m['axis']=='e' and np.sign(np.mean(m['box'][2]))==np.sign(z) or (m['axis']=='z' and abs(np.mean(m['box'][0])-e0)<1):
                if q=='P07' and pid in('P03','P04'): continue
                fs.add(float(np.mean(m['box'][1])))
        fs=sorted(fs); ns=[]
        for a,b in zip(fs[:-1],fs[1:]):
            if not ns: ns.append((a,fr.node(W(e0,a,z))))
            for i in range(1,nsub+1): x=a+(b-a)*i/nsub; ns.append((x,fr.node(W(e0,x,z)))); fr.beam(ns[-2][1],ns[-1][1],sec,Z,pid)
        post[pid]=dict((round(a,3),b) for a,b in ns); 
        c=fr.node(W(e0+S/2,f0,z)); fr.beam(ns[0][1],c,(S,S),Z,'rigid',1e7,1e7); post[pid]['foot']=c
    fr.post=post; fr.jn={}
    for q,m in M.items():
        if m['axis']=='f': continue
        ax=m['axis']; fc=round(float(np.mean(m['box'][1])),3); e=np.mean(m['box'][0]); z=np.mean(m['box'][2]); a,b=(('P03','P04') if z>0 else ('P01','P02')) if ax=='e' else (('P01','P03') if e<100 else ('P02','P04'))
        P=[(W(cp.S/2+cp.SPAN*t,fc,z) if ax=='e' else W(e,fc,-170+340*t)) for t in sorted(set(np.linspace(0,1,2*nsub+1))|({.5-115/340,.5+115/340} if ax=='z' else set()))]
        ns=[fr.node(p) for p in P]; ts=sorted(set(np.linspace(0,1,2*nsub+1))|({.5-115/340,.5+115/340} if ax=='z' else set()))
        for i,j in zip(ns[:-1],ns[1:]): fr.beam(i,j,sec,F_ ,q)
        fr.jn[q]=dict(zip(np.round(ts,4),ns))
        for nm,ps,end in(('a',a,ns[0]),('b',b,ns[-1])):
            face=fr.node(fr.X[end]); fr.beam(post[ps][fc],face,(S,S),F_,'rigid',1e7,1e7)
            Rl=R3 if ax=='e' else np.array([Z,F_,-E]);  # local: axis, up (f), third.  strong bending = about third axis
            kk=k.get(q+nm,k) if isinstance(k.get(q+nm,None),dict) else k; 
            fr.spring(face,end,Rl,[kk['kax'],kk['ksh'],kk['ksh'],kk['kt'],kk['kw'],kk['kb']],q+('L' if ax=='e' and nm=='a' else 'R' if ax=='e' else 'r' if nm=='a' else 'f'))
    # seat: 3 L-R strips (113 mm wide each) + two cross beams; pinned about Z at the loose tenons unless seat_fix
    X=np.array([d['E'][0],0,0]); st={}
    for z in cp.DOM_Z:
        a=W(15,430,z); b=W(355,430+h,z); row=[fr.node(a+(b-a)*t) for t in np.linspace(0,1,9)]
        for i,j in zip(row[:-1],row[1:]): fr.beam(i,j,(113.,31.),(0,1,0),'P12')
        st[z]=row
        for nd,q in((row[0],'P08'),(row[-1],'P09')):
            ax=fr.jn[q][round(.5+z/340,4)]; face=fr.node(fr.X[nd]); fr.beam(ax,face,(S,S),Z,'rigid',1e7,1e7)
            fr.spring(face,nd,np.eye(3),[5e4 if z==0 else 1e4,3e4,3e4 if z==0 else 1.,1e3,1e3 if z else 1e6,seat_fix+1.],f'seat{q}{int(z)}')
    for i in range(9):
        for z0,z1 in((-115.,0.),(0.,115.)): fr.beam(st[z0][i],st[z1][i],(43.,31.),(0,1,0),'P12x',1100.,300.)
    fr.seat=st
    for pid in post:
        n=post[pid]['foot']; fr.bc.append((n,1))
        if feet=='pin': fr.bc+= [(n,0),(n,2)]
    if feet=='roller': fr.bc+=[(post['P01']['foot'],0),(post['P01']['foot'],2),(post['P03']['foot'],0)]
    return fr
def seat_load(fr,P,x,z,H=(0,0)):
    """vertical P at world seat position (x,z) distributed to strip nodes with statically exact weights"""
    n=[(i,zz,nd,fr.X[nd]) for zz,r in fr.seat.items() for i,nd in enumerate(r)]
    A=np.array([[1,p[0],p[2]] for *_,p in n]).T; w0=np.array([np.exp(-((p[0]-x)**2+(p[2]-z)**2)/(2*60**2)) for *_,p in n]); D=np.diag(w0+1e-9); l=np.linalg.solve(A@D@A.T,[1,x,z]); w=D@A.T@l
    for (i,zz,nd,p),q in zip(n,w): fr.load(nd,[H[0]*q,-P*q,H[1]*q,0,0,0])
if __name__=='__main__':
    np.set_printoptions(precision=2,suppress=True,linewidth=150)
    # verification: cantilever and portal
    f=Frame(); a=f.node((0,0,0)); b=f.node((340,0,0)); f.beam(a,b,(30,30),(0,1,0),'t'); f.bc=[(a,i) for i in range(6)]; f.load(b,[0,-100,0,0,0,0]); f.solve(); I=30**4/12
    print('cantilever tip %.4f analytic %.4f'%(-f.u[7],100*340**3/3/MAT['E']/I+100*340/(MAT['G']*750)))
    def run(lab,fn,**kw):
        fr=chair(**kw); fn(fr); fr.solve(); sf=fr.spring_forces(); r=fr.reactions(); V={p:round(r[(fr.post[p]['foot'],1)]) for p in fr.post}
        mz={q:round(sf[q][5]/1000,1) for q in sf if q[0]=='P' and q[1]!='1' or q[:3] in('P10','P11')}; mx=max(np.linalg.norm(fr.u[n*6:n*6+3]) for r_ in fr.seat.values() for n in r_)
        print(f'{lab:44s} seat max disp {mx:5.2f} | foot V {V} | M strong Nm {mz}'); return fr,sf
    pt=lambda P,x=7.8,z=5: (lambda fr: seat_load(fr,P,x,z))
    for fx in(0,1.5e7): 
        print('--- seat rotational fixity',fx); run('1300 N at A',pt(1300),seat_fix=fx); run('1300 N front edge',pt(1300,z=100),seat_fix=fx)
        def side(s):
            def g(fr):
                seat_load(fr,1000,7.8+(-100 if s>0 else 100)*0,5); q='P09' if s<0 else 'P08'; fr.load(fr.jn[q][.5],[300*s,0,0,0,0,0]); fr.bc=[b for b in fr.bc if b[1]==1]; st=('P02','P04') if s>0 else('P01','P03'); fr.bc+=[(fr.post[st[0]]['foot'],0),(fr.post[st[1]]['foot'],0),(fr.post[st[0]]['foot'],2)]
            return g
        run('1000 N + 300 N to lean side (+X)',side(1),seat_fix=fx); run('1000 N + 300 N away (-X)',side(-1),seat_fix=fx)
        def back(fr): seat_load(fr,1300,7.8,5); fr.load(fr.jn['P07'][.5],[0,0,-450,0,0,0])
        run('1300 N + 450 N back rail',back,seat_fix=fx)
        def fwd(fr): seat_load(fr,1000,7.8,5); fr.load(fr.jn['P06'][.5],[0,0,400,0,0,0]); fr.bc=[b for b in fr.bc if b[1]==1]+[(fr.post[p]['foot'],2) for p in('P03','P04')]+[(fr.post['P03']['foot'],0)]
        run('1000 N + 400 N forward',fwd,seat_fix=fx)
