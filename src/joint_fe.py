"""3D orthotropic solid model of ONE rail-to-post joint. Gmsh (OCC) -> CalculiX. Tenon cheeks/edges bonded, shoulder = unilateral contact, tip pocket open.
usage: joint_fe.py T H LEN OFF mesh tag [moment_sign] ; load: 1 N.m-scaled couple at rail end (linear-elastic, contact)"""
import os as _os; ROOT = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import sys,os,subprocess,json,numpy as np,time
import gmsh
W=dict(EL=13000.,ER=1500.,ET=820.,GLR=1340.,GLT=890.,GRT=270.,nLR=.30,nLT=.52,nRT=.70)   # research/material_ash.json, mean, 12 % MC
def ortho_card(name,m=W):
    # CalculiX ENGINEERING CONSTANTS: E1,E2,E3,nu12,nu13,nu23,G12,G13,G23 ; 1=L 2=R 3=T
    return f"*MATERIAL,NAME={name}\n*ELASTIC,TYPE=ENGINEERING CONSTANTS\n{m['EL']},{m['ER']},{m['ET']},{m['nLR']},{m['nLT']},{m['nRT']},{m['GLR']},{m['GLT']}\n{m['GRT']},293.\n"
def mesh(T,H,LEN,OFF,lc,path,pocket=1.0,S=30.,lp=170.,lr=130.,endflush=False,hlo=3.0):
    gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.option.setNumber('General.NumThreads',1); o=gmsh.model.occ
    f0=-S/2+hlo; ytop=S/2 if endflush else lp/2      # y along post, rail axis y=0; x along rail; post axis x=0
    post=o.addBox(-S/2,-lp/2,-S/2,S,lp/2+ytop,S); rail=o.addBox(S/2,-S/2,-S/2,lr,S,S)
    def ten(x0,x1):   # stadium section extruded in x
        r=T/2; y0,y1=f0,f0+H; z0,z1=OFF-r,OFF+r; p=[o.addPoint(x0,y,z) for y,z in((y0+r,z0),(y1-r,z0),(y1-r,z1),(y0+r,z1),(y1-r,OFF),(y0+r,OFF),(y1,OFF),(y0,OFF))]
        c=[o.addLine(p[0],p[1]),o.addCircleArc(p[1],p[4],p[6]),o.addCircleArc(p[6],p[4],p[2]),o.addLine(p[2],p[3]),o.addCircleArc(p[3],p[5],p[7]),o.addCircleArc(p[7],p[5],p[0])]
        s=o.addPlaneSurface([o.addCurveLoop(c)]); e=o.extrude([(2,s)],x1-x0,0,0); return [t for d,t in e if d==3][0]
    mort=ten(S/2-LEN-pocket,S/2); post=o.cut([(3,post)],[(3,mort)])[0]; tn=ten(S/2-LEN,S/2); 
    a,b=o.fragment(post,[(3,rail),(3,tn)]); o.synchronize()
    vols=[t for d,t in gmsh.model.getEntities(3)]; g={}
    for v in vols:
        x,y,z=o.getCenterOfMass(3,v); bb=gmsh.model.getBoundingBox(3,v)
        g['post' if bb[4]-bb[1]>S+1 else 'rail' if bb[3]>S else 'tenon']=v
    gmsh.model.addPhysicalGroup(3,[g['post']],1); gmsh.model.addPhysicalGroup(3,[g['rail']],2); gmsh.model.addPhysicalGroup(3,[g['tenon']],3)
    fz=[t for d,t in gmsh.model.getBoundary([(3,g['tenon'])],oriented=False)]
    gmsh.model.mesh.field.add('Distance',1); gmsh.model.mesh.field.setNumbers(1,'SurfacesList',fz); gmsh.model.mesh.field.setNumber(1,'Sampling',30)
    gmsh.model.mesh.field.add('Threshold',2); 
    for k,v in dict(InField=1,SizeMin=lc,SizeMax=9.,DistMin=2.5,DistMax=45.).items(): gmsh.model.mesh.field.setNumber(2,k,v)
    gmsh.model.mesh.field.setAsBackgroundMesh(2); gmsh.option.setNumber('Mesh.MeshSizeExtendFromBoundary',0); gmsh.option.setNumber('Mesh.MeshSizeFromPoints',0); gmsh.option.setNumber('Mesh.Algorithm3D',10)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
    tg,co,_=gmsh.model.mesh.getNodes(); N=dict(zip(tg.astype(int),co.reshape(-1,3))); E={}
    for k,v in g.items(): _,et,en=gmsh.model.mesh.getElements(3,v); E[k]=(et[0].astype(int),en[0].reshape(-1,10).astype(int)[:,[0,1,2,3,4,5,6,7,9,8]])
    gmsh.finalize(); return N,E
