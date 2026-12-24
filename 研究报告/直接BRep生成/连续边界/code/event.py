"""A continuous family of native cylinder charts. No graph, edge list or loop extraction
is used by the differentiable mask-to-current calculation.
"""
from pathlib import Path
import math, argparse, csv
import numpy as np
from scipy.special import expit
from scipy.spatial.distance import cdist

R=.6
H=.8
# Distances in mm. Exactly tangent is a singular limit, not a valid test solid.
DISTANCES=[.48,.9,1.10,1.16,1.18,1.19,1.195,1.198,1.199,1.1995,1.1999,
           1.19999,1.2,1.20001,1.2001,1.2005,1.201,1.202,1.205,1.21,1.24,1.4,1.8]


def write_csv(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.DictWriter(f,fieldnames=rows[0].keys())
        out.writeheader()
        out.writerows(rows)


def segment(h,s):
    return h*math.erf(h/(math.sqrt(2)*s))-math.sqrt(2/math.pi)*s*(-math.expm1(-.5*(h/s)**2))


def vertical(d,s):
    # -G12 for the z components only; horizontal rims do not enter.
    return 2*segment(H,s)*(-math.expm1(-max(0.,2*R*R-d*d*.5)/s**2))


def samples(d,width,n,side):
    # side=-1 left, +1 right. On the inner wall dS is inward and
    # b_z = partial_theta m. The polar coordinate is periodic, no chart seam.
    q=2*math.pi*(np.arange(n)+.5)/n
    x=R*np.cos(q)
    y=R*np.sin(q)
    m=expit((d/2+side*x)/width)
    density=-side*y*m*(1-m)/width
    # Skip negligible floating-point tails. This is numerical quadrature only.
    ix=abs(density)>1e-12
    return np.stack((x[ix]+side*d/2,y[ix]),axis=-1),density[ix]*(2*math.pi/n)


def soft(d,width,s,n=8192):
    a,w=samples(d,width,n,-1)
    b,v=samples(d,width,n,+1)
    val=0.
    for i in range(0,len(a),96):
        sq=cdist(a[i:i+96],b,'sqeuclidean')
        val+=w[i:i+96]@(np.exp(-.5*sq/s**2)@v)
    return -float(val)*segment(H,s)


def expected_volume(d):
    # 4 x 2.8 plate, subtract union of two disks.
    area=2*math.pi*R**2
    if d<2*R:
        area-=2*R**2*math.acos(d/(2*R))-.5*d*math.sqrt(4*R**2-d*d)
    return H*(4*2.8-area)


def rows():
    for d in DISTANCES:
        for sigma in [.02,.06,.12]:
            exact=vertical(d,sigma)
            singular=abs(d-2*R)<1e-12
            for width in [.002,.0005]:
                val=soft(d,width,sigma,n=16384)
                low=soft(d,width,sigma,n=8192)
                yield dict(d=d,r=R,h=H,band=sigma,width=width,
                           physical_edge_count="" if singular else (2 if d<2*R else 0),
                           physical_length="" if singular else (2*H if d<2*R else 0.),
                           vertical_hard=exact,vertical_soft=val,soft_absdiff=abs(val-exact),
                           quadrature_delta=abs(val-low),volume=expected_volume(d))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=False,parents=True)
    write_csv(args.out/"event.csv",list(rows()))


if __name__=="__main__":
    main()
