"""Unpaired face-boundary quadrature on the earlier SHA-256 verified STEP corpus."""
from __future__ import annotations
from pathlib import Path
import argparse, csv, sys
from collections import defaultdict
import numpy as np
from sklearn.metrics import average_precision_score
from OCP.GCPnts import GCPnts_AbscissaPoint
from OCP.Message import Message
from OCP.TopAbs import TopAbs_WIRE
from OCP.BRepTools import BRepTools_WireExplorer
from measure import matrices, length_readouts

sys.path.append(str(Path(__file__).resolve().parents[2]/"pilot"))
from probe import (local_file, read_manifest, read_step, index_parts, TopAbs_FACE, TopAbs_EDGE,
                   TopExp_Explorer, TopoDS, TopAbs_REVERSED, TopAbs_FORWARD, diagonal,
                   BRepAdaptor_Curve2d, BRepAdaptor_Surface, BRepAdaptor_Curve, TOOL, lift)


def rows_to_csv(rows, path):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def contour(edge,face,scale,ds):
    # Evaluate this use's own UV trace and chart. No cross-face 3D curve positions.
    pc = BRepAdaptor_Curve2d(edge,face)
    surf = BRepAdaptor_Surface(face)
    def value(t):
        uv=pc.Value(float(t))
        return surf.Value(uv.X(),uv.Y()).Coord()
    start,end=pc.FirstParameter(),pc.LastParameter()
    if edge.Orientation()==TopAbs_REVERSED:
        start,end=end,start
    if not abs(start-end)>0:
        return np.empty((0,3)), np.empty((0,3))
    # Refine in parameter space until chord length loss and sagitta are small.
    ts=np.linspace(start,end,9)
    p=np.asarray([value(t) for t in ts])/scale
    for _ in range(13):
        mid=(ts[1:]+ts[:-1])/2
        q=np.asarray([value(t) for t in mid])/scale
        residual=np.linalg.norm(q-(p[1:]+p[:-1])/2,axis=-1)
        if residual.max()<ds*.025:
            break
        new=np.empty(2*len(p)-1)
        new[::2],new[1::2]=ts,mid
        ts=new
        v=np.empty((len(ts),3))
        v[::2],v[1::2]=p,q
        p=v
    if not np.all(np.isfinite(p)):
        raise ValueError("Nonfinite chart")
    return p[:-1],p[1:]


def sample_wire(wire,face,scale,ds,rng):
    # Erase edge boundaries by stratifying once over the entire wire.
    edges=BRepTools_WireExplorer(wire,face)
    a,b=[],[]
    seen=0
    while edges.More():
        edge=TopoDS.Edge_s(edges.Current())
        seen+=1
        if not TOOL.Degenerated_s(edge):
            src,dst=contour(edge,face,scale,ds)
            a.extend(src)
            b.extend(dst)
        edges.Next()
    if not len(a):
        return None,seen
    start=np.array(a)
    direction=np.array(b)-start
    length=np.linalg.norm(direction,axis=1)
    keep=length>1e-14
    if not np.any(keep):
        return None,seen
    start,direction,length=start[keep],direction[keep],length[keep]
    d=direction/length[:,None]
    cum=np.r_[0,np.cumsum(length)]
    n=max(12, int(np.ceil(cum[-1]/ds)))
    step=cum[-1]/n
    pos=(np.arange(n)+rng.random())*step
    idx=np.searchsorted(cum,pos,side='right')-1
    x=start[idx]+d[idx]*(pos-cum[idx])[:,None]
    return (x,d[idx],np.full(n,step)),seen


def get_points(model,ds,rng):
    scale=diagonal(model)
    fs=index_parts(model,TopAbs_FACE)
    x,t,w,f=[],[],[],[]
    order=rng.permutation(fs.Extent())
    visited=0
    for j in range(fs.Extent()):
        face=TopoDS.Face_s(fs.FindKey(j+1))
        wx=TopExp_Explorer(face,TopAbs_WIRE)
        while wx.More():
            wire=TopoDS.Wire_s(wx.Current())
            data,n=sample_wire(wire,face,scale,ds,rng)
            visited+=n
            if data is not None:
                x.append(data[0])
                t.append(data[1])
                w.append(data[2])
                f.append(np.full(len(data[2]),order[j],np.int32))
            wx.Next()
    # Use exact edge identities only in the separate answer key.
    return (np.vstack(x),np.vstack(t),np.concatenate(w),np.concatenate(f),fs.Extent()),order,visited


def labels(model,order):
    fs=index_parts(model,TopAbs_FACE)
    es=index_parts(model,TopAbs_EDGE)
    scale=diagonal(model)
    uses=defaultdict(list)
    visited=0
    for j in range(fs.Extent()):
        face=TopoDS.Face_s(fs.FindKey(j+1))
        ex=TopExp_Explorer(face,TopAbs_EDGE)
        while ex.More():
            e=TopoDS.Edge_s(ex.Current())
            uses[es.FindIndex(e)].append((order[j],e,face))
            ex.Next()
            visited+=1
    mass=np.zeros((len(order),len(order)))
    tangent=np.zeros_like(mass)
    mult=np.zeros_like(mass,dtype=int)
    flags=defaultdict(int)
    for k,lst in uses.items():
        e=TopoDS.Edge_s(es.FindKey(k))
        if TOOL.Degenerated_s(e):
            flags["deg"]+=1
            continue
        if len(lst)!=2:
            flags["open"]+=1
            continue
        (i,e1,f1),(j,e2,f2)=lst
        if e1.Orientation()==e2.Orientation():
            flags["orient"]+=1
        if i==j:
            flags["seam"]+=1
            continue
        c=BRepAdaptor_Curve(e)
        length=GCPnts_AbscissaPoint.Length_s(c,1e-8*scale)/scale
        times=np.linspace(c.FirstParameter(),c.LastParameter(),33)[1:-1]
        _,na=lift(e1,f1,times)
        _,nb=lift(e2,f2,times)
        smooth=np.max(np.linalg.norm(np.cross(na,nb),axis=1))<=np.sin(np.pi/180)
        flags['gentle_edges']+=int(smooth)
        for a,b in [(i,j),(j,i)]:
            mass[a,b]+=length
            tangent[a,b]+=length*int(smooth)
            mult[a,b]+=1
    return mass,tangent,mult,flags,visited


