"""How much does glue on the shoulder add?  Bas 2024 tested the same Domino joint with and without glue on the end-grain shoulder.
The glued-shoulder model is run with several shoulder strengths (ratio to the cheek strength); the ratio that reproduces the measured gain is kept.
-> fea/joint/shoulder.json (needs fea/joint/calibration.json for the cheek values)"""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,json,pickle,pathlib; HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); OUT=HERE.parent/'fea/joint'
import numpy as np, joint_core as jc, joint_testdata as td, joint_calib as cal
if __name__=='__main__':
    c=json.load(open(OUT/'calibration.json'))['chosen']; S,Gf,pc=c['S']*c['campaign_factor']['Bas'],c['Gf']*c['campaign_factor']['Bas']**2,cal.PCAP     # Bas level
    f=cal.RED/'BLG.pkl'
    if not f.exists(): J=jc.Joint(*td.bas(True),lc=4.2,mat=jc.BEECH,half=True,shoulder='glued'); J.slim(); pickle.dump(J,open(f,'wb')); print(J.info,flush=True)
    J=pickle.load(open(f,'rb')); T={t['id']:t for t in td.tests()}; out=dict(source='Bas, Denes, Csiha 2024: closing 107.9 glued / 88.0 bare, opening 85.2 glued / 90.9 bare N.m',test_gain=dict(closing=round(107.9/88.0,3),opening=round(85.2/90.9,3)),runs=[])
    U=pickle.load(open(cal.RED/'BL.pkl','rb')); base={}
    for n in('closing','opening'): q=cal.loadvec(U,T['Bas '+n]); base[n]=U.path(q,S=S,Gf=Gf,pcap=pc,grow=1.12)['peak']
    print('bare',base,flush=True)
    for r in(.05,.15,.3,.5):
        p={}
        for n in('closing','opening'): q=cal.loadvec(J,T['Bas '+n]); R=J.path(q,S=np.where(J.shg,S*r,S),Gf=np.where(J.shg,Gf*r*r,Gf),pcap=pc,grow=1.12); p[n]=R['peak']; h=R['hist']; print('   ',n,r,len(h),(h[:,3]<0).sum(),h[int(np.argmax(h[:,1])),:3].round(2),flush=True)
        g=float(np.sqrt(p['closing']*p['opening']/base['closing']/base['opening'])); out['runs'].append(dict(ratio=r,gain_closing=round(p['closing']/base['closing'],3),gain_opening=round(p['opening']/base['opening'],3),gain_mean=round(g,3))); print(out['runs'][-1],flush=True)
    out.update(ratio=.3,note='No shoulder strength between 0.05 and 0.5 of the cheek strength changes the failure moment by more than about 5 %: the shoulder glue breaks before the tenon reaches its peak. The measured +23 % in closing is not reproduced. Ratio 0.3 is an assumption used for the variant only.')
    json.dump(out,open(OUT/'shoulder.json','w'),indent=1)
