"""Exact Gaussian line integrals for oriented axis-aligned rectangle charts."""
from __future__ import annotations
import math
import numpy as np
import torch
from torch import nn
from plates import AXIS, SIGN, WIDTH_LOG_STD


def primitive(q,s):
    return q*.5*torch.erf(q/(math.sqrt(2.)*s)) + (s/math.sqrt(2*math.pi))*torch.exp(-.5*(q/s)**2)


def overlap(a,b,s):
    """The normalized 1-D kernel integral over each pair of intervals [a,b]."""
    diff=lambda x,y:x.unsqueeze(-1)-y.unsqueeze(-2)
    cross=primitive(diff(b,a),s)
    return cross+cross.mT-primitive(diff(a,a),s)-primitive(diff(b,b),s)


class Direction(nn.Module):
    """Two lines from each incident face, expressed in world-axis order."""
    def __init__(self,k):
        super().__init__()
        ix=np.flatnonzero(AXIS!=k)
        # Coordinate in a chart along the selected direction k (1=u or 2=v).
        u=(k-AXIS[ix])%3
        assert np.all((u==1)|(u==2))
        # transverse offsets rho=-1,+1. Right-handed chart: positive u on v-min.
        signs=(SIGN[ix]*(3-2*u))[:,None]*np.array([[1,-1]])
        gather=np.stack([ix*5+u,ix*5+(3-u),ix*5+u+2,ix*5+(3-u)+2,ix*5],axis=1)
        self.register_buffer("take",torch.tensor(gather.ravel(),dtype=torch.long))
        self.register_buffer("is_u",torch.tensor(u==1)[None,:,None])
        self.register_buffer("orient",torch.tensor(np.outer(signs.ravel(),signs.ravel()),dtype=torch.float32))
        self.register_buffer("index",torch.tensor(ix,dtype=torch.long))
        self.register_buffer("rho",torch.tensor([[[-1.,1.]]]))
        self.n=len(ix)

    def geometry(self,x):
        z=x.flatten(1).index_select(1,self.take).reshape(len(x),self.n,5)
        center,other,loghalf,logother,fixed=z.unbind(-1)
        radius=.5*torch.exp((WIDTH_LOG_STD*loghalf).clamp(-3,3))
        half=.5*torch.exp((WIDTH_LOG_STD*logother).clamp(-3,3))
        a,b=center-radius,center+radius
        offset=other[:,:,None]+self.rho*half[:,:,None]
        # u -> (v,c), v -> (c,u)
        p=torch.where(self.is_u,offset,fixed[:,:,None]).flatten(1)
        q=torch.where(self.is_u,fixed[:,:,None],offset).flatten(1)
        return a,b,p,q

    def forward(self,x,s,signed=True):
        a,b,p,q=self.geometry(x)
        delta=lambda u:u[:,:,None]-u[:,None,:]
        d2=delta(p)**2+delta(q)**2
        w=torch.exp(-.5*d2/s.square())
        if signed:
            w=w*self.orient
        block=w.view(len(x),self.n,2,self.n,2).sum((2,4))*overlap(a,b,s)
        return block


class Currents(nn.Module):
    """All pairs are virtual, and are recalculated from x, never stored in x."""
    def __init__(self):
        super().__init__()
        self.dirs=nn.ModuleList(Direction(i) for i in range(3))

    def forward(self,x,sigma,signed=True):
        batch=len(x)
        s=torch.as_tensor(sigma,device=x.device,dtype=x.dtype).view(-1,1,1)
        g=x.new_zeros(batch,32,32)
        for d in self.dirs:
            b=d(x,s,signed)
            f=d.index
            g[:,f[:,None],f[None,:]]=g[:,f[:,None],f[None,:]]+b
        return g

    def energy(self,x,sigma):
        return self.forward(x,sigma).sum((-2,-1))

    def message(self,x,sigma,kind):
        if kind=="plain":
            # Other-patch mean, scale matched to a row sum of 1.
            eye=torch.eye(32,device=x.device,dtype=x.dtype)
            return ((1.-eye)/31.).expand(len(x),-1,-1)
        g=self(x,sigma,kind=="signed")
        # Use the same perimeter normalization for signed and unsigned controls.
        h=torch.exp((WIDTH_LOG_STD*x[...,3:]).clamp(-3,3))
        p=(2*h.sum(-1)).rsqrt()
        g=g*p[:,:,None]*p[:,None,:]
        eye=torch.eye(32,device=x.device,dtype=x.dtype)
        return g*(1.-eye)*(1. if kind=="unsigned" else -1.)
