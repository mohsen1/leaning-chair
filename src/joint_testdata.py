"""Published joint tests used for calibration.  All values were read in the opened papers (see docs/engineering/joints.md).
Every entry: model geometry (local axes of joint_core), load vector per N.m of REPORTED moment, reported mean (N.m or N), CoV, n."""
import numpy as np
c45=np.sqrt(.5)
def kasal_rail(W,L,h=60.,end=False,lr=100.):
    """Kasal et al.: 60 x 21 (or 30 x 21) beech, integral round-edge tenon 7 thick, PVAc, shoulders separated by wax paper"""
    post=dict(w=60.,b=21.,y0=-125.,y1=h/2 if end else 125.,fix_top=not end)
    return post,[dict(dir='x',sgn=1,b=21.,h=h,yc=0.,T=7.,H=float(W),LO=(h-W)/2,LEN=float(L),MD=L+1.,OFF=0.,lr=lr)]
def derik(W,LR,Sh,b=25.):
    """Derikvand et al. 2014: rail 50 wide, loose tenon 8 thick, 38 in the post, LR in the rail. Rail thickness and post width are NOT given in the paper: 25 and 50 assumed."""
    post=dict(w=50.,b=b,y0=-85.,y1=85.); return post,[dict(dir='x',sgn=1,b=b,h=50.,yc=0.,T=8.,H=float(W),LO=float(Sh),LEN=38.,MD=38.5,OFF=0.,lr=90.,LR=float(LR),MDR=LR+.5)]
def bas(end=True):
    """Bas, Denes, Csiha 2024: 42 x 22 beech, Domino 8 x 22 x 40, 15 in the post, 25 in the rail"""
    post=dict(w=42.,b=22.,y0=-120.,y1=21. if end else 120.,fix_top=not end); return post,[dict(dir='x',sgn=1,b=22.,h=42.,yc=0.,T=8.,H=22.,LO=10.,LEN=15.,MD=15.5,OFF=0.,lr=90.,LR=25.,MDR=28.)]
def haj(L):
    """Hajdarevic et al. 2020: corner of 50 x 30 beech, tenon 30 high, 10 thick, 10 mm wood above the mortise, factory made with interference fit, closing only"""
    post=dict(w=50.,b=30.,y0=-125.,y1=25.,fix_top=False); return post,[dict(dir='x',sgn=1,b=30.,h=50.,yc=0.,T=10.,H=30.,LO=10.,LEN=float(L),MD=L+1.,OFF=0.,lr=100.)]
HAJ={20:[204.13,268.88,223.74,177.42,209.78,217.02],30:[288.27,295.11,286.70,245.69,243.31]}   # single PVAc specimens of table 2, N.m at the crossing of the member axes, lever 205.06 mm
K16T={(30,30):(104.48,11.35,1942,10.15),(30,40):(87.92,12.17,2085,21.73),(30,50):(158.93,5.09,1868,14.16),(40,30):(107.05,6.34,2283,24.68),(40,40):(196.70,4.24,3070,14.04),(40,50):(212.93,6.01,2503,14.39),(50,30):(81.23,14.56,1913,13.47),(50,40):(117.35,4.79,2515,24.60),(50,50):(169.59,12.58,3086,11.72)}
K16L={(30,30):(100.26,5.45,1235,22.03),(30,40):(96.66,11.16,927,17.71),(30,50):(129.69,11.81,930,16.99),(40,30):(104.99,8.31,1193,8.59),(40,40):(136.20,8.46,1314,9.90),(40,50):(140.25,11.04,1343,11.76),(50,30):(98.96,14.09,1526,29.57),(50,40):(178.42,8.90,1420,14.16),(50,50):(220.36,4.29,1439,17.39)}
K15C={(30,30):(123,3.89),(30,40):(145,3.74),(30,50):(197,5.59),(40,30):(164,11.18),(40,40):(155,5.94),(40,50):(238,11.53),(50,30):(154,7.52),(50,40):(215,8.18),(50,50):(221,4.00)}   # PVAc, compression
K15T={(30,30):(140,11.76),(30,40):(178,13.35),(30,50):(246,6.45),(40,30):(111,5.67),(40,40):(160,6.82),(40,50):(172,8.66),(50,30):(93,14.65),(50,40):(156,6.19),(50,50):(209,3.53)}      # PVAc, tension
K15PU=dict(C={(30,30):157,(30,40):155,(30,50):197,(40,30):169,(40,40):147,(40,50):223,(50,30):194,(50,40):225,(50,50):279},T={(30,30):104,(30,40):195,(30,50):225,(40,30):95,(40,40):135,(40,50):270,(50,30):105,(50,40):131,(50,50):241})
DER={'1a':(30,25,18.5,145.5,7.82),'1b':(30,25,15,143.05,14.49),'1c':(30,25,10,112.3,9.14),'1d':(30,25,5,82.9,10.01),'1e':(30,25,1.5,72.15,8.24),'2a':(30,15,18.5,75.45,9.12),'2b':(30,20,18.5,100.8,6.16),'2c':(30,25,18.5,146.4,10.72),
     '2d':(30,30,15,149.8,7.93),'2e':(30,35,10,147.55,7.58),'3a':(20,25,15,79.75,6.85),'3b':(25,25,12.5,92.75,7.31),'3c':(30,25,10,113.5,8.74),'3d':(35,30,7.5,140.15,8.24),'3e':(40,35,5,165.2,14.58)}   # W, L in rail, shoulder, N.m, SD