FACE=[(0,1,2),(0,3,1),(1,3,2),(2,3,0)]   # ccx S1..S4 for C3D10 corner nodes 1-2-3 / 1-4-2 / 2-4-3 / 3-4-1
def solve(tag,N,E,Mz=20000.,S=30.,contact=True,nt=1,wd=ROOT+'/fea/joint',mat=None,LEN=None):
    os.makedirs(wd,exist_ok=True); x0=S/2; eps=1e-6
    # split shoulder: rail nodes on x=x0 plane that are not in the tenon get duplicated for the post side
    rt=set(E['rail'][1].ravel()); tt=set(E['tenon'][1].ravel()); pt=set(E['post'][1].ravel())
    sh=[n for n in rt&pt if abs(N[n][0]-x0)<eps and n not in tt]; mx=max(N); mp={n:mx+1+i for i,n in enumerate(sh)}; N=dict(N); 
    for a,b in mp.items(): N[b]=N[a]
    post=np.array([[mp.get(n,n) for n in r] for r in E['post'][1]])
    def faces(el,ids,pred):
        out=[]
        for i,r in zip(ids,el):
            for k,f in enumerate(FACE):
                if all(pred(N[r[j]]) for j in f): out.append((i,k+1))
        return out
    on=lambda p: abs(p[0]-x0)<eps and abs(p[1])<S/2+eps
    sr=faces(E['rail'][1],E['rail'][0],on); 
    ten_n=set(E['tenon'][1].ravel()); sp=[f for f in faces(post,E['post'][0],on)]
    xe=max(p[0] for p in N.values()); endn=[n for n in rt if abs(N[n][0]-xe)<eps]; ys=[p[1] for p in N.values()]; fix=[n for n in set(post.ravel()) if abs(N[n][1]-min(ys))<eps or (abs(N[n][1]-max(ys))<eps and max(ys)>S/2+1)]
    with open(f'{wd}/{tag}.inp','w') as f:
        f.write('*NODE,NSET=NALL\n'+''.join(f'{n},{p[0]:.7g},{p[1]:.7g},{p[2]:.7g}\n' for n,p in N.items()))
        for nm,(ids,el) in dict(post=(E['post'][0],post),rail=E['rail'],tenon=E['tenon']).items(): f.write(f'*ELEMENT,TYPE=C3D10,ELSET=E{nm}\n'+''.join(f'{i},'+','.join(map(str,r))+'\n' for i,r in zip(ids,el)))
        f.write(ortho_card('ASH',mat or W)); f.write('*ORIENTATION,NAME=OPOST\n0,1,0,1,0,0\n*ORIENTATION,NAME=ORAIL\n1,0,0,0,1,0\n')
        f.write('*SOLID SECTION,ELSET=Epost,MATERIAL=ASH,ORIENTATION=OPOST\n*SOLID SECTION,ELSET=Erail,MATERIAL=ASH,ORIENTATION=ORAIL\n*SOLID SECTION,ELSET=Etenon,MATERIAL=ASH,ORIENTATION=ORAIL\n')
        ref=max(N)+1; rot=ref+1; f.write(f'*NODE\n{ref},{xe},0,0\n{rot},{xe},0,0\n*NSET,NSET=NEND\n'+''.join(f'{n},\n' for n in endn)+'*NSET,NSET=NFIX\n'+''.join(f'{n},\n' for n in fix))
        f.write(f'*RIGID BODY,NSET=NEND,REF NODE={ref},ROT NODE={rot}\n*BOUNDARY\nNFIX,1,3\n')
        if contact: f.write('*SURFACE,NAME=SR\n'+''.join(f'{i},S{k}\n' for i,k in sr)+'*SURFACE,NAME=SP\n'+''.join(f'{i},S{k}\n' for i,k in sp)+'*SURFACE INTERACTION,NAME=C\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n5e4,\n*CONTACT PAIR,INTERACTION=C,TYPE=SURFACE TO SURFACE\nSR,SP\n')
        f.write(f'*STEP,INC=40\n*STATIC,SOLVER=SPOOLES\n{"0.5,1." if contact else "1.,1."}\n*CLOAD\n{rot},3,{Mz}\n*NODE PRINT,NSET=NROT\nU\n*EL PRINT,ELSET=Etenon\nS,COORD\n*EL PRINT,ELSET=Epost\nS,COORD\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n'.replace('*STEP',f'*NSET,NSET=NROT\n{ref},{rot}\n*STEP',1))
    env=dict(os.environ,OMP_NUM_THREADS=str(nt),CCX_NPROC_EQUATION_SOLVER=str(nt)); t=time.time(); r=subprocess.run(['ccx',tag],cwd=wd,env=env,capture_output=True,text=True); 
    if 'ERROR' in r.stdout or not os.path.exists(f'{wd}/{tag}.dat'): print(r.stdout[-1500:]); raise SystemExit(1)
    return dict(n=len(N),t=time.time()-t,rot=rot,ref=ref,lr=xe-x0,N=N,post=post)
if __name__=='__main__':
    T,H,L,O,lc=map(float,sys.argv[1:6]); tag=sys.argv[6]; t=time.time(); N,E=mesh(T,H,L,O,lc,None,endflush='flush' in sys.argv); r=solve(tag,N,E); 
    d=open(f'{ROOT}/fea/joint/{tag}.dat').read(); i=d.rindex('displacements'); print(tag,'nodes',r['n'],'mesh %.0fs solve %.0fs'%(time.time()-t-r['t'],r['t'])); print(d[i:i+260])
