"""Continuous face contact readouts. No CAD index, wire or correspondence enters these functions."""
from __future__ import annotations

import math
import numpy as np
from scipy.spatial import cKDTree


def matrices(x, t, w, face, nf, sigmas, radius=4.5):
    """Gaussian current Gram, unsigned controls and point-based nearest-other baseline.

    x,t,w are 3-D boundary positions, oriented unit tangents, quadrature weights.
    t,w are independent samples on each face, not paired across faces.
    Work in ascending point index, double a symmetric off-diagonal only once.
    """
    s = np.asarray(sigmas, float)
    if np.any(s <= 0):
        raise ValueError("Non-positive bandwidth")
    count = len(x)
    mats = {k:np.zeros((len(s),nf,nf)) for k in ('gram','absdot','location','nearest','near_dir')}
    if not count:
        return mats
    # KD tree only truncates kernel tails, it supplies no CAD topology.
    tree = cKDTree(x)
    ii,jj = tree.query_pairs(radius*s.max(), output_type='ndarray').T
    # Project onto the tangent line of each candidate for the stronger NN control.
    other = face[ii]!=face[jj]
    u,v = ii[other],jj[other]
    i,j = np.r_[u,v],np.r_[v,u]
    del u,v
    if len(i):
        d = x[i]-x[j]
        parallel = (d*t[j]).sum(1)
        res = d-np.clip(parallel,-0.5*w[j],0.5*w[j])[:,None]*t[j]
        d2 = (res**2).sum(1)
        dot = (t[i]*t[j]).sum(1).clip(-1.,1.)
        def nearest(cost, kind):
            lowest = np.full(count,np.inf)
            np.minimum.at(lowest,i,cost)
            # deterministic first minimizer, ties cost no extra votes
            chosen = np.full(count, len(i), np.int64)
            eligible = cost == lowest[i]
            np.minimum.at(chosen,i[eligible],np.flatnonzero(eligible))
            k = chosen[chosen < len(i)]
            sel = face[i[k]]*nf+face[j[k]]
            for si,sigma in enumerate(s):
                val = w[i[k]]*(d2[k] <= sigma*sigma)
                if kind=='near_dir':
                    val = val*np.maximum(0.,-dot[k])
                m = np.bincount(sel,weights=val,minlength=nf*nf).reshape(nf,nf)
                mats[kind][si] = (m+m.T)*.5
        nearest(d2,'nearest')
        nearest(d2+s.min()**2*(1+dot).clip(0,2),'near_dir')
        del i,j,d,parallel,res,d2,dot
    d2 = ((x[ii]-x[jj])**2).sum(1)
    dot = (t[ii]*t[jj]).sum(1).clip(-1.,1.)
    weights = w[ii]*w[jj]
    bins = face[ii]*nf+face[jj]
    selfw = np.bincount(face,weights=w*w,minlength=nf)
    for sid,sigma in enumerate(s):
        scale = np.sqrt(2*np.pi)*sigma
        value = weights/scale*np.exp(-0.5*d2/sigma**2)
        value[d2>(radius*sigma)**2] = 0.
        for kind,g in [('gram',value*dot),('absdot',value*abs(dot)),('location',value)]:
            mat = np.bincount(bins,weights=g,minlength=nf*nf).reshape(nf,nf)
            mats[kind][sid] = mat+mat.T+np.diag(selfw/scale)
    return mats


def length_readouts(mats,sigmas):
    for kind,ms in mats.items():
        name = "signed" if kind=="gram" else kind
        ms = -ms if kind=="gram" else ms
        for k,m in enumerate(ms):
            # Clip only for reading a non-negative length, not for backpropagation.
            yield name,sigmas[k],np.maximum(0,m)
            if kind in ('gram','absdot','location') and k+1<len(ms) and np.isclose(sigmas[k+1],2*sigmas[k]):
                yield name+"_extrapolated",sigmas[k],np.maximum(0.,2*m-ms[k+1])


def local_pair(x1,t1,w1,x2,t2,w2,sigma):
    """Known pair ONLY for local synthetic illustrations, all samples interact."""
    sq = np.sum((x1[:,None]-x2[None,:])**2,axis=-1)
    weight = -(t1 @ t2.T)*np.exp(-.5*sq/sigma**2)*np.outer(w1,w2)/(math.sqrt(2*math.pi)*sigma)
    return (x1[:,None]+x2[None,:])/2, weight, (t1[:,None]-t2[None,:])/2
