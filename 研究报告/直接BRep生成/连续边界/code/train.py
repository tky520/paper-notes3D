"""Small permutation-equivariant trigonometric flow, from scratch. No graph labels."""
import argparse, csv, json, math, time
from pathlib import Path
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
from plates import TYPES, mixed, dataset
from boundary_layer import Currents

HALF=math.pi/2


class Block(nn.Module):
    def __init__(self,width,heads=4):
        super().__init__()
        self.heads=heads
        self.n1=nn.LayerNorm(width)
        self.n2=nn.LayerNorm(width)
        self.qkv=nn.Linear(width,3*width)
        self.out=nn.Linear(width,width)
        self.ff=nn.Sequential(nn.Linear(width,width*2),nn.SiLU(),nn.Linear(width*2,width))

    def forward(self,h):
        b,n,d=h.shape
        y=self.qkv(self.n1(h)).view(b,n,3,self.heads,d//self.heads)
        q,k,v=y.permute(2,0,3,1,4).unbind(0)
        a=F.scaled_dot_product_attention(q,k,v)
        h=h+self.out(a.transpose(1,2).reshape(b,n,d))
        return h+self.ff(self.n2(h))


class ChartFlow(nn.Module):
    def __init__(self,kind,width=96,depth=4):
        super().__init__()
        assert kind in ("signed","plain","unsigned")
        self.kind=kind
        self.register_buffer('orientation',F.one_hot(torch.tensor(TYPES,dtype=torch.long),6).float()[None])
        self.register_buffer("freq",torch.tensor([1,2,4,8,16,32])[None]*math.pi)
        self.input=nn.Sequential(nn.Linear(5+6+13,width),nn.SiLU(),nn.Linear(width,width))
        self.early=nn.Sequential(*[Block(width) for _ in range(depth//2)])
        self.coarse=nn.Sequential(nn.LayerNorm(width),nn.Linear(width,5))
        self.geom=Currents()
        self.pre=nn.LayerNorm(width)
        self.exchange=nn.Sequential(nn.Linear(width*2+1,width),nn.SiLU(),nn.Linear(width,width))
        self.late=nn.Sequential(*[Block(width) for _ in range(depth-depth//2)])
        self.output=nn.Sequential(nn.LayerNorm(width),nn.Linear(width,5))

    def forward(self,x,t):
        b,n,_=x.shape
        t=t.reshape(b,1)
        u=t*self.freq
        tag=torch.cat((t,u.sin(),u.cos()),1)[:,None].expand(-1,n,-1)
        h=self.input(torch.cat((x,self.orientation.expand(b,-1,-1),tag),-1))
        h=self.early(h)
        rough=self.coarse(h)
        angle=t[:,:,None]*HALF
        xhat=x*angle.cos()-rough*angle.sin()
        # A true geometry layer inside the vector field. No ground-truth edges.
        # The coarse denoised estimate determines *all* inter-chart messages.
        M=self.geom.message(xhat,.055+.38*angle.sin(),self.kind)
        y=self.pre(h)
        message=torch.cat([y,M@y,M.sum(-1,keepdim=True)],-1)
        h=self.late(h+self.exchange(message))
        return self.output(h),rough


def mix(x,noise,t):
    theta=t[:,None,None]*HALF
    return x*theta.cos()+noise*theta.sin(), noise*theta.cos()-x*theta.sin()


def velocity(net,z,t):
    return net(z,torch.full((len(z),),float(t),device=z.device,dtype=z.dtype))[0]


@torch.no_grad()
def restore(net,x,t):
    angle=t*HALF
    return x*math.cos(angle)-velocity(net,x,t)*math.sin(angle)


@torch.no_grad()
def sample(net,z,nsteps=40):
    # Heun on [1,0] in angle, including the final step. No rejection, retries or guidance.
    steps=np.linspace(1.,0.,nsteps+1)
    for t,s in zip(steps[:-1],steps[1:]):
        h=(s-t)*HALF
        v=velocity(net,z,t)
        z=z+(h*.5)*(v+velocity(net,z+h*v,s))
    return z


def load_net(path,device):
    ck=torch.load(path,map_location=device,weights_only=True)
    net=ChartFlow(ck['kind'],ck['width'],ck['depth']).to(device)
    net.load_state_dict(ck['state'])
    return net.eval()


def train(args,kind,seed,device):
    path=args.out/f"{kind}_{seed}"
    path.mkdir(parents=True,exist_ok=False)
    torch.manual_seed(seed)
    net=ChartFlow(kind,args.width,args.depth).to(device)
    nparams=sum(x.numel() for x in net.parameters())
    optimizer=torch.optim.AdamW(net.parameters(),lr=args.lr,weight_decay=.01,fused=device.type=="cuda")
    schedule=torch.optim.lr_scheduler.OneCycleLR(optimizer,max_lr=args.lr,total_steps=args.steps,
                          pct_start=.08,div_factor=8.,final_div_factor=10.,cycle_momentum=False)
    data=torch.from_numpy(mixed(args.pool,seed+20)).to(device)
    # Diagnostic held-out samples of seen families, not the unseen-pattern test.
    val=torch.from_numpy(mixed(256,seed+4000)).to(device)
    gen=torch.Generator(device=device).manual_seed(seed+5000)
    valnoise=torch.randn(val.shape,generator=gen,device=device)
    valt=torch.linspace(.01,.99,len(val),device=device)
    valx,valv=mix(val,valnoise,valt)
    del valnoise
    log=path/"training.csv"
    print(f"{kind} {seed}, {nparams} parameters, {device}",flush=True)
    with log.open("w",encoding="utf-8",newline="") as file:
        w=csv.writer(file)
        w.writerow(["step","loss","coarse","val_v_mse","wall_seconds","lr","peak_pytorch_alloc_MiB"])
        started=time.perf_counter()
        buf=[]
        for it in range(1,args.steps+1):
            ids=torch.randint(0,len(data),(args.batch,),device=device)
            x=data[ids]
            t=torch.rand(args.batch,device=device)
            z,v=mix(x,torch.randn_like(x),t)
            pred,aux=net(z,t)
            main=F.mse_loss(pred,v)
            coarse=F.mse_loss(aux,v)
            loss=main+.25*coarse
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            optimizer.step()
            schedule.step()
            buf.append(torch.stack([main.detach(),coarse.detach()]))
            if it==1 or it%args.log==0 or it==args.steps:
                with torch.no_grad():
                    vloss=torch.stack([F.mse_loss(net(z0,t0)[0],v0)
                        for z0,t0,v0 in zip(valx.split(64),valt.split(64),valv.split(64))]).mean().item()
                if not math.isfinite(vloss):
                    raise RuntimeError("Training diverged")
                a,b=torch.stack(buf).mean(0).tolist()
                buf.clear()
                secs=time.perf_counter()-started
                peak=torch.cuda.max_memory_allocated()/2**20 if device.type=="cuda" else 0
                w.writerow([it,a,b,vloss,secs,schedule.get_last_lr()[0],peak])
                file.flush()
                print(f"{kind} {seed} step {it}, val {vloss:.6f}, {secs:.1f} s, peak {peak:.0f} MiB",flush=True)
                if it%2000==0 or it==args.steps:
                    # Evaluation uses only the last checkpoint. This is also the recovery point.
                    temp=path/"writing.tmp"
                    torch.save(dict(state=net.state_dict(),width=args.width,depth=args.depth,step=it,
                                         seed=seed,kind=kind),temp)
                    temp.replace(path/"model.pt")
    if device.type=="cuda":
        torch.cuda.empty_cache()


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--kinds",nargs="+",default=["plain","unsigned","signed"])
    p.add_argument("--seeds",type=int,nargs="+",default=[17,31,53])
    p.add_argument("--steps",type=int,default=8000)
    p.add_argument("--log",type=int,default=500)
    p.add_argument("--batch",type=int,default=64)
    p.add_argument("--pool",type=int,default=49152)
    p.add_argument("--width",type=int,default=96)
    p.add_argument("--depth",type=int,default=4)
    p.add_argument("--lr",type=float,default=.00065)
    p.add_argument("--device",default="cuda" if torch.cuda.is_available() else "cpu")
    args=p.parse_args()
    args.out.mkdir(exist_ok=False,parents=True)
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision('highest')
    device=torch.device(args.device)
    conf=vars(args).copy()
    conf.update(torch=str(torch.__version__),numpy=str(np.__version__),cuda=torch.version.cuda,
        gpu=torch.cuda.get_device_name(device) if device.type=="cuda" else None)
    (args.out/"config.json").write_text(json.dumps(conf,default=str,indent=2),encoding="utf-8")
    for seed in args.seeds:
        for kind in args.kinds:
            train(args,kind,seed,device)


if __name__=="__main__":
    main()
