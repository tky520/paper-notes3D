"""Explicitly discrete readout. Contains no neural library or hidden template search."""
from __future__ import annotations
from collections import defaultdict
import numpy as np
from plates import AXIS, SIGN, decode, reach, canonical, catalogue


def snap(boxes,tol):
    # Per-axis complete span groups, no chaining. Arithmetic mean within each.
    # This strong domain-specific prior is used identically for all methods.
    batch=np.asarray(boxes,dtype=float)
    a=batch.reshape(len(batch),-1,3)
    order=a.argsort(1)
    sorted_a=np.take_along_axis(a,order,axis=1)
    start=sorted_a[:,0].copy()
    index=np.zeros_like(order)
    for k in range(1,sorted_a.shape[1]):
        reset=sorted_a[:,k]-start>tol
        start=np.where(reset,sorted_a[:,k],start)
        index[:,k]=index[:,k-1]+reset
    keys=index*3+np.arange(3)[None,None,:]+np.arange(len(a))[:,None,None]*a.shape[1]*3
    vals=np.bincount(keys.ravel(),weights=sorted_a.ravel())/np.maximum(np.bincount(keys.ravel()),1)
    out=np.empty_like(a)
    np.put_along_axis(out,order,vals[keys],axis=1)
    return out.reshape(batch.shape)


def vertices(boxes):
    """Corner order with outward chart winding, for each of the 32 rectangles."""
    lo,hi=boxes[:,0,:],boxes[:,1,:]
    corners=np.stack([lo,lo,hi,lo],axis=1)
    j=np.arange(32)
    a=(AXIS+1+(SIGN<0))%3
    b=(AXIS+2-(SIGN<0))%3
    corners[j,1,a]=hi[j,a]
    corners[j,3,b]=hi[j,b]
    return corners


def component(adj,root):
    seen={root}
    queue=[root]
    while queue:
        for i in adj[queue.pop()]:
            if i not in seen:
                seen.add(i)
                queue.append(i)
    return seen


def valid(boxes,full=True):
    """Strict conforming cell complex with one connected shell and positive volume.

    Reject T-junctions and partial overlaps, although they could be split in CAD.
    Return only discrete readouts, without using targets.
    """
    if not np.isfinite(boxes).all():
        return 'numeric',None,None
    extent=boxes[:,1]-boxes[:,0]
    b=AXIS[:,None]!=np.arange(3)[None]
    if np.any(extent[b]<1e-5) or np.any(extent[~b]!=0):
        return "degenerate",None,None
    verts=vertices(boxes)
    # Opposite oriented full edges. Fast uniqueness test with hashable coordinates.
    seen={}
    ns=defaultdict(set)
    links=defaultdict(lambda:defaultdict(set))
    pairs=set()
    for i,face in enumerate(verts.tolist()):
        face=[tuple(v) for v in face]
        for j,q in enumerate(face):
            p=face[j-1]
            if (p,q) in seen:
                return "orientation_or_duplicate",None,None
            seen[p,q]=i
            if (q,p) in seen:
                other=seen[q,p]
                pairs.add(tuple(sorted((i,other))))
                ns[i].add(other)
                ns[other].add(i)
                for v in [p,q]:
                    links[v][i].add(other)
                    links[v][other].add(i)
    if len(pairs)!=64:
        return "open_or_nonconforming",None,None
    if len(component(ns,0))!=32:
        return "shells",None,None
    for link in links.values():
        if any(len(group)!=2 for group in link.values()) or len(component(link,next(iter(link))))!=len(link):
            return "vertex_link",None,None
    if full:
        # For axis-aligned rectangles, complete intersection = overlap of their AABBs.
        i,j=np.triu_indices(32,k=1)
        lo=np.maximum(boxes[i,0],boxes[j,0])
        hi=np.minimum(boxes[i,1],boxes[j,1])
        hit=(lo<=hi).all(-1)
        if ((hi[hit]>lo[hit]).sum(1)>=2).any():
            return "area_overlap",None,None
        for index in (i[hit],j[hit]):
            for points in [lo[hit],hi[hit]]:
                if not (verts[index]==points[:,None,:]).all(-1).any(-1).all():
                    return "crossing",None,None
    vol=volume(boxes)
    if vol<=1e-6:
        return 'negative_volume',None,None
    chi=len(links)-64+32
    if chi>2 or chi%2:
        return 'euler',None,None
    return "closed",(2-chi)//2,pairs


def volume(boxes):
    top=AXIS==2
    surf=boxes[top,1,:2]-boxes[top,0,:2]
    return np.sum(surf.prod(-1)*boxes[top,0,2]*SIGN[top])


def family(boxes):
    # Only for stratifying valid outputs AFTER measurement. No reconstruction.
    if len(np.unique(boxes[:,:,2]))!=2:
        return 'other','other'
    xy=boxes[(AXIS==2)&(SIGN==1)]
    coords=[np.unique(boxes[:,:,a]) for a in range(2)]
    cells=[]
    for rect in xy:
        grid=np.stack([np.searchsorted(coords[k],rect[:,k]) for k in range(2)],axis=1)
        if not (grid[1]-grid[0]==1).all():
            return 'other','other'
        cells.append(tuple(grid[0]))
    if len(set(cells))!=8 or len(reach(set(cells)))!=8:
        return 'other','other'
    key=canonical(cells)
    for kind,templates in catalogue().items():
        if key in templates:
            return kind,kind+str(templates.index(key))
    return 'outside',';'.join(f"{i}_{j}" for i,j in key)


def reference_boxes(x):
    return snap(decode(x),1e-5)
