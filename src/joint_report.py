"""Collects everything: failure-mode checks, utilisation (static, durability test, years of use), variant ranking, demand stiffness, joint_capacity.json.
usage: joint_report.py   (after joint_fit, joint_capacity pure/shear/cases/levels, joint_variants, joint_sensitivity, joint_twin, joint_twin_corner, joint_v2)"""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,csv,json,pathlib,glob
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE)); FEA=HERE.parent/'fea'; OUT=FEA/'joint'
import numpy as np, joint_real as jr, joint_calib as cal, joint_capacity as cap, joint_loads as jl, joint_fit as jf
MAT=json.load(open(HERE.parent/'research/material_ash.json')); MAT=MAT.get('properties',MAT); mv=lambda k: MAT[k]['value']; FV=mv('fv')       # FV: shear strength of ash, used in the literature formula
rd=lambda f: list(csv.DictReader(open(OUT/f)))
def wr(f,rows):
    with open(OUT/f,'w',newline='') as h: w=csv.DictWriter(h,rows[0]); w.writeheader(); w.writerows(rows)
    print('wrote',f,len(rows))
CJ=json.load(open(OUT/'calibration.json')); JID={t:jr.JO[t]['id'] for t in jr.JO}
# ---- spread: natural log standard deviations -------------------------------------------------------------------------------------------
SD=dict(model=CJ['sd']['model_within'],specimen=.15,species=.15,workmanship=.10)       # specimen: published groups 4 to 19 %; species and workmanship are judgement
SDT=float(np.sqrt(sum(v*v for v in SD.values()))); F05=float(np.exp(-1.645*SDT))
# ---- fatigue: S = 1 - k log10(N), share of static strength; pulsating load. Clear-wood bending 0.40 at 30 million cycles. NO data for glued joints ------------
KSN=mv('SN_slope_R0'); keep=lambda n: 1-KSN*np.log10(n); life=lambda s: np.where(np.asarray(s)>=1,0.,10**((1-np.asarray(s))/KSN))
# daily use of ONE HEAVY person (110 kg); ASSUMED spectrum: (events per day, load case, factor on the case)
SPEC=[('sit down normally, 1.2 x weight',14,'U1',1.2),('sit down hard, 1.6 x weight',1,'U1',1.6),('lean back, 60 mm off centre',30,'U2',1.),('push off from the front edge',5,'S3',.83),('hard push against the back, 60 % of test S2',1/7,'S2',.6),('dragged or tilted sideways while seated, half of test S5a',1/30,'S5a',.5),('the same to the other side, half of S5b',1/30,'S5b',.5)]
def load_factors():
    R=[]
    for f in sorted(glob.glob(str(OUT/'load_factors_[0-9]*.csv'))): R+=list(csv.DictReader(open(f)))
    U={}
    for r in R: U.setdefault(r['case'].split()[0],{})[r['joint']]=r
    return U
def fatigue(name,T,um,levels):
    F=[]; x=lambda s: 1e99 if s<=0 else float(life(s))
    for t in T:
        q=dict(joint=JID[t],end=t)
        for lab,k in levels[t].items():
            d1,d2=um[('D1',t)]*k,um[('D2',t)]*k; q['D1_use_of_fatigue_strength_'+lab]=round(d1/keep(25000),2); q['D2_use_of_fatigue_strength_'+lab]=round(d2/keep(20000),2)
            dmg=(25000/x(d1) if x(d1)>0 else np.inf)+(20000/x(d2) if x(d2)>0 else np.inf); q['miner_EN12520_D1_D2_'+lab]='over 1000' if dmg>1000 else round(dmg,3)
            day=sum(n/x(um[(cs,t)]*fa*k) if x(um[(cs,t)]*fa*k)>0 else np.inf for _,n,cs,fa in SPEC); y=0. if day==np.inf else 1/day/365; q['years_heavy_user_'+lab]='over 100' if y>100 else ('under 0.1' if y<.1 else round(y,1))
        F.append(q)
    wr(name,F); return F
