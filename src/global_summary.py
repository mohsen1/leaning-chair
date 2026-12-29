"""Collects the engineering results for the web manual, the CAD notes and the reports -> fea/summary.json.  Run it last.
usage: global_summary.py            (needs the outputs of global_run, global_calib, global_dyn, joint_report, joint_twin_combined, sensitivity, impact, global_triangle, stability, global_seat_even, global_backload)"""
import os, sys, json, csv, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(ROOT, 'fea'); J = lambda *p: json.load(open(os.path.join(F, *p)))
JT = ['P05L', 'P05R', 'P06L', 'P06R', 'P07L', 'P07R', 'P08r', 'P08f', 'P09r', 'P09f', 'P10r', 'P10f', 'P11r', 'P11f']; JID = {j: 'J%02d' % (i+1) for i, j in enumerate(JT)}
PLAIN = dict(U1='A heavy person (110 kg) sits in the middle', U2='A heavy person (110 kg) sits off centre and leans back', S1='Laboratory test: 1300 N (130 kg) pressed on the seat', S2='Laboratory test: hard push against the back while 145 kg press on the seat',
             S3='Laboratory test: 130 kg on the front edge of the seat', S4='Laboratory test: chair pushed forward from behind while loaded', S5a='Laboratory test: chair pushed sideways, in the direction it leans', S5b='Laboratory test: chair pushed sideways, against the lean',
             D1='Laboratory test: seat and back loaded 25,000 times', D2='Laboratory test: front corner loaded 20,000 times')
MOVE = dict(U1=0, U2=2, S1=0, S2=2, S3=0, S4=2, S5a=0, S5b=0, D1=2, D2=0)
KSN = 0.0802; keep = lambda n: 1-KSN*math.log10(n)          # share of the short-term strength left after n load cycles (clear ash in bending, research/material_ash.json; no data for glued joints)

RULE = 'go: mean of three samples at least 1.15 x the highest calculated laboratory moment (capped at the calculated expected mean when demand approaches capacity), none below 0.90 x; do not build: mean below 1.00 x; in between: improve fit or epoxy gluing and break three new samples'
# names of the three outcomes: the same words in every document
OUTCOMES = ['As strong as calculated: build, for normal careful sitting', 'Weaker than calculated: only for one calm adult, loading stops at 100 kg, or improve the gluing and break three new samples', 'Do not build']


def hyp(r, j): return float(np.hypot(*r['joints'][j]['M'][1:]))
def side(r, j): return 'minus' if (r['joints'][j]['M'][2] > 0) == (j[-1] in 'Lr') else 'plus'


def strength_v1():
    """version 1 joints (one 10 mm tenon) by the same joint model, same bond level"""
    p = os.path.join(F, 'joint', 'capacity_v1.json'); d = json.load(open(p)); return {JID[j]: dict(plus=d[j]['M_mean_top_compressed_Nm'], minus=d[j]['M_mean_bottom_compressed_Nm']) for j in JT}


V1_ARCHIVE = {
    ('J02', 'S5a'): (56.5, 48.0), ('J04', 'S5a'): (40.7, 48.5), ('J09', 'S2'): (49.7, 48.5),
    ('J13', 'S2'): (48.0, 48.5), ('J07', 'S2'): (39.9, 43.3), ('J03', 'S2'): (21.1, 29.9),
    ('J01', 'S5b'): (36.2, 34.2), ('J08', 'S4'): (13.3, 25.1), ('J10', 'S4'): (17.5, 39.4),
    ('J09', 'D1'): (33.5, 48.5), ('J09', 'U2'): (23.1, 48.5), ('J02', 'U1'): (14.5, 48.0),
}


