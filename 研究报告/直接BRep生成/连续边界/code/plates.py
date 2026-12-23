"""A deliberately restricted generator test with the same 32 rectangle slots for two genera.

The 4 x 4 occupancy grid is for *creating training data and evaluating* only. It is
not an input to the network. Every face has independent real-valued parameters.
"""
from functools import lru_cache
import itertools
from collections import defaultdict
import numpy as np

AXIS = np.repeat(np.arange(3), [8,8,16])
SIGN = np.concatenate([np.repeat([1,-1],n) for n in (4,4,8)])
TYPES = AXIS*2+(SIGN<0)
WIDTH_LOG_STD = .22


def neighbors(p):
    x,y=p
    return ((x-1,y),(x+1,y),(x,y-1),(x,y+1))


def reach(points):
    pool=set(points)
    if not pool:
        return set()
    seen={min(pool)}
    stack=list(seen)
    while stack:
        for q in neighbors(stack.pop()):
            if q in pool and q not in seen:
                seen.add(q)
                stack.append(q)
    return seen


def norm(cells):
    x0,y0=np.min(list(cells),axis=0)
    return tuple(sorted((int(x-x0),int(y-y0)) for x,y in cells))


def orbit(cells):
    return sorted({norm([(sx*p[k],sy*p[1-k]) for p in cells])
                   for k in (0,1) for sx,sy in itertools.product((-1,1),repeat=2)})


def canonical(cells):
    return orbit(cells)[0]


def hole_count(cells):
    x0,y0=np.min(list(cells),axis=0)
    x1,y1=np.max(list(cells),axis=0)
    outside={(x,y) for x in range(x0-1,x1+2) for y in range(y0-1,y1+2)}-set(cells)
    n=-1
    while outside:
        n+=1
        outside-=reach(outside)
    return n


@lru_cache(maxsize=1)
def catalogue():
    # 8 cells, 4 joins in each direction, edge-connected, no corner-only pinches.
    patterns=set()
    for qs in itertools.combinations(itertools.product(range(4),repeat=2),8):
        s=set(qs)
        if sum((x+1,y) in s for x,y in s)!=4 or sum((x,y+1) in s for x,y in s)!=4:
            continue
        if len(reach(s))!=8:
            continue
        if any((x+1,y+j) in s and (x+1,y) not in s and (x,y+j) not in s
               for x,y in s for j in (-1,1)):
            continue
        patterns.add(canonical(s))
    ring=[p for p in sorted(patterns) if hole_count(p)]
    regular=sorted(patterns-set(ring))
    assert len(regular)==46 and len(ring)==1
    ids=np.random.default_rng(2027).permutation(len(regular))
    return dict(train=[regular[i] for i in ids[:36]], unseen=[regular[i] for i in ids[36:]], ring=ring)


def encode(corners):
    """[(minx,miny,minz),(maxx,maxy,maxz)] -> 5 independent continuous parameters."""
    lo,hi=np.asarray(corners)[...,0,:],np.asarray(corners)[...,1,:]
    j=np.arange(32)
    rows=[(lo[...,j,a]+hi[...,j,a])*.5 for a in (AXIS,(AXIS+1)%3,(AXIS+2)%3)]
    for k in [1,2]:
        a=(AXIS+k)%3
        rows.append(np.log(hi[...,j,a]-lo[...,j,a])/WIDTH_LOG_STD)
    return np.stack(rows,axis=-1)


def decode(x):
    """Numpy, also used by the independent CAD exporter."""
    x=np.asarray(x)
    out=np.zeros((*x.shape[:-1],2,3))
    j=np.arange(32)
    for k in range(3):
        a=(AXIS+k)%3
        h=0. if k==0 else .5*np.exp(np.clip(WIDTH_LOG_STD*x[...,2+k],-3,3))
        out[...,j,0,a]=x[...,k]-h
        out[...,j,1,a]=x[...,k]+h
    return out


def pattern_corners(cells,knots):
    s=set(cells)
    bags=defaultdict(list)
    for x,y in sorted(s):
        for axis in range(3):
            for sign in [1,-1]:
                if axis!=2 and (x+sign*(axis==0),y+sign*(axis==1)) in s:
                    continue
                xyz=[x,y,0]
                low=[knots[a][xyz[a]] for a in range(3)]
                hi=[knots[a][xyz[a]+1] for a in range(3)]
                if sign==1:
                    low[axis]=hi[axis]
                else:
                    hi[axis]=low[axis]
                bags[axis*2+(sign<0)].append([low,hi])
    assert [len(bags[i]) for i in range(6)]==[4,4,4,4,8,8]
    return np.asarray([p for i in range(6) for p in bags[i]])


@lru_cache(maxsize=8)
def bag(which):
    patterns,weights,ids=[],[],[]
    for idx,base in enumerate(catalogue()[which]):
        variants=orbit(base)
        for v in variants:
            patterns.append(pattern_corners(v,[np.arange(5),np.arange(5),np.arange(2)]))
            weights.append(1/len(variants))
            ids.append(idx)
    return np.array(patterns), np.array(weights)/sum(weights), np.array(ids)


def dataset(size,which,seed,return_ids=False):
    """Independent random permutation in every normal group; no paired ordering."""
    rng=np.random.default_rng(seed)
    q,w,patid=bag(which)
    idx=rng.choice(len(w),size,p=w)
    boxes=q[idx]
    extent=boxes.max(axis=(1,2))
    dimensions=rng.uniform(.68,1.32,(size,3,4))
    knots=np.concatenate([np.zeros((size,3,1)),dimensions.cumsum(axis=-1)],axis=-1)
    knots-=knots[np.arange(size)[:,None],np.arange(3)[None,:],extent][:,:,None]*.5
    i=np.arange(size)[:,None,None,None]
    boxes=knots[i,np.arange(3)[None,None,None,:],boxes]
    perm=(TYPES[None,:]+rng.random((size,32))).argsort(axis=1)
    boxes=boxes[np.arange(size)[:,None],perm]
    x=encode(boxes).astype('float32')
    return (x,patid[idx]) if return_ids else x


def mixed(n,seed):
    """Ring oversampled to 25% by design. The single ring family is never 'unseen'."""
    m=n//4
    x=np.concatenate((dataset(m,'ring',seed),dataset(n-m,'train',seed+1)))
    np.random.default_rng(seed+2).shuffle(x)
    return x