def weak_daily(u2):
    """daily use of a WEAK joint (1 in 20), event by event: load as a share of its strength, and how often it could be repeated by the fatigue line of solid wood"""
    G=[('J03+J07','P06L'),('J01+J08','P05L'),('J09','P09r'),('J10','P09f'),('J02','P05R')]; out=[]
    for kg in (110,80):
        for name,n,cs,fa in SPEC:
            if cs in('S2','S5a','S5b') and kg==80: continue                 # pushes by other people do not follow the weight of the sitter
            q=dict(person_kg=kg,event=name,per_day=round(n,3))
            for g,t in G: v=u2[(cs,t)]*fa*(kg/110 if cs not in('S2','S5a','S5b') else 1); q[g+'_mean']=round(v,3); q[g+'_weak']=round(v/F05B,3); q[g+'_weak_repeats']=int(life(v/F05B)) if v/F05B<1 else 0
            out.append(q)
    wr('daily_use_weak_joint.csv',out); [print('  ',r) for r in out]; return out
GAIN=(1.48,1.67)         # published strength ratio double / single tenon, 30 and 20 mm long (Hajdarevic 2020)
def formula_v2(C):
    """cross-check of the version 2 means without the joint model: formula of Derikvand for ONE tenon of the same height and length, in ash, scaled to Kasal's tests, times the published gain of a twin tenon"""
    import chair_params as c2; fk=float(np.sqrt(CJ['formulas']['K15']['derikvand_ratio']*CJ['formulas']['K16']['derikvand_ratio'])); out=[]
    for typ,t in c2.JOINT_TYPES.items():
        g=next(v for v in C.values() if v['type']==typ); sh=min(t['LO'],c2.S-t['LO']-t['TH']); d=jf.derikvand(t['TH'],t['L'],sh,FV,FV); out.append(dict(type=typ,joint=g['id'],tenon_height_mm=t['TH'],tenon_length_mm=t['L'],formula_single_Nm=round(d,1),scaled_to_Kasal_tests_Nm=round(d*fk,1),times_gain_low_Nm=round(d*fk*GAIN[0],1),times_gain_high_Nm=round(d*fk*GAIN[1],1),design_mean_Nm=g['M_mean_Nm'],kasal_ratio=round(fk,3)))
    wr('capacity_methods_v2.csv',out); [print('  ',r) for r in out]; return out