def models():
    """key -> (post, rails, mesh size); mesh sizes from joint_convergence.py: the cohesive peak changes by less than 1 % below 5.5 mm and by 3 % at 7 mm"""
    M={}
    for (W,L) in K16T:
        lc=5.5 if W*L<1300 else 6.5
        M[f'KT{W}x{L}']=(*kasal_rail(W,L),lc); M[f'KL{W}x{L}']=(*kasal_rail(W,L,end=True),lc)
    M['KS30x30']=(*kasal_rail(30,30,h=30.),5.5)
    for k,(W,LR,Sh,_,_) in DER.items():
        if k not in('2c','3c'): M['D'+k]=(*derik(W,LR,Sh),5.5)
    M['BL']=(*bas(True),4.2); M['BT']=(*bas(False),4.2); M['H20']=(*haj(20),5.5); M['H30']=(*haj(30),5.5); return M
def tests():
    """list of dict(id, model, group, load {component per 1 N.m or per 1 N}, value, cov, n)"""
    T=[]; add=lambda **k: T.append(k); m=1000.
    for g,(M_,cov,ks,kc) in K16T.items(): add(id=f'K16-T {g[0]}x{g[1]}',model=f'KT{g[0]}x{g[1]}',group='Kasal 2016 T',load=dict(Mt=-m,Vy=-m/300),value=M_,cov=cov,n=10,k=ks,kcov=kc,W=g[0],L=g[1],Sh=(60-g[0])/2)
    for g,(M_,cov,ks,kc) in K16L.items(): add(id=f'K16-L {g[0]}x{g[1]}',model=f'KL{g[0]}x{g[1]}',group='Kasal 2016 L',load=dict(Mt=m,Vy=m/300),value=M_,cov=cov,n=10,k=ks,kcov=kc,W=g[0],L=g[1],Sh=(60-g[0])/2)
    a=.16971*m; s=.875     # lever arm refers to the crossing of the member axes; moment at the shoulder plane is 0.875 of it
    for g,(M_,cov) in K15C.items(): add(id=f'K15-C {g[0]}x{g[1]}',model=f'KL{g[0]}x{g[1]}',group='Kasal 2015 closing',load=dict(Mt=-m*s,Vy=-m*c45/a,N=-m*c45/a),value=M_,cov=cov,n=5,W=g[0],L=g[1],Sh=(60-g[0])/2)
    for g,(M_,cov) in K15T.items(): add(id=f'K15-O {g[0]}x{g[1]}',model=f'KL{g[0]}x{g[1]}',group='Kasal 2015 opening',load=dict(Mt=m*s,Vy=m*c45/a,N=-m*c45/a),value=M_,cov=cov,n=5,W=g[0],L=g[1],Sh=(60-g[0])/2)
    add(id='K16-stretcher 30x30',model='KS30x30',group='Kasal 2016 stretcher',load=dict(Mt=-m,Vy=-m/300),value=65.23,cov=None,n=10,W=30,L=30,Sh=0.)
    for k,(W,LR,Sh,M_,sd) in DER.items(): add(id='Der '+k,model='D'+{'2c':'1a','3c':'1c'}.get(k,k),group='Derikvand 2014',load=dict(Mt=-m,Vy=-m/150),value=M_,cov=100*sd/M_,n=5,W=W,L=LR,Sh=Sh)
    add(id='Bas closing',model='BL',group='Bas 2024 bending',load=dict(Mt=-m,Vy=-m*c45/132.23,N=-m*c45/132.23),value=88.0,cov=17,n=10,W=22,L=15,Sh=10)
    add(id='Bas opening',model='BL',group='Bas 2024 bending',load=dict(Mt=m,Vy=m*c45/145.25,N=m*c45/145.25),value=90.9,cov=19,n=10,W=22,L=15,Sh=10)
    add(id='Bas withdrawal',model='BT',group='Bas 2024 withdrawal',load=dict(N=1.),value=7737.9,cov=5,n=10,W=22,L=15,Sh=10,unit='N')
    d=.20506*m; sh=1-.025*c45/.20506
    for L,v in HAJ.items(): add(id=f'Haj 30x{L}',model=f'H{L}',group='Hajdarevic 2020 closing',load=dict(Mt=-m*sh,Vy=-m*c45/d,N=-m*c45/d),value=float(np.mean(v)),cov=100*float(np.std(v,ddof=1)/np.mean(v)),n=len(v),W=30,L=L,Sh=10)
    return T
if __name__=='__main__': print(len(models()),'models',len(tests()),'tests')