def evaluate(pred,truth,soft,mult,cutoff):
    error=np.abs(pred-truth)
    pos=truth>0
    possible=(pred>=cutoff)
    tp=np.count_nonzero(pos & possible)
    only_smooth=pos & (abs(soft-truth)<1e-11)
    m=mult>1
    return dict(loss_sum=float(error.sum()), mass=float(truth.sum()),
        rel_mae=error.sum()/max(1e-14,truth.sum()) if pos.any() else "",
        false_length=float(pred[~pos].sum()),
        ap=float(average_precision_score(pos,pred)) if pos.any() else "",
        tp=tp, fp=np.count_nonzero(~pos & possible), fn=np.count_nonzero(pos & ~possible),
        pos=int(pos.sum()), near_tp=np.count_nonzero(only_smooth & possible), near_n=int(only_smooth.sum()),
        multi_tp=np.count_nonzero(m & possible), multi_n=int(m.sum()),
        multi_err=error[m].sum(), multi_mass=truth[m].sum())


def run(src,path,output,ds,sigmas,noise,cutoff,seed,save_npz):
    model=read_step(path)
    rng=np.random.default_rng(seed)
    (x,t,w,f,nf),order,seen=get_points(model,ds,rng)
    truth,soft,mult,flags,expected=labels(model,order)
    stat=dict(group=src['group'],file=src['file'],faces=nf,samples=len(x),seen=seen,expected=expected,
              nondeg_cross=mult.sum()//2,seams=flags['seam'],orientation_issues=flags['orient'],
              unpaired=flags['open'],gentle_edges=flags['gentle_edges'],
              truth_pairs=np.count_nonzero(truth)//2,multiple_pairs=(mult>1).sum()//2)
    if src['group']=='examples' and seen!=expected:
        raise ValueError((src['file'],seen,expected))
    if save_npz:
        np.savez_compressed(output/(src["sha256"]+".npz"),x=x,t=t,w=w,f=f,nf=nf,truth=truth,mult=mult)
    ii=np.triu_indices(nf,k=1)
    rows=[]
    shifts=np.random.default_rng(seed+123456).normal(size=(nf,3))
    for sd in noise:
        mats=matrices(x+sd*shifts[f],t,w,f,nf,sigmas)
        for name,sigma,y in length_readouts(mats,sigmas):
            stats=evaluate(y[ii],truth[ii],soft[ii],mult[ii],cutoff)
            rows.append(dict(group=src['group'],file=src['file'],jitter=sd,est=name,sigma=sigma,
                        cutoff=cutoff,**stats))
    return stat,rows


def summary(rows):
    buckets=defaultdict(list)
    for r in rows:
        buckets[r['group'],r['jitter'],r['est'],r['sigma']].append(r)
    for key,rs in buckets.items():
        def tot(k):
            return sum(r[k] for r in rs)
        def ratio(k,den):
            return tot(k)/max(tot(den),1e-14)
        def avg(k):
            return np.mean([r[k] for r in rs if r[k]!=""])
        yield dict(group=key[0],jitter=key[1],est=key[2],sigma=key[3],n=len(rs),
                   normalized_L1=ratio("loss_sum","mass"),macro_L1=avg("rel_mae"),false_mass=ratio("false_length","mass"),
                   macro_AP=avg('ap'),tp=tot("tp"),fp=tot("fp"),fn=tot("fn"),
                   f1=2*tot('tp')/max(2*tot("tp")+tot("fp")+tot("fn"),1),
                   recall_smooth=ratio('near_tp','near_n'),smooth_pairs=tot('near_n'),
                   recall_multiple=ratio("multi_tp","multi_n"),multiple_pairs=tot('multi_n'),
                   multi_L1=ratio('multi_err','multi_mass'))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--cache",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--limit",type=int)
    parser.add_argument("--save-npz",action='store_true')
    parser.add_argument("--ds",type=float,default=.00055)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=False,parents=True)
    read=set()
    stats,rows=[],[]
    for i,src in enumerate(read_manifest()):
        if src['sha256'] in read:
            continue
        read.add(src['sha256'])
        path=local_file(src,args.cache,False)
        stat,perfile=run(src,path,args.out,args.ds,[.001,.002,.004],[0,.00025,.001],.002,2027+i,args.save_npz)
        stats.append(stat)
        rows+=perfile
        print(len(stats),stat['file'],stat['samples'],stat['seen']-stat['expected'],flush=True)
        if args.limit and len(stats)>=args.limit:
            break
    rows_to_csv(stats,args.out/"step_inputs.csv")
    rows_to_csv(rows,args.out/"step_files.csv")
    rows_to_csv(list(summary(rows)),args.out/"step_metrics.csv")


if __name__=="__main__":
    main()
