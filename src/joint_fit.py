"""Fit of the failure measure to the published tests.  Reads fea/joint/cal/*.json (joint_calib.py run) -> fea/joint/calibration.json, calibration.csv
Candidates: (a) cohesive model (S, Gf) + tenon rupture, (b) patch-averaged elastic traction, radius R, (c) mean cheek traction, (d) point maximum, (e) Derikvand formula, (f) Kasal eq. 5"""
import json,csv,pathlib,sys
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); CAL=HERE.parent/'fea/joint/cal'
import numpy as np, joint_testdata as td, joint_calib as jc_
MOR=115.9     # Kasal: beech bending strength measured on the same wood
SHEAR={'K15':(10.31,10.31),'K16':(10.31,10.31),'Bas':(22.,22.)}     # shear strength of the test wood, N/mm2, (tenon, rail): Kasal 2015 table 1 (10.3) and 2016 table 2 (10.31); all others 14.19, the beech of Derikvand 2014
def derikvand(W,L,Sh,St=14.19,Sr=14.19): return .10*(W**.71*L)*(W**.71+Sh**.92)*(St**.63+Sr)/100
def kasal(W,L,d,S=10.31,opening=True,pu=False): return .00227*W*L*(.229*W+d)*S**.42*(1 if opening else 1.066)*(1 if pu else .85)
def load():
    out=[]
    for t in td.tests():
        f=CAL/(t['id'].replace(' ','_')+'.json')
        if f.exists(): out.append((t,json.load(open(f))))
    return out
def czm(o,gf,S,mor=MOR,cap=''):
    """homogeneity: M(S, Gf, pcap) = S/10 * M(10, Gf*(10/S)^2, pcap*10/S).  gf = value at S=10.  Tenon rupture where the nominal edge stress reaches mor."""
    k=f'{gf:g}'+cap; pk=o['peak'][k]*S/10; lam,st=map(np.array,o['ten'][k]); lam=lam*S/10; st=st*S/10; i=np.argmax(st>=mor) if (st>=mor).any() else None
    if i is None or mor is None: return pk,'glue line'
    x=lam[:i+1].max() if i else lam[0]*mor/st[0]
    return (min(x,pk),'tenon' if x<pk else 'glue line')
LAB=lambda t: t['id'].split()[0].split('-')[0]     # K16, K15, Der, Haj, Bas = five test campaigns, four laboratories
def table(data,gf,S,cap=''): 
    out=[]
    for t,o in data: p,m=czm(o,gf,S,cap=cap if f'{gf:g}'+cap in o['peak'] else ''); out.append((t,o,p,m,float(np.log(t['value']/p))))
    return out
def gsd(x): return float(np.std(x,ddof=1)) if len(x)>1 else float('nan')
def fitS(data,gf):
    """S that makes the geometric mean of test/model equal to 1"""
    S=np.arange(3,24.01,.1); g=[abs(np.mean([r[4] for r in table(data,gf,s)])) for s in S]; return round(float(S[int(np.argmin(g))]),2)