# ---- version 2, twin tenons ----------------------------------------------------------------------------------------------------------
TWIN=.80; SD2=float(np.hypot(SDT,.10)); F05B=float(np.exp(-1.645*SD2))        # 0.80: model too optimistic for the published twin-tenon tests; 0.10 more spread for this correction (judgement)
def version2(T,U,um,base,SOL):
    import chair_params as c2, joint_v2 as v2; jl2={j['id']:j for j in c2.joints()}; js=lambda f: json.load(open(OUT/f)) if (OUT/f).exists() else None
    tA,tB,cF,cR=js('twin_2.json'),js('twin_6.json'),js('twincorner_FL_c.json'),js('twincorner_RL_c.json'); R={m:js(f'v2_{m}.json') for m in('A','B','FL','RL')}; ks=float(np.sqrt(np.prod(list(CJ['stiffness']['model_over_test'].values())))); C={}
    for t in T:
        m=v2.SAME[t]; j=jl2[JID[t]]; jt=c2.JOINT_TYPES[j['type']]; raw=(tA['strong+']['capacity'],tA['strong-']['capacity']) if m=='A' else (tB['strong+']['capacity'],tB['strong-']['capacity']) if m=='B' else tuple((cF if m=='FL' else cR)[f'{t} strong{s}'][0] for s in '+-')
        mean=TWIN*min(raw); kfe=R[m]['stiffness_fe_Nmm_rad'][{'A':'P06R','B':'P07L'}.get(m,t)]; lo=kfe/ks; x=tA if m=='A' else None
        C[t]=dict(id=j['id'],end=t,rail=j['rail'],post=j['post'],type=j['type'],loose_tenon=jt['part'],tenons=f"2 x {jt['T']:g} x {jt['TH']:g} x {jt['L']:g}+{jt['LR']:g} mm ({jt['part']})",stiffness_Nmm_rad=float('%.2g'%np.sqrt(kfe*lo)),stiffness_range_Nmm_rad=[float('%.2g'%lo),float('%.2g'%kfe)],M_mean_Nm=round(mean,1),M_p05_Nm=round(mean*F05B,1),M_mean_plus_Nm=round(TWIN*raw[0],1),M_mean_minus_Nm=round(TWIN*raw[1],1),raw_plus_Nm=raw[0],raw_minus_Nm=raw[1],factor=TWIN,sign='plus = upper shoulder of the rail end pressed, joint opens at the bottom; minus = lower shoulder pressed, joint opens at the top',M_weak_axis_mean_Nm=None if x is None else round(TWIN*min(x['weak+']['capacity'],x['weak-']['capacity']),1),withdrawal_mean_N=None if x is None else round(TWIN*x['withdrawal']['capacity']),M_version1_mean_Nm=round(base[t]['mean'],1),
            method='Version 3 orthotropic FE of milled ash loose twin tenons (H02..H07) in post and rail blind mortises with structural toughened epoxy bondline stiffness (t=0.10 mm/cheek, G=450 MPa, E=1200 MPa) and conservative Kasal cohesive strength baseline (37 beech tests transferred to ash) x 0.80 twin-tenon factor',
            notes='Inferred until the 9 sample joints are broken. Cohesive strength conservatively kept at the Kasal slip-fit PVAc laboratory baseline; structural toughened epoxy removes PVAc open-time, gap-collapse, and creep hazards and adds uncounted bond margin. 5th percentile = mean x %.2f. Moment at the shoulder plane, strong axis, weaker direction. Stiffness = geometric mean of the FE value (perfect glue) and that value scaled to measured stiffness.'%F05B+(' Shared corner: both rails load one post, their use adds up; see utilisation_static_v2.csv.' if m in('FL','RL') else ''))
    J={v['id']:v for v in C.values()}; out=dict(sorted(J.items())); json.dump(out,open(FEA/'joint_capacity.json','w'),indent=1); print('wrote joint_capacity.json; p05 factor %.3f'%F05B,{k:(v['M_mean_Nm'],v['M_p05_Nm'],v['stiffness_Nmm_rad']) for k,v in J.items()})
    sol2={}                                                                # end forces from the solid model of the whole chair, version 2 (joint_twin_combined.py)
    for m in R:
        for q in (js(f'combined_{m}.json') or {}).values():
            for t in ([q['end']] if m in 'AB' else v2.MODEL[m][1]): sol2[(q['case'],t)]=1/(TWIN*v2.pick(q['runs'])) if 'runs' in q else q['use_of_mean']
    done={}
    for m,r in R.items():
        for q in r['cases']:
            for t in ([q['end']] if m in 'AB' else v2.MODEL[m][1]): done[(q['case'],t)]=1/(TWIN*v2.pick(q['runs']))
    pair={'P05L':'P08f','P08f':'P05L','P08r':'P06L','P06L':'P08r'}; S=[]; u2={}
    for cs,d in U.items():
        for t in T:
            f=base[t]['mean']/C[t]['M_mean_Nm']
            if t in pair: f=max(f,base[pair[t]]['mean']/C[pair[t]]['M_mean_Nm'])
            r=d[t]; calc=(cs,t) in done; u=done[(cs,t)] if calc else um[(cs,t)]*f; b=sol2.get((cs,t)); g=max(u,b or 0.); u2[(cs,t)]=g; x=C[t]['M_mean_Nm']
            S.append(dict(case=r['case'],joint=JID[t],end=t,util_mean=round(g,3),util_p05=round(g/F05B,3),util_mean_frame_forces=round(u,3),util_mean_solid_forces='' if b is None else round(b,3),util_version1_mean=um[(cs,t)],M_strong_frame_Nm=r['M_strong_Nm'],T_frame_Nm=r['T_Nm'],N_frame=r['N'],Vy_frame=r['Vy'],method='larger of frame and solid forces, all end forces' if b else 'frame forces, all end forces' if calc else 'version 1 use scaled by strength'))
    wr('utilisation_static_v2.csv',S); FT=fatigue('utilisation_fatigue_v2.csv',T,u2,{t:dict(mean=1.,p05=1/F05B) for t in T}); need=[]
    for cs in U: w=max(T,key=lambda t: u2[(cs,t)]); a=u2[(cs,w)]; red=keep(25000) if cs=='D1' else keep(20000) if cs=='D2' else 1.; need.append(dict(case=U[cs][w]['case'],worst_joint=JID[w],use_mean=round(a,3),use_p05=round(a/F05B,2),factor_on_mean_strength_for_p05=round(a/red/F05B,2),type_A_mean_needed_Nm=round(a/red/F05B*C['P06R']['M_mean_Nm'])))
    wr('required_strength_v2.csv',need); [print('  ',r) for r in need]; tables(C,S,FT,need,len(sol2),formula_v2(C),weak_daily(u2))