def main():
    R = J('global', 'solid_h10.json'); v1p = os.path.join(F, 'global', 'v1', 'solid_h10.json')
    R1 = json.load(open(v1p)) if os.path.exists(v1p) else None
    C = J('joint_capacity.json'); V1 = strength_v1(); cap = lambda r, j: C[JID[j]][f'M_mean_{side(r, j)}_Nm']; CO = {}
    for m in ('A', 'B', 'FL', 'RL'):
        p = os.path.join(F, 'joint', f'combined_{m}.json')
        for q in (json.load(open(p)).values() if os.path.exists(p) else []):
            for x in q['joints']: CO[(q['case'], x)] = q['use_of_mean']
    UM = {(r['case'].split()[0], r['joint']): float(r['util_mean']) for r in csv.DictReader(open(os.path.join(F, 'joint', 'utilisation_static_v2.csv')))}          # larger of beam and solid model, all end forces, share of the mean strength
    WK = {r['case'].split()[0]: float(r['factor_on_mean_strength_for_p05']) for r in csv.DictReader(open(os.path.join(F, 'joint', 'required_strength_v2.csv')))}          # weak joint (5 %), D1 and D2 against the strength left
    UF, = ({(r['case'].split()[0], r['joint']): float(r[q]) for r in csv.DictReader(open(os.path.join(F, 'joint', 'utilisation_static_v2.csv')))} for q in ('util_mean_frame_forces',)); PAIR = dict(J01='J08', J08='J01', J03='J07', J07='J03')
    out = dict(status='complete, version 3 (loose twin tenons H02..H07 + structural toughened epoxy + flat-cut 10 deg feet). Calculated, not tested.', note='Moments in N.m from the solid model of the whole chair with flat-cut feet and backrest load on the true seat centreline. Strength = 0.80 x calibrated loose-twin-tenon joint model (epoxy bondline stiffness, conservative Kasal cohesive baseline), mean value. use_percent = bending alone; combined_use_percent = same joint with all end forces together. Seen from the front the chair leans right, for the person sitting on it left.',
               capacity={k: C[k]['M_mean_Nm'] for k in C if k[0] == 'J'}, capacity_weak_piece={k: C[k]['M_p05_Nm'] for k in C if k[0] == 'J'}, cases=[],
               report_note='report_joint, report_use_percent: the larger value of the beam model and the solid model, all end forces together, share of the mean strength. D1 and D2 count against the strength that is left after the load cycles (report_basis). report_use_percent_weak_joint: the same divided by 0.57, the share for a weak joint (1 in 20). Over 100 = the joint is overloaded. In per_joint the value counts against the short-term strength in every case.')
    for k in ('U1', 'U2', 'S1', 'S2', 'S3', 'S4', 'S5a', 'S5b', 'D1', 'D2'):
        r = R[k]; u = {j: hyp(r, j)/cap(r, j) for j in JT}; j = max(u, key=u.get); cu = {x: v for (c, x), v in CO.items() if c == k}; w = max(cu, key=cu.get) if cu else None
        e = dict(id=k, name=r['name'], plain_name=PLAIN[k], worst_joint=JID[j], moment_Nm=round(hyp(r, j), 1), mean_strength_Nm=cap(r, j), use_percent=round(100*u[j]), combined_use_percent=round(100*CO[(k, JID[j])]) if (k, JID[j]) in CO else None, back_movement_mm=round(abs(r['disp_world_mm']['back rail centre'][MOVE[k]]), 1))
        if w: e.update(combined_worst_joint=w, combined_worst_use_percent=round(100*cu[w]))
        if k in ('D1', 'D2'): n = 25000 if k == 'D1' else 20000; e.update(cycles=n, strength_left_percent=round(100*keep(n)), use_of_reduced_strength_percent=round(100*(cu[w] if w else u[j])/keep(n)))
        # fields for the manual: the larger of both models (beam and solid), all end forces together; D1 and D2 against the strength that is left after the load cycles
        red = keep(n) if k in ('D1', 'D2') else 1.; rj = max((x for (c, x) in UM if c == k), key=lambda x: (UM[(k, x)], -int(x[1:]))); pj = PAIR.get(rj)
        e.update(report_joint=rj, report_joint_pair=f'{rj} with {pj}' if pj else rj, report_use_percent=round(100*UM[(k, rj)]/red), report_use_percent_weak_joint=round(100*WK[k]), report_basis=f'strength left after {n:,} loads, {100*red:.0f} % of the short-term strength' if red < 1 else 'short-term strength', report_model='beam model' if UF[(k, rj)] >= UM[(k, rj)]-1e-9 else 'solid model')
        out['cases'].append(e)
    out['per_joint'] = {JID[j]: {k: dict(moment_Nm=round(hyp(R[k], j), 1), use_percent=round(100*hyp(R[k], j)/cap(R[k], j)), combined_use_percent=round(100*CO[(k, JID[j])]) if (k, JID[j]) in CO else None, report_use_percent=round(100*UM[(k, JID[j])])) for k in ('U1', 'U2', 'S1', 'S2', 'S3', 'S4', 'S5a', 'S5b', 'D1', 'D2')} for j in JT}
    D = J('global', 'dynamics.json'); s = D['stiffness_with_800N_seat_load_feet_held']; out['sway'] = dict(back_movement_mm={e['id']: e['back_movement_mm'] for e in out['cases']}, stiffness_N_per_mm={k: round(v['N_per_mm_at_seat']) for k, v in s.items() if 'N_per_mm_at_seat' in v}, twist_Nm_per_degree=round(s['torsion about the vertical axis']['Nm_per_deg']), first_frequencies_Hz=[round(x) for x in D['modes']['standing, shoulders closed']['f_Hz'][:3]], note='perfect joints; a real chair moves more')
    S = J('global', 'sensitivity.json'); BO = ('S1', 'S2', 'S4', 'S5a', 'S5b', 'D2', 'U1', 'U2'); A = S['all_forces']; ORD = ('U1', 'U2', 'S1', 'S2', 'S3', 'S4', 'S5a', 'S5b', 'D1', 'D2'); p1 = lambda x: round(100*x, 1)
    out['monte_carlo'] = {k: p1(S['cases'][k]['prob_overload']) for k in BO}; out['monte_carlo_note'] = f"BENDING ONLY, too low in most cases, kept for comparison: share of {S['n']} simulated chairs in which at least one joint is overloaded, percent (beam model). Show monte_carlo_all_forces instead"
    out['monte_carlo_all_forces'] = {k: p1(A['larger'][k]['share_overloaded']) for k in ORD}
    out['monte_carlo_all_forces_note'] = f"share of {A['n']} simulated chairs in which at least one joint is overloaded, percent, with all joint forces together (larger of beam and solid model); D1 and D2 against the strength left after the load cycles"
    out['monte_carlo_all_forces_solid_model_only'] = {k: p1(A['solid'][k]['share_overloaded']) for k in ORD}
    I = J('global', 'impact.json'); out['drop'] = [dict(height_mm=h, force_N=round(q['peak_force_N'], -1), joint=q['highest_use_joint'], moment_Nm=round(q['highest_use_moment_Nm'], 1), use_percent=round(100*q['highest_use']), use_percent_second_assumption=round(100*q['second_assumption_full_damping']['highest_use'])) for h in (5, 10, 15, 25, 50, 100, 200) for q in [I[f'person110_drop{h}']]]
    q = I['EN1728_pad200']; out['impact_test'] = dict(name='EN 1728 seat impact, 25 kg from 180 mm, assumed pad stiffness 200 N/mm', force_N=round(q['peak_force_N'], -1), joint=q['highest_use_joint'], moment_Nm=round(q['highest_use_moment_Nm'], 1), use_percent=round(100*q['highest_use']))
    T = J('global', 'triangle_solid.json')['cases']; B = J('global', 'triangle_beam.json'); g = lambda a: round(a, 1); t = lambda k: {'without': g(T[f'{k}, without seat']['N_per_mm_front_rail']), 'with': g(T[f'{k}, with seat']['N_per_mm_front_rail'])}
    out['triangle'] = dict(unit='N per mm sideways push at the middle of the front rail', beam={'without': g(B['lean 10']['without']), 'with': g(B['lean 10']['with'])}, solid=t('tight'), solid_shoulders_open=t('open'), beam_by_joint_stiffness=B['by_joint_stiffness'])
    st = J('global', 'stability.json')['10']; n = st['en1022']; m = lambda k: n[k]['net_Nm']; out['stability'] = dict(sideways_right_margin_Nm=m('Sideways, lean side (7.3.4)'), corner_right_margin_Nm=m('Corner front, lean side (7.3.3)'), sideways_left_margin_Nm=m('Sideways, other side (7.3.4)'), corner_left_margin_Nm=m('Corner front, other side (7.3.3)'), forwards_margin_Nm=m('Forwards (7.3.1)'), rearwards_margin_Nm=m('Rearwards (7.3.6)'), push_down_on_lean_side_edge_tips_empty_chair_N=round(J('global', 'stability.json')['press_down_empty']['outer edge of the lean-side rail']['force_to_tip_N']), recommended_offset_limit_mm=round(J('global', 'stability.json')['sitting_limit_mm']), offset_limit_everyday_mm=round(min(q['limit_real'] for q in st['offset_table'])), flat_foot_area_mm2=st.get('flat_foot_area_mm2'), flat_foot_pressure_MPa=st.get('flat_foot_pressure_MPa'), en12520_backward_fall_note='EN 12520 Test 13 (backward fall impact onto rear posts) is not dynamically simulated; chair mass is ~5.5 kg with flat-cut rear feet and should be checked on a physical prototype.', note='right = seen from the front = the left hand of the person sitting on the chair. Negative = fails EN 1022 by calculation')
    mem_p = os.path.join(F, 'global', 'members_h10.json')
    if os.path.exists(mem_p):
        mem = json.load(open(mem_p))
        dom_rows = [(v['lip_shear_MPa'], v['slot_bearing_MPa'], v['V_vert_N'], k, did, v['lip_shear_use_p05'])
                    for k, r in mem.get('cases', {}).items() for did, v in r.get('seat_dominos', {}).items()]
        if dom_rows:
            mx = max(dom_rows)
            out['seat_dominos'] = dict(worst_case=mx[3], worst_domino=mx[4], max_V_vert_N=mx[2],
                                       max_lip_shear_MPa=mx[0], max_slot_bearing_MPa=mx[1], max_lip_shear_use_p05=mx[5],
                                       note='Explicit check of all 6 beech 8x40 seat Dominos (D1..D6) and the 5.9 mm ash seat lip above/below the 8 mm slot')
    E = J('global', 'seat_even.json'); keys = ('seat_thickness_mm', 'seat_mass_kg', 'mass_kg', 'centre_of_gravity_mm', 'en1022_margin_Nm', 'limit_80kg_lean_side_mm', 'push_down_on_lean_side_edge_tips_empty_chair_N', 'sideways_push_at_seat_tips_empty_chair_N'); b = E['beam_model']['largest_change_Nm']
    out['seat_even'] = dict(note="the alternative part P12, an even board (chair_params.SEAT_FORM 'even'); all other parts are the same. Both seats fail the same two EN 1022 cases by calculation. The solid model was not run with the even seat; in the beam model no joint moment changes by more than the value in joint_moment_change_max_Nm", even={k: E['even'][k] for k in keys}, wedge={k: E['wedge'][k] for k in keys}, difference=E['difference'], joint_moment_change_max_Nm=b['Nm'], joint_moment_change_where=f"{b['joint']}, {b['case']}, beam model")
    B = J('global', 'back_load.json'); q = B['back_load_N']; af = B.get('all_forces_S2', {}); out['back_load'] = dict(note='Version 3 applies the EN 1728 backrest load at the true seat centreline X = xs (where the loading pad acts); the old high-end bound is reported for comparison', S2_used_N=q['S2']['used'], S2_centre_line_N=q['S2']['centre_line'], S2_high_end_bound_N=q['S2'].get('high_end_bound'), D1_used_N=q['D1']['used'], D1_centre_line_N=q['D1']['centre_line'], D1_high_end_bound_N=q['D1'].get('high_end_bound'), use_in_S2_all_forces_percent={k: dict(used=round(100*v['use_now']), centre_line=round(100*v['use_centre_line']), high_end_bound=round(100*v.get('use_high_end_bound', v['use_now']))) for k, v in af.items()}, estimate='end forces superposed from the solid model, then the joint model')
    out['v1_v2'] = []
    for j, k in (('P05R', 'S5a'), ('P06R', 'S5a'), ('P09r', 'S2'), ('P11r', 'S2'), ('P08r', 'S2'), ('P06L', 'S2'), ('P05L', 'S5b'), ('P08f', 'S4'), ('P09f', 'S4'), ('P09r', 'D1'), ('P09r', 'U2'), ('P05R', 'U1')):
        if R1 is not None: m1, s1 = round(hyp(R1[k], j), 1), V1[JID[j]][side(R1[k], j)]
        else: m1, s1 = V1_ARCHIVE[(JID[j], k)]
        out['v1_v2'].append(dict(joint=JID[j], case=k, moment_v1=m1, strength_v1=s1, moment_v2=round(hyp(R[k], j), 1), strength_v2=cap(R[k], j)))
    # limits for the sample joints. Rule: go = min(ceil(1.15 x demand), floor(expected_mean)) so go never exceeds expected mean, no sample below 0.90 x demand, stop below demand.
    lab = ('S1', 'S2', 'S3', 'S4', 'S5a', 'S5b'); st_ = {}; NOM = J('global', 'sensitivity.json')['nominal']
    lift = max(v/(keep(25000) if c == 'D1' else keep(20000) if c == 'D2' else 1) for (c, x), v in UM.items())        # by this factor every joint must be stronger than its calculated mean so that an average chair stays at 100 % in every case, D1 and D2 included
    for typ, js in (('type_A', [j for j in JT if C[JID[j]]['type'] == 'A']), ('type_CB', ['P05L']), ('type_KA', ['P06L'])):
        k, j = max(((k, j) for k in lab for j in js), key=lambda x: hyp(R[x[0]], x[1])); d = round(hyp(R[k], j), 1); jj = {'type_A': 'J09', 'type_CB': 'J01', 'type_KA': 'J03'}[typ]; co = [(100*v, c, x) for (c, x), v in CO.items() if c in lab and x in {JID[i] for i in js}]; w = max(co) if co else None; em = C[jj]['M_mean_Nm']
        k2, j2 = max(((k, j) for k in lab if k in NOM for j in js), key=lambda x: NOM[x[0]]['M'][x[1]])
        go_m = min(math.ceil(round(1.15*d, 3)), math.floor(em))
        go_m = max(go_m, math.ceil(d))
        st_[typ] = dict(joint=jj, demand_Nm=d, demand_from=f'{JID[j]}, {k}, solid model version 3', demand_second_model_Nm=round(NOM[k2]['M'][j2]), demand_second_model_from=f'{JID[j2]}, {k2}, beam model', expected_mean_Nm=round(em, 1) if typ == 'type_KA' else round(em), go_mean_Nm=go_m, go_min_Nm=math.ceil(round(.90*d, 3)), stop_below_Nm=math.ceil(d), full_test_needed_Nm=math.ceil(lift*em))
        if w: st_[typ].update(all_forces_equivalent_Nm=round(w[0]/100*em, 1), all_forces_from=f'{w[2]}, {w[1]}: use {w[0]:.0f} % with all end forces')
    outnote = f"None of this shows that the chair passes the European strength test EN 12520. For that, J09 would need about {st_['type_A']['full_test_needed_Nm']} N.m, J01 about {st_['type_CB']['full_test_needed_Nm']} N.m, and J03 about {st_['type_KA']['full_test_needed_Nm']} N.m."
    out['sample_test'] = dict(rule=RULE, outcomes=OUTCOMES, outcomes_note=outnote, samples_total=9, **st_)
    json.dump(out, open(os.path.join(F, 'summary.json'), 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k != 'per_joint'}, indent=1))


if __name__ == '__main__': main()
