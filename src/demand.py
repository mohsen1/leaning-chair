"""EN 12520:2024 / EN 1728:2012 load cases on the frame model with one-way floor contact -> joint demand envelope."""
import os as _os; ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys; sys.path.insert(0,ROOT+'/src')
import numpy as np, json, copy, frame3d as f3, chair_params as cp
XS=7.8; A_Z=5.0     # seat centre X, loading point A = 175 mm in front of the seat/back junction (z=-170)
def solve_contact(fr,stops):
    """vertical feet are compression-only; stops: list of (post,dof,sign) horizontal one-way stops, sign = direction of the push they resist"""
    base=[(fr.post[p]['foot'],1) for p in fr.post]; st=[(fr.post[p]['foot'],d) for p,d in stops]; act=list(base)+st
    soft=[(fr.post[p]['foot'],d) for p in fr.post for d in(0,2)]   # weak springs only remove rigid-body drift
    for it in range(25):
        fr.bc=list(dict.fromkeys(act)); g=[(fr.post[p]['foot'],d) for p in fr.post for d in(0,2)]
        fr.sp=[s for s in fr.sp if s[4]!='gnd']
        for n,d in g:
            k=np.zeros(6); k[d]=.5; a=fr.gnd.setdefault(n,None) or fr.node(fr.X[n]); fr.gnd[n]=a; fr.spring(a,n,np.eye(3),k,'gnd')
        for n in {fr.gnd[n] for n,_ in g}: fr.bc+=[(n,i) for i in range(6)]
        fr.solve(); r=fr.reactions(); drop=[b for b in act if b in base and r[b]<-1e-3]
        add=[b for b in base if b not in act and fr.u[b[0]*6+1]<-1e-6]
        if not drop and not add: return fr,r,act
        act=[b for b in act if b not in drop]+add
    raise RuntimeError('contact did not converge')
def case(name,theta=None,**kw):
    fr=f3.chair(theta,**kw); fr.gnd={}; L=lambda P,x=XS,z=A_Z: f3.seat_load(fr,P,x,z); jn=fr.jn
    d=cp.derived(theta); t=np.radians(d['theta_deg']); xs=(cp.to_world((15,d['seat_left'][1],0),theta)[0]+cp.to_world((355,d['seat_right'][1],0),theta)[0])/2
    seat_y=(cp.to_world((15,d['seat_left'][1],0),theta)[1]+cp.to_world((355,d['seat_right'][1],0),theta)[1])/2
    ec_mid=(xs-d['A'][0]-785.*np.sin(t))/np.cos(t); ec_top=(xs-d['A'][0]-800.*np.sin(t))/np.cos(t)
    rail_y=cp.to_world((ec_mid,785.,-185.),theta)[1]; top=cp.to_world((ec_top,800.,-185.),theta)[1]; zf='P03','P04'; zb='P01','P02'
    def H_back(F):
        s_frac=float(np.clip((ec_mid-15.)/cp.SPAN,0.,1.)); pts=sorted(jn['P07'].items())
        for (t0,n0),(t1,n1) in zip(pts[:-1],pts[1:]):
            if t0-1e-9<=s_frac<=t1+1e-9:
                w1=(s_frac-t0)/(t1-t0); w0=1.-w1; fr.load(n0,[w0*v for v in F]+[0,0,0]); fr.load(n1,[w1*v for v in F]+[0,0,0]); return
        fr.load(jn['P07'][.5],list(F)+[0,0,0])
    if name=='S1 seat static 1300':  L(1300); st=[]
    elif name=='S2 seat+back static':  # moment about the seat kept constant (EN 1728 6.4) at true seat centreline X=xs
        F=450*(top-100-seat_y)/(rail_y-seat_y); fr.Fb=F; L(1300+150); H_back([0,0,-F]); st=[(p,2) for p in zb]
    elif name=='S3 front edge 1300': L(1300,z=100); st=[]
    elif name=='S3b front corner 800 (lean side)': L(800,x=XS+100 if 0 else 210-100-0,z=100); st=[]
    elif name=='S4 leg forward 400+1000': L(1000); fr.load(jn['P06'][.5],[0,0,400,0,0,0]); st=[(p,2) for p in zf]
    elif name=='S5a sideways 300 to lean +1000': L(1000,x=-200+150); fr.load(jn['P08'][.5],[300,0,0,0,0,0]); st=[('P02',0),('P04',0)]
    elif name=='S5b sideways 300 away +1000': L(1000,x=210-150); fr.load(jn['P09'][.5],[-300,0,0,0,0,0]); st=[('P01',0),('P03',0)]
    elif name=='D1 durability 1000+300':
        F=300*(top-100-seat_y)/(rail_y-seat_y); L(1000); H_back([0,0,-F]); st=[(p,2) for p in zb]
    elif name=='D2 durability front corner 800 (lean side)': L(800,x=110,z=100); st=[]
    elif name=='U1 seated 110 kg centred': L(1079,z=5); st=[]
    elif name=='U2 seated 110 kg, 60 mm to lean side, leaning back': L(1079*.85,x=XS+60,z=-20); H_back([0,0,-140]); st=[(p,2) for p in zb]
    fr,r,act=solve_contact(fr,st); sf=fr.spring_forces(); return fr,r,sf
CASES=['S1 seat static 1300','S2 seat+back static','S3 front edge 1300','S4 leg forward 400+1000','S5a sideways 300 to lean +1000','S5b sideways 300 away +1000','D1 durability 1000+300','D2 durability front corner 800 (lean side)','U1 seated 110 kg centred','U2 seated 110 kg, 60 mm to lean side, leaning back']
JT=['P05L','P05R','P06L','P06R','P07L','P07R','P08r','P08f','P09r','P09f','P10r','P10f','P11r','P11f']
if __name__=='__main__':
    env={}; out={}
    print(f"{'case':52s}"+''.join(f'{j:>6s}' for j in JT)+'   umax  feet P01/P02/P03/P04')
    for c in CASES:
        fr,r,sf=case(c); M=[float(np.hypot(sf[j][5],sf[j][4])/1000) for j in JT]; V=[round(r.get((fr.post[p]['foot'],1),0)) for p in('P01','P02','P03','P04')]
        u=max(np.linalg.norm(fr.u[n*6:n*6+3]) for n in fr.jn['P07'].values()); print(f'{c:52s}'+''.join(f'{m:6.1f}' for m in M)+f'  {u:5.1f}  {V}')
        out[c]=dict(M=dict(zip(JT,M)),N=dict(zip(JT,[float(sf[j][0]) for j in JT])),V=dict(zip(JT,[float(np.hypot(sf[j][1],sf[j][2])) for j in JT])),T=dict(zip(JT,[float(sf[j][3]/1000) for j in JT])),feet=V)
        for j,m in zip(JT,M): env[j]=max(env.get(j,(0,))[0:1]+(m,)),
    print({j:round(max(out[c]['M'][j] for c in CASES),1) for j in JT}); json.dump(out,open(ROOT+'/fea/demand.json','w'),indent=1)