def tables(C,S,FT,need,nsol,F2,WD):
    """writes the tables between the markers <!-- name --> and <!-- end name --> of docs/engineering/joints.md"""
    p=jr.HERE.parent/'docs/engineering/joints.md'
    if not p.exists(): print('no joints.md, tables skipped'); return
    import re; txt=p.read_text(); md=lambda h,rows: '\n'.join(['| '+' | '.join(h)+' |','|'+'---|'*len(h)]+['| '+' | '.join(str(x) for x in r)+' |' for r in rows]); J=sorted(C.values(),key=lambda v:v['id']); b=lambda u: f'**{100*u:.0f}**' if u>=.995 else f'{100*u:.0f}'; f1=lambda k: f'{k/1e6:.1f}'
    grp={}; [grp.setdefault((v['type'],v['M_mean_Nm']),[]).append(v) for v in J]; B={}
    B['capacity']=md(['Joints','Type','Mean, N·m','5 %, N·m','Model value top / bottom pressed, N·m','Version 1 mean, N·m','Stiffness, working value (low to high), kN·m/rad'],[[', '.join(v['id'] for v in g),g[0]['type'],f"**{g[0]['M_mean_Nm']:.0f}**",f"{g[0]['M_p05_Nm']:.0f}",f"{g[0]['raw_plus_Nm']:.0f} / {g[0]['raw_minus_Nm']:.0f}",' to '.join(dict.fromkeys(f'{x:.0f}' for x in sorted({v['M_version1_mean_Nm'] for v in g}))),f"{g[0]['stiffness_Nmm_rad']/1e6:.1f} ({g[0]['stiffness_range_Nmm_rad'][0]/1e6:.1f} to {g[0]['stiffness_range_Nmm_rad'][1]/1e6:.1f})"] for g in sorted(grp.values(),key=lambda g:-g[0]['M_mean_Nm'])])
    ORD=['S1','S2','S3','S4','S5a','S5b','D1','D2','U1','U2']; cs=sorted(dict.fromkeys(r['case'] for r in S),key=lambda c:ORD.index(c.split()[0])); u={(r['case'],r['joint']):r['util_mean'] for r in S}; N={'S1':'S1 seat, 1300 N','S2':'S2 seat and back','S3':'S3 front edge, 1300 N','S4':'S4 legs pushed forward','S5a':'S5a sideways to the lean side','S5b':'S5b sideways, other side','D1':'D1 seat and back, one of 25,000','D2':'D2 front corner, one of 20,000','U1':'U1 person of 110 kg, centred','U2':'U2 the same, off centre, leaning back'}
    B['static']=md(['Use of the mean strength, %','J01+J08','J02','J03+J07','J04','J05','J06','J09','J10','J11','J12','J13','J14'],[[N[c.split()[0]]]+[b(u[(c,j)] if '+' not in j else max(u[(c,x)] for x in j.split('+'))) for j in ('J01+J08','J02','J03+J07','J04','J05','J06','J09','J10','J11','J12','J13','J14')] for c in cs])+f'\n\nFor {nsol} of the {len(S)} pairs of joint and load case the forces of the solid model of the whole chair were also used; the larger value counts. The rest rests on the beam model of the frame. For joints below about 15 % a simple sum on the safe side was used instead of the joint model.'
    B['fatigue']=md(['Joint','D1, mean joint','D1, weak joint (5 %)','D2, mean joint','D2, weak joint (5 %)','Years of daily use, mean joint','Years, weak joint'],[[q['joint'],b(q['D1_use_of_fatigue_strength_mean']),b(q['D1_use_of_fatigue_strength_p05']),b(q['D2_use_of_fatigue_strength_mean']),b(q['D2_use_of_fatigue_strength_p05']),q['years_heavy_user_mean'],q['years_heavy_user_p05']] for q in sorted(FT,key=lambda q:q['joint'])])
    B['needed']=md(['Load case','Critical joint','Use, mean joint','Use, weak joint (5 %)','Mean of type A needed without samples so that a weak joint passes, N·m'],[[N[q['case'].split()[0]],q['worst_joint'],f"{100*q['use_mean']:.0f} %",f"{100*q['use_p05']:.0f} %",q['type_A_mean_needed_Nm']] for q in sorted(need,key=lambda q:-q['type_A_mean_needed_Nm'])])
    B['formula2']=md(['Type','Formula, one tenon of this size, N·m','Scaled to Kasal\'s tests','Times the published gain 1.48 to 1.67','Design mean used here, N·m'],[[f"{r['type']} ({r['joint']})",f"{r['formula_single_Nm']:.0f}",f"{r['scaled_to_Kasal_tests_Nm']:.0f}",f"{r['times_gain_low_Nm']:.0f} to {r['times_gain_high_Nm']:.0f}",f"**{r['design_mean_Nm']:.0f}**"] for r in F2])
    rep=lambda r,g: 'fails at once' if r[g+'_weak']>=1 else 'over 100,000 times' if r[g+'_weak_repeats']>1e5 else f"about {float('%.2g'%r[g+'_weak_repeats']):,.0f} times"; pc=lambda r,g: ('**%.0f**' if r[g+'_weak']>=1 else '%.0f')%(100*r[g+'_weak'])
    EV={'sit down normally, 1.2 x weight':'sits down normally, 14 times a day','sit down hard, 1.6 x weight':'sits down hard, once a day','lean back, 60 mm off centre':'leans back, 60 mm off centre, 30 times a day','push off from the front edge':'pushes off from the front edge, 5 times a day','hard push against the back, 60 % of test S2':'hard push against the back, once a week'}
    B['weak']=md(['Person and event','Average J03/J07','Weak J03/J07','Weak J01/J08','Weak J09','Weak J10','Weak J02','How often the worst of the weak joints stands it, by the fatigue line of solid wood'],[[f"{r['person_kg']} kg, {EV[r['event']]}" if 'push against' not in r['event'] else EV[r['event']],f"{100*r['J03+J07_mean']:.0f}"]+[pc(r,g) for g in ('J03+J07','J01+J08','J09','J10','J02')]+[(lambda g: g.replace('+','/')+': '+rep(r,g))(max(('J03+J07','J01+J08','J09','J10','J02'),key=lambda g: r[g+'_weak']))] for r in WD if r['event'] in EV])
    for k,v in B.items(): txt,n=re.subn(f'(<!-- {k} -->\n).*?(<!-- end {k} -->)',lambda m: m.group(1)+v+'\n'+m.group(2),txt,flags=re.S); print('joints.md table',k,n)
    p.write_text(txt)
