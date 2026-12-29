"""Mesh convergence of the type A joint (half model, strong axis): stiffness, averaged and point tractions, averaged post stress, cohesive peak.
usage: joint_convergence.py -> fea/joint/convergence.csv"""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,pathlib,csv,time
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import numpy as np, joint_core as jc, joint_real as jr, joint_calib as cal
if __name__=='__main__':
    post,rails=jr.model(['P06R']); rails[0]['sgn']=1; rows=[]
    for lc in(7.,5.5,4.5,3.5):
        t=time.time(); J=jc.Joint(post,rails,lc=lc,half=True); J.UF_=J.UF; q=J.lv(Mt=1000.); el=J.path(q,elastic=True)['el']; m=cal.patch_measures(J,el['D'])['post']
        r=np.zeros(3*J.ng+J.nc); r[3*J.ng:]=el['p']*J.A[J.ci]; u=J.recover(q,1.,r); S,_,w=J.md.stress(0); sm=np.sqrt((S**2).sum(-1)); jr.add_stress_obs(J); ps=jr.post_stress(J,q,1.,r); sig=ps[:,[1,2]].max(); R=J.path(q,S=8.,Gf=.2,pcap=11.,grow=1.08)
        row=dict(lc=lc,dof=2*J.n,glue_points=J.ng,stiffness_Nm_rad=1/(el['theta']/J.fac/1e3),point_max=m['point'],R3=m['R3'],R4=m['R4'],R6=m['R6'],mean_cheek=m['mean_abs'],post_gauss_max=float(sm.max()),post_tension_perp_avg3mm=float(sig),czm_peak_Nm=float(R['peak']),t_s=round(time.time()-t)); rows.append(row); print(row,flush=True)
        with open(HERE.parent/'fea/joint/convergence.csv','w',newline='') as f: w_=csv.DictWriter(f,rows[0]); w_.writeheader(); w_.writerows(rows)
