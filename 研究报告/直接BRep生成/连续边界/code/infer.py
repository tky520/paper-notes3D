"""Fixed-seed generation, restoration, and a shared analytic closure corrector."""
from __future__ import annotations
from pathlib import Path
import math, argparse, csv
import numpy as np
import torch
from boundary_layer import Currents
from train import HALF, restore, sample, load_net
from plates import dataset

# All numbers refer to the unnormalised coordinates of plates.py.
SCHEDULE=((.24,24),(.13,24),(.055,24),(.022,24))
TASKS=('train','unseen','ring')
TIMES=(.08,.20)


def correct(x,lmbd=1.,schedule=SCHEDULE):
    """Minimize whole-boundary RKHS energy + displacement without any matches.

    Per-coordinate scaling accounts for the log width parameter. A common
    deterministic step schedule is used for every sample and checkpoint.
    """
    op=Currents().to(x.device)
    x0=x.detach()
    z=x0.clone()
    metric=x.new_tensor([1.,1.,1.,7.,7.])
    for s,n in schedule:
        for i in range(n):
            z.requires_grad_(True)
            e=op.energy(z,s)
            fidelity=lmbd*((z-x0).square()/metric).sum((-1,-2))
            g=torch.autograd.grad((e+fidelity).sum(),z)[0]
            with torch.no_grad():
                step=.115*s*s
                dz=(-metric*g*step).clamp(min=-s/2,max=s/2)
                z=z+dz
    return z.detach()


def solve_chunks(x,device,chunk=64):
    x=torch.tensor(x,device=device)
    return torch.cat([correct(a) for a in x.split(chunk)]).cpu().numpy()


def examples(n):
    for j,key in enumerate(TASKS):
        target=dataset(n,key,8550+j)
        noise=np.random.default_rng(76300+j).standard_normal(target.shape).astype('float32')
        for t in TIMES:
            a=t*HALF
            z=math.cos(a)*target+math.sin(a)*noise
            yield f"{key}_{round(100*t):02}",z,target,t


def run(net,device,out,n,n_gen,nsteps,chunk=64,project=True):
    out.mkdir(exist_ok=False,parents=True)
    for name,z,target,t in examples(n):
        X=torch.tensor(z,device=device)
        if net is None:
            # Convert the noisy input back to an unbiased estimate of x0.
            pred=z/math.cos(HALF*t)
        else:
            pred=torch.cat([restore(net,x,t) for x in X.split(chunk)]).cpu().numpy()
        data=dict(raw=pred,target=target)
        if project:
            data['corrected']=solve_chunks(pred,device,chunk)
        np.savez(out/(name+".npz"),**data)
    if net is not None:
        z=np.random.default_rng(97270).standard_normal((n_gen,32,5)).astype("float32")
        X=torch.tensor(z,device=device)
        pred=torch.cat([sample(net,x,nsteps) for x in X.split(chunk)]).cpu().numpy()
        data=dict(raw=pred)
        if project:
            data['corrected']=solve_chunks(pred,device,chunk)
        np.savez(out/"generation.npz",**data)
    print(f"Inference finished for {out.name}",flush=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--models",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--names",nargs="+",default=["input"]+[f"{k}_{j}" for j in (17,31,53) for k in ("plain","unsigned","signed")])
    p.add_argument("--n",type=int,default=128)
    p.add_argument("--gen",type=int,default=256)
    p.add_argument("--steps",type=int,default=40)
    p.add_argument("--device",default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--no-project",action="store_true")
    args=p.parse_args()
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision('highest')
    device=torch.device(args.device)
    for name in args.names:
        if name=="input":
            net=None
        else:
            net=load_net(args.models/name/"model.pt",device)
        run(net,device,args.out/name,args.n,args.gen,args.steps,project=not args.no_project)


if __name__=="__main__":
    main()