def main():
    PT=cap.pure_table(); PU=rd('capacity_pure.csv'); LV=rd('capacity_levels.csv'); U=load_factors(); T=list(jr.JO); c_=CJ['chosen']['campaign_factor']; ks=float(np.sqrt(np.prod(list(CJ['stiffness']['model_over_test'].values())))); JC={}; g=lambda m,j,l,k: next(float(r[k]) for r in PU if r['model']==m and r['joint']==j and r['load']==l and r[k])
    P,M='strong, top compressed (+)','strong, bottom compressed (-)'; base={}
    for t in T:
        m,ref=jr.SAME[t]; c=PT[(m,ref)]; mean=min(c[P],c[M]); kfe=min(g(m,ref,P,'k_fe_Nmm_rad'),g(m,ref,M,'k_fe_Nmm_rad')); lo=kfe/ks; tr=[r for r in LV if r['model']==m and r['joint']==ref and r['level'].startswith('tight-fit')]; tight=min(float(tr[0]['M+']),float(tr[0]['M-'])) if tr else 1.5*mean; j=jr.JO[t]; H,L,Sh=j['TH'],j['length'],3. ; base[t]=dict(mean=mean,tight=tight,model=m,ref=ref,est='' if tr else ' Tight-fit value estimated as 1.5 x mean, not calculated.')
        JC[t]=dict(id=j['id'],rail=j['rail'],post=j['post'],type=j['type'],tenon_mm=[10.,H,L],stiffness_Nmm_rad=float('%.2g'%np.sqrt(kfe*lo)),stiffness_range_Nmm_rad=[float('%.2g'%lo),float('%.2g'%kfe)],M_mean_Nm=round(mean,1),M_p05_Nm=round(mean*F05,1),M_mean_top_compressed_Nm=round(c[P],1),M_mean_bottom_compressed_Nm=round(c[M],1),M_weak_axis_mean_Nm=round(min(c['weak (+)'],c['weak (-)']),1),M_weak_axis_other_direction_Nm=round(max(c['weak (+)'],c['weak (-)']),1),torsion_mean_Nm=round(c['torsion'],1),withdrawal_mean_N=round(c['withdrawal']),shear_mean_N=round(min(c['shear up (+)'],c['shear down (-)'])),M_mean_if_factory_tight_fit_Nm=round(tight,1),M_derikvand_formula_Nm=round(jf.derikvand(H,L,Sh,FV,FV),1),
            method='orthotropic FE of the joint with cohesive glue line, glue values fitted to 37 published tests of integral beech tenons (Kasal 2015, 2016), transferred to ash; model FE '+m,
            notes='Inferred, no test of this joint exists. Mean = bond level of the weakest of four laboratories (slip fit, PVAc). 5th percentile = mean x %.2f. Moment at the shoulder plane, strong axis, weaker direction. Stiffness = geometric mean of the FE value (perfect glue) and that value scaled to measured stiffness.'%F05+(' Shared corner: both rails load the same post; add the use of both rails.' if m in('FL','RL') else '')+base[t]['est'])
    json.dump(JC,open(OUT/'capacity_v1.json','w'),indent=1); print('wrote capacity_v1.json; p05 factor %.3f'%F05,{t:(v['id'],v['M_mean_Nm'],v['M_p05_Nm'],v['M_mean_if_factory_tight_fit_Nm']) for t,v in JC.items()})
    # ---- the same joints by independent simpler measures
    el=CJ['elastic']['Kasal 2015+2016']['rms']['critical']; fo=CJ['formulas']; fk=float(np.sqrt(fo['K15']['derikvand_ratio']*fo['K16']['derikvand_ratio'])); CM=[]
    for nm,t in (('A full','P06R'),('A full, offset 4 mm (J02)','P05R'),('B full, open leg end','P07L'),('B full, offset 4 mm (J01)','P05L'),('A full, offset 4 mm (J07)','P08r'),('A short (J03)','P06L'),('B short (J08)','P08f')):
        m,ref=jr.SAME[t]; J=jr.reduce_one('v1_'+m,jr.MODELS[m]); v=[]
        for sg in(1.,-1.): e=J.path(cap.loadq(J,{ref:np.array([0,0,0,0,sg*1e3,0.])}),elastic=True)['el']; v.append(el/max(x['rms'] for x in cal.patch_measures(J,e['D']).values()))
        j=jr.JO[t]; W,L=j['TH'],j['length']; d=jf.derikvand(W,L,3.,FV,FV); CM.append(dict(joint=nm,cohesive_model_Nm=round(base[t]['mean'],1),elastic_rms_shear_measure_Nm=round(min(v),1),derikvand_formula_Nm=round(d,1),derikvand_formula_scaled_to_Kasal_tests_Nm=round(d*fk,1),kasal_formula_out_of_range_Nm=round(jf.kasal(W,L,3.),1),tight_fit_level_Nm=round(base[t]['tight'],1),tenon_alone_at_bending_strength_Nm=round(cal.section(10.,W)[1]*mv('MOR')/1e3,1)))
    wr('capacity_methods.csv',CM); [print('  ',r) for r in CM]
    # ---- static utilisation
    S=[]; f=next((x for x in (FEA/'global/v1/solid_h10.json',FEA/'global/solid_h10.json') if x.exists()),FEA/'none'); SOL=json.load(open(f)) if f.exists() else {}      # joint moments of the solid model of the whole chair (perfect glue), other agent's result
    for cs,d in U.items():
        for t in T:
            r=d[t]; u=float(r['use_mean']); mf=float(np.hypot(float(r['M_strong_Nm']),float(r['M_weak_Nm']))); ms=None
            if cs in SOL and t in SOL[cs]['joints']: q=SOL[cs]['joints'][t]['M']; ms=float(np.hypot(q[1],q[2]) if t[-1] in 'LR' else np.hypot(q[0],q[1]))
            us=None if ms is None else (u*ms/mf if mf>2 else ms/base[t]['mean']); S.append(dict(case=r['case'],joint=JID[t],end=t,M_strong_Nm=r['M_strong_Nm'],M_weak_Nm=r['M_weak_Nm'],T_Nm=r['T_Nm'],N=r['N'],Vy=r['Vy'],Vt=r['Vt'],util_mean=round(u,3),util_p05=round(u/F05,3),util_tight_fit_mean=round(u*base[t]['mean']/base[t]['tight'],3),util_moment_only=round(abs(float(r['M_strong_Nm']))/base[t]['mean'],3),M_solid_model_Nm='' if ms is None else round(ms,1),util_mean_solid_model_approx='' if us is None else round(us,3),method=r['mode']))
    wr('utilisation_static.csv',S); um={(r['case'].split()[0],r['end']):r['util_mean'] for r in S}
    # ---- fatigue
    fatigue('utilisation_fatigue.csv',T,um,{t:dict(mean=1.,p05=1/F05,tight=base[t]['mean']/base[t]['tight']) for t in T})
    wr('daily_use_spectrum.csv',[dict(event=a,per_day=round(n,3),case=c,factor=f) for a,n,c,f in SPEC])
    version2(T,U,um,base,SOL)
    # ---- what mean strength would be enough
    need=[]
    for cs in U: w=max(T,key=lambda t: um[(cs,t)]); a=um[(cs,w)]; red=keep(25000) if cs=='D1' else keep(20000) if cs=='D2' else 1.; need.append(dict(case=U[cs][w]['case'],worst_joint=JID[w],use_mean=a,type_A_mean_needed_for_p05_Nm=round(a/red/F05*base['P06R']['mean'],0),factor_on_model_strength=round(a/red/F05,2)))
    wr('required_strength.csv',need); [print('  ',r) for r in need]
    # ---- failure modes at the mean failure moment
    A,Wt,Wy=cal.section(10.,24.); FM=[]; mode=lambda m,j,cl,st,lim,src: FM.append(dict(joint_type=m,check=j,value=cl,limit_mean=st,use=round(cl/st,2),basis=lim,label=src))
    for nm,m,ref,H,L,cover,side in(('A full','A','P06R',24.,23.,None,10.),('B full, open leg end','B','P07L',20.,23.,7.,10.),('B full, offset 4 mm (J01)','FL','P05L',20.,23.,7.,6.),('B short (J08)','FL','P08f',20.,13.5,7.,10.),('A short (J03)','RL','P06L',24.,13.5,None,10.),('A full, offset 4 mm (J02)','A4','P05R',24.,23.,None,6.)):
        A,Wt,Wy=cal.section(10.,H); q=lambda k: max(g(m,ref,l,k) for l in(P,M)); mo=min(PT[(m,ref)][P],PT[(m,ref)][M])
        mode(nm,'tenon bending, edge stress at the shoulder, N/mm2',round(q('tenon_edge_stress'),1),mv('MOR'),'mean bending strength of ash, no notch factor','calculated')
        V=max(q('edge_top_N'),q('edge_bottom_N')); mode(nm,'tenon shear from the edge forces, N/mm2',round(1.5*V/A,2),mv('fv'),'mean block shear strength','calculated')
        mode(nm,'withdrawal alone, N (demand = largest pull in any case)',round(max(max(float(r['N']),0) for r in S if jr.SAME[r['end']]==(m,ref))),round(PT[(m,ref)]['withdrawal']),'cohesive model','calculated')
        mode(nm,'rolling shear in the post, 3 mm average, N/mm2',round(q('tauR'),2),mv('f_rolling_shear'),'cautious value, range 2.4 to 5.6','inferred')
        mode(nm,'shear along the grain in the post, 3 mm average, N/mm2',round(q('tauL'),2),mv('fv'),'mean block shear strength','calculated')
        mode(nm,'tension across the grain in the post, 3 mm average, N/mm2',round(q('t90'),2),mv('ft90_T'),'mean, tangential','calculated')
        mode(nm,'bearing of the shoulder on the post, 3 mm average, N/mm2',round(q('c90'),2),mv('fc90_T'),'mean compression across the grain; local crushing starts near 1.0','calculated')
        if cover: Ash=2*cover*L+10*cover; F0=1.5*mo*1e3/L; mode(nm,'cover above the mortise, plug shear, N',round(q('edge_top_N')),round(Ash*mv('fv')),f'{Ash:.0f} mm2 of shear area; if the cheeks had no glue at all the edge force would be {F0:.0f} N','calculated')
        if side<10: k=max(g(m,ref,l,'t90')/PT[(m,ref)][l] for l in('weak (+)','weak (-)')); w=max(abs(float(r['M_weak_Nm'])) for r in S if jr.SAME[r['end']]==(m,ref)); mode(nm,'side wall 6 mm, tension across the grain from the largest weak-axis moment, N/mm2',round(k*w,2),mv('ft90_T'),f'{w:.1f} N.m weak-axis moment','calculated')
        if L>20: per=(2*(H-10)+np.pi*10)*6; mode(nm,'blind wall 6 mm, push-through force if the shoulder does not touch, N',round(max(max(-float(r['N']),0) for r in S if jr.SAME[r['end']]==(m,ref))),round(per*mv('f_rolling_shear')),'shear around the tenon outline at the rolling shear strength','calculated')
    wr('failure_modes.csv',FM)
    # ---- variants
    V=rd('variants.csv'); B={'A':'A base 10x24x23','B':'B base 10x20x23','FL':'FL v1','RL':'RL v1'}; w=lambda r: min(float(r['M_plus']),float(r['M_minus'])); out=[]
    for r in V:
        f=r['variant'].split()[0]; b=next(x for x in V if x['variant']==B[f] and x['joint']==r['joint']); 
        if r is b: continue
        lab=r['variant'][len(f)+1:]; fam='A' if f=='A' else 'B' if f=='B' else 'C'; out.append(dict(family=fam,label=(f'Corner {JID["P05L"]}/{JID["P08f"]}, ' if f=='FL' else f'Corner {JID["P08r"]}/{JID["P06L"]}, ' if f=='RL' else ('' if f=='A' else 'B: '))+lab+(f': {JID[r["joint"]]}' if fam=='C' else ''),joint=r['joint'],M_weaker_Nm=round(w(r),1),base_Nm=round(w(b),1),gain_pct=round(100*(w(r)/w(b)-1),1),note=r['note'],source='model'))
    out.append(dict(family='A',label='PU instead of PVAc (tests)',joint='all',M_weaker_Nm='',base_Nm='',gain_pct=round(100*(1/.85-1),1),note='Kasal 2015, average; one group was weaker with PU',source='published test'))
    for fam,f,t,h in(('A','twin_2.json','P06R','6x26x23'),('B','twin_6.json','P07L','6x20x23')):          # version 2, corrected x 0.80
        q=json.load(open(OUT/f)); b=next(x['base_Nm'] for x in out if x['family']==fam); m=TWIN*min(q['strong+']['capacity'],q['strong-']['capacity']); out.append(dict(family=fam,label=('' if fam=='A' else 'B: ')+'two tenons '+h,joint=t,M_weaker_Nm=round(m,1),base_Nm=b,gain_pct=round(100*(m/b-1),1),note='version 2; model value x 0.80 (published twin-tenon tests)',source='joint_twin.py'))
    out.sort(key=lambda r:(r['family'],-r['gain_pct'])); wr('variants_summary.csv',out); [print('  ',r['family'],r['label'],r['gain_pct']) for r in out]
    # ---- moment-rotation curves (raw model values)
    import joint_v2 as v2; p=cap.params(); D={}
    for l,name,jid,ids,ov in(('Version 3, type A: 2 x 6 x 26 x 23+25 mm (H02)','v3_twin_2','P06R',['P06R'],v2.MODEL['A'][2]),('Version 3, type B: 2 x 6 x 20 x 23+25 mm (H03)','v3_twin_6','P07L',['P07L'],v2.MODEL['B'][2]),('Version 1, type A: 10 x 24 x 23 mm','v1_A','P06R',['P06R'],None),('Version 1, type B: 10 x 20 x 23 mm','v1_B','P07L',['P07L'],None)):
        J=jr.reduce_one(name,ids,ov); f=TWIN if 'Version 3' in l else 1.; R=J.solve(cap.loadq(J,{jid:np.array([0,0,0,0,-1e3,0.])}),S=p['S'],Gf=p['Gf'],pcap=p['pcap'],grows=(1.08,1.12,1.05,1.2,1.16)); h=R['hist']; D[l]=dict(rot=((h[:,0]-h[:,1]*cap.beam_corr(J,0)*1e6)/1e3).tolist(),M=(f*h[:,1]).tolist())
    json.dump(D,open(OUT/'curves.json','w'))
if __name__=='__main__': main()
