"""Rail-end forces of every joint and load case from the frame model (demand.py), signed, in the local axes of joint_core.
[N, Vy, Vt, T, Mt, My]: N + = pull out, Vy + = rail pushed up, Vt along the third axis (+z for e rails, +x for z rails), T torsion,
Mt + = compresses the TOP edge of the rail end (bottom opens), My = weak axis.  N, N.mm"""
import sys,pathlib; HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import numpy as np
COMP=('N','Vy','Vt','T','Mt','My')
def local(tag,sf):
    e=tag[-1] in 'LR'; sg=1 if tag[-1] in 'Lr' else -1; F=np.array(sf[:3]); M=np.array(sf[3:6])
    if e: return np.array([sg*F[0],F[1],F[2],M[0],sg*M[2],-sg*M[1]])
    # z rails: local axes of frame3d are (Z, F, -E); M_z = M0, M_y = M1, M_x = -M2
    return np.array([sg*F[0],F[1],-F[2],-M[0],-sg*(-M[2]),sg*M[1]])
def all_cases():
    import demand as dm; out={}
    for c in dm.CASES:
        fr,r,sf=dm.case(c); out[c]={j:local(j,sf[j]) for j in dm.JT}
    return out
if __name__=='__main__':
    A=all_cases(); np.set_printoptions(precision=1,suppress=True,linewidth=160)
    for c,d in A.items():
        print(c)
        for j,v in d.items(): print('  ',j,v/[1,1,1,1e3,1e3,1e3])
