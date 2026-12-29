"""Build and store condensed joint models.  usage: joint_reduce.py part nparts   (models from joint_testdata) -> fea/joint/red/*.pkl"""
import os; [os.environ.__setitem__(k,'1') for k in('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS')]
import sys,pickle,pathlib,time
HERE=pathlib.Path(__file__).resolve().parent; RED=HERE.parent/'fea/joint/red'; RED.mkdir(parents=True,exist_ok=True); sys.path.insert(0,str(HERE))
import joint_core as jc, joint_testdata as td
if __name__=='__main__':
    p,n=int(sys.argv[1]),int(sys.argv[2])
    for i,(k,(post,rails,lc)) in enumerate(td.models().items()):
        f=RED/f'{k}.pkl'
        if i%n!=p or f.exists(): continue
        J=jc.Joint(post,rails,lc=lc,mat=jc.BEECH,half=True,verbose=False).slim(); pickle.dump(J,open(f,'wb')); print(k,J.info,flush=True)
