"""Fixed tests on every requested sample, no selection and no nearest-template decoder."""
from __future__ import annotations
from functools import lru_cache
import argparse, csv
from collections import Counter
from pathlib import Path
import numpy as np
from plates import AXIS, SIGN, decode
from extract import valid, reference_boxes, snap, family

TOLS=(1e-5,.03,.08,.16,.32)
PRIMARY=.08


def write_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def contact(boxes,s=.1):
    """Numpy-independent length diagnostic for rectangle patches.

    Pair in a direction if parallel sides are oppositely traversed. Use exact
    overlap along that axis and a Gaussian weight transverse to it, taking max
    over side candidates. This is NOT the training layer.
    """
    out=np.zeros((len(boxes),32,32))
    for k in range(3):
        fi=np.flatnonzero(AXIS!=k)
        col=(k-AXIS[fi])%3
        dirs=np.stack([(3-2*col)*SIGN[fi],(2*col-3)*SIGN[fi]],axis=-1)
        p=boxes[...,(k+1)%3][:,fi,:]
        q=boxes[...,(k+2)%3][:,fi,:]
        a,b=boxes[...,k][:,fi,:].transpose(2,0,1)
        w=np.maximum(0,np.minimum(b[:,:,None],b[:,None,:])-np.maximum(a[:,:,None],a[:,None,:]))
        best=np.zeros_like(w)
        for i in [0,1]:
            for j in [0,1]:
                d2=(p[:,:,i,None]-p[:,None,:,j])**2+(q[:,:,i,None]-q[:,None,:,j])**2
                d2=np.where(dirs[:,i,None]!=dirs[None,:,j],d2,np.inf)
                best=np.maximum(best,np.exp(-.5*d2/s**2))
        out[:,fi[:,None],fi[None,:]]=np.maximum(out[:,fi[:,None],fi[None,:]],w*best)
    return out


def evaluate(file,folder,save):
    info=np.load(file,allow_pickle=False)
    variant=folder.name.split('_')[0]
    seed=folder.name.split('_')[1] if '_' in folder.name else 0
    key=file.stem
    rows=[]
    if 'target' in info:
        target=info['target']
        target_boxes=reference_boxes(target)
        gt=[valid(b) for b in target_boxes]
        assert all(g[0]=='closed' for g in gt)
        truth=np.zeros((len(target),32,32),bool)
        for n,g in enumerate(gt):
            for a,b in g[2]:
                truth[n,a,b]=True
        tmask=np.triu(np.ones((32,32),bool),k=1)[None]
    else:
        target=None
    for stage in ['raw','corrected']:
        if stage not in info:
            continue
        x=info[stage]
        boxes=decode(x)
        n=len(boxes)
        if target is not None:
            err=np.sqrt(np.mean((boxes-target_boxes)**2,axis=(1,2,3)))
            cp=(contact(boxes)>.25)&tmask
            tp=(cp&truth).sum((1,2))
            f1=2*tp/(cp.sum((1,2))+64)
            assert np.all(truth.sum((1,2))==64)
        for tol in TOLS:
            smooth=snap(boxes,tol)
            offset=np.max(np.abs(smooth-boxes),axis=(1,2,3))
            tests=[valid(b) for b in smooth]
            status=[r[0] for r in tests]
            ok=[i for i in range(n) if status[i]=='closed']
            hist=Counter(status)
            shapes={i:family(smooth[i]) for i in ok}
            if target is not None:
                exact=np.array([v[2]==g[2] and v[1]==g[1] for v,g in zip(tests,gt)])
                posterr=np.sqrt(np.mean((smooth-target_boxes)**2,axis=(1,2,3)))
            row=dict(model=variant,seed=seed,task=key,stage=stage,tol=tol,n=n,closed=len(ok),
                     genus0=sum(tests[i][1]==0 for i in ok),genus1=sum(tests[i][1]==1 for i in ok),
                     same_graph=int(exact.sum()) if target is not None else "",
                     corner_rmse_mean=float(err.mean()) if target is not None else "",
                     contact_f1=float(f1.mean()) if target is not None else "",
                     snapped_rmse_mean=float(posterr.mean()) if target is not None else "",
                     shift_median=np.median(offset),shift_p95=np.quantile(offset,.95),
                     train=sum(v[0]=='train' for v in shapes.values()),unseen=sum(v[0]=='unseen' for v in shapes.values()),
                     ring=sum(v[0]=='ring' for v in shapes.values()),other=sum(v[0] in ('other','outside') for v in shapes.values()),
                     unique_known_families=len({v[1] for v in shapes.values() if v[0] in ('train','ring','unseen')}),
                     most_common_fail=max(((v,k) for k,v in hist.items() if k!='closed'),default=(0,'-'))[1])
            rows.append(row)
            if tol==PRIMARY:
                data=dict(status=status,genus=[r[1] if r[1] is not None else -1 for r in tests],
                         family=[shapes[i][1] if i in shapes else '-' for i in range(n)],shift=offset)
                if target is not None:
                    data.update(exact=exact,rmse=err,f1=f1,posterr=posterr)
                np.savez_compressed(save/f"{folder.name}_{key}_{stage}.npz",**data)
    return rows


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--inputs',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=False,parents=True)
    rows=[]
    for folder in sorted(args.inputs.iterdir()):
        if not folder.is_dir():
            continue
        for file in sorted(folder.glob('*.npz')):
            rows+=evaluate(file,folder,args.out)
        print(folder.name,len(rows),flush=True)
    write_csv(args.out/"flow_metrics.csv",rows)


if __name__=="__main__":
    main()