# ---- transfer from beech (tests) to ash (chair) ------------------------------------------------------------------------
R_SPECIES=1.0          # inferred: shear strength of ash and beech is about equal in the handbooks (research/material_ash.json); no ash joint test was found
SD_SPECIES=.15         # judgement
PCAP_ASH=8.0; MOR_ASH=105.   # ash: mean compression strength across the grain (radial) and mean bending strength, research/material_ash.json
if __name__=='__main__':
    data=load(); print(len(data),'of',len(td.tests()),'tests'); G={}
    for t,o in data: G.setdefault(LAB(t),[]).append((t,o))
    integral=[d for d in data if LAB(d[0]) in('K16','K15')]; J=dict(n_tests=len(data),groups={},elastic={},formulas={})
    print('\nFit per campaign (S makes geometric mean test/model = 1)')
    for g,d in list(G.items())+[('Kasal 2015+2016',integral),('all',data)]:
        J['groups'][g]={}
        for gf in jc_.GF:
            S=fitS(d,gf); r=[x[4] for x in table(d,gf,S)]; J['groups'][g][f'{gf:g}']=dict(S=S,Gf=round(gf*(S/10)**2,3),scatter=round(gsd(r),3),n=len(d)); print(f'  {g:16s} Gf10={gf:3.1f} S={S:5.1f} MPa Gf={gf*(S/10)**2:.3f} N/mm scatter {gsd(r):.3f} n={len(d)}')
    print('\nElastic measures: scatter of (test load x measure per unit load)')
    for g,d in list(G.items())+[('Kasal 2015+2016',integral),('all',data)]:
        J['elastic'][g]={}
        for m in('point','R2','R3','R4','R6','R8','R12','mean_abs','rms'):
            v=np.log([t['value']*max(o['meas'][k][m] for k in o['meas']) for t,o in d]); J['elastic'][g][m]=dict(critical=round(float(np.exp(v.mean())),2),scatter=round(gsd(v),3))
        print(f'  {g:16s}',{m:(x['critical'],x['scatter']) for m,x in J['elastic'][g].items()})
    print('\nPublished formulas, test/formula')
    for g,d in G.items():
        q=[t for t,_ in d if 'unit' not in t]; dv=np.log([t['value']/derikvand(t['W'],t['L'],t['Sh'],*SHEAR.get(g,())) for t in q]); kv=np.log([t['value']/(kasal(t['W'],t['L'],t['Sh'],opening=t['load'].get('Mt',0)>0)) for t in q]); J['formulas'][g]=dict(derikvand_ratio=round(float(np.exp(dv.mean())),2),derikvand_scatter=round(gsd(dv),3),kasal_ratio=round(float(np.exp(kv.mean())),2),kasal_scatter=round(gsd(kv),3)); print('  ',g,J['formulas'][g])
    # ---- choice: same joint type as the chair = integral round-edge tenon with PVAc (Kasal). Gf from the least scatter over all campaigns with their own S
    sc={gf:np.sqrt(np.mean([J['groups'][g][f'{gf:g}']['scatter']**2 for g in G if len(G[g])>2])) for gf in jc_.GF}; gf=min(sc,key=sc.get); S=fitS(integral,gf); print('\nchosen Gf10',gf,'mean within-campaign scatter',{k:round(v,3) for k,v in sc.items()},'S (integral tenons)',S)
    R=table(data,gf,S); lab={g:float(np.mean([x[4] for x in R if LAB(x[0])==g])) for g in G}; print('campaign factors at the chosen values',{g:round(np.exp(v),2) for g,v in lab.items()})
    within=float(np.sqrt(sum((x[4]-lab[LAB(x[0])])**2 for x in R)/(len(R)-len(G)))); between=gsd([np.mean([lab['K16'],lab['K15']])]+[lab[k] for k in('Der','Haj','Bas') if k in lab]); cov=float(np.sqrt(np.mean([(x[0]['cov']/100)**2 for x in R if x[0]['cov']])))
    st=[x for x in R if 'stretcher' in x[0]['id']]
    J['chosen']=dict(Gf10=gf,S=S,Gf=round(gf*(S/10)**2,3),pcap=round(jc_.PCAP*S/10,1),campaign_factor={g:round(float(np.exp(v)),2) for g,v in lab.items()},sd_within=round(within,3),sd_between_labs=round(between,3),cov_specimen=round(cov,3),stretcher_test_over_model=None if not st else round(float(np.exp(st[0][4])),2))
    # stiffness: measured rotational stiffness against the model with the beam parts removed (rail 100 mm, post)
    k=[]
    for t,o in data:
        if 'k' in t and 'stretcher' not in t['id']: EI=11553*21*60**3/12; th=o['theta_per_Nm']-1e5/EI-(125e3/(8*EI) if ' T' in t['group'] else 125e3/EI); k.append((t['group'],1/th/t['k']))
    ks={g:round(float(np.exp(np.mean(np.log([b for a,b in k if a==g])))),1) for g in dict(k)}; J['stiffness']=dict(model_over_test=ks,note='measured values contain slip, crushing and frame movement; the glued elastic model is far too stiff'); print('model/test stiffness',ks)
    J['ash_design']=dict(S=round(S*R_SPECIES,2),Gf=J['chosen']['Gf'],pcap=PCAP_ASH,MOR=MOR_ASH); old=HERE.parent/'fea/joint/shoulder.json'
    if old.exists(): z=json.load(open(old)); J['ash_design'].update(S_shoulder=round(z['ratio']*S,2),Gf_shoulder=round(z['ratio']**2*J['chosen']['Gf'],4)); J['shoulder']=z
    J['sd']=dict(model_within=round(within,3),specimen=round(cov,3),species=SD_SPECIES); print(json.dumps(J['chosen']),J['ash_design'])
    json.dump(J,open(HERE.parent/'fea/joint/calibration.json','w'),indent=1)
    with open(HERE.parent/'fea/joint/calibration.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow('id group unit test cov_pct n predicted test_over_predicted mode derikvand_formula'.split())
        for t,o,p,m,r in R: w.writerow([t['id'],t['group'],t.get('unit','N.m'),t['value'],'' if t['cov'] is None else round(t['cov'],1),t['n'],round(p,1),round(float(np.exp(r)),2),m,'' if 'unit' in t else round(derikvand(t['W'],t['L'],t['Sh'],*SHEAR.get(LAB(t),())),1)]); print(f"  {t['id']:22s} test {t['value']:7.1f} model {p:7.1f} ratio {np.exp(r):.2f} {m}")
