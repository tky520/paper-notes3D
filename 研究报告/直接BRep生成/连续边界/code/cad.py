"""A narrow, explicit CAD readout implemented in Open CASCADE.

The plate example uses exact arcs after deciding the sign of a root. No Boolean
operation or mesh conversion is used. Network-generated rectangular charts are
exported in a separate path that never consults the plate equations.
"""
import argparse, csv, math, sys, shutil
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeEdge, BRepBuilderAPI_Sewing,
                                BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace,BRepBuilderAPI_MakeSolid)
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GCPnts import GCPnts_AbscissaPoint
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir, gp_Circ, gp_Cylinder, gp_Ax3
from OCP.Message import Message
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_SHELL, TopAbs_SOLID, TopAbs_VERTEX, TopAbs_WIRE
from OCP.TopExp import TopExp, TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.TopTools import TopTools_IndexedMapOfShape

sys.path.append(str(Path(__file__).resolve().parents[2]/"pilot"))
from check_step import unique, validate, step_round_trip, volume
from event import DISTANCES, R, H, expected_volume, write_csv
import extract
from plates import decode


def polygon(pts):
    op=BRepBuilderAPI_MakePolygon()
    for p in pts:
        op.Add(gp_Pnt(*map(float,p)))
    op.Close()
    if not op.IsDone():
        raise ValueError("polygon")
    return op.Wire()


def flat(pts):
    return BRepBuilderAPI_MakeFace(polygon(pts),True).Face()


def sew(faces):
    op=BRepBuilderAPI_Sewing(1e-7)
    for f in faces:
        op.Add(f)
    op.Perform()
    model=op.SewedShape()
    if model.IsNull() or model.ShapeType()!=TopAbs_SHELL or op.NbFreeEdges() or op.NbMultipleEdges():
        raise ValueError("sew")
    return BRepBuilderAPI_MakeSolid(TopoDS.Shell_s(model)).Solid()


def axis(x,z):
    return gp_Ax2(gp_Pnt(x,0,z),gp_Dir(0,0,1),gp_Dir(1,0,0))


def two_holes(d):
    if not 0<d<2.8 or abs(d-2*R)<1e-12:
        raise ValueError("singular or out of domain")
    # Recover the cuts of the two circular parameter domains. This is a
    # discrete extraction step; the mask field in event.py does not need it.
    if d<2*R:
        q=math.acos(d/(2*R))
        arcs=[(-d/2,q,2*math.pi-q),(d/2,math.pi+q,3*math.pi-q)]
        groups=[arcs]
    else:
        arcs=[(-d/2,0.,2*math.pi),(d/2,0.,2*math.pi)]
        groups=[[a] for a in arcs]
    rect=[(-2,-1.4),(2,-1.4),(2,1.4),(-2,1.4)]
    faces=[]
    for z in [0,H]:
        outer=polygon([(x,y,z) for x,y in rect])
        cap=BRepBuilderAPI_MakeFace(outer,True)
        for group in groups:
            wire=BRepBuilderAPI_MakeWire()
            for center,start,end in group:
                c=gp_Circ(axis(center,z),R)
                wire.Add(BRepBuilderAPI_MakeEdge(c,start,end).Edge())
            cap.Add(TopoDS.Wire_s(wire.Wire().Reversed()))
        face=cap.Face()
        faces.append(face if z==H else face.Reversed())
    for i,b in enumerate(rect):
        a=rect[i-1]
        faces.append(flat([(*a,0),(*b,0),(*b,H),(*a,H)]))
    for center,start,end in arcs:
        c=gp_Cylinder(gp_Ax3(axis(center,0)),R)
        face=BRepBuilderAPI_MakeFace(c,start,end,0.,H).Face()
        faces.append(face.Reversed())
    return sew(faces)


def wall_edges(shape):
    edges=TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape,TopAbs_EDGE,edges)
    uses=defaultdict(list)
    for f in unique(shape,TopAbs_FACE):
        face=TopoDS.Face_s(f)
        surf=BRepAdaptor_Surface(face)
        if surf.GetType()!=GeomAbs_Cylinder:
            continue
        key=surf.Cylinder().Location().X()>0
        ex=TopExp_Explorer(face,TopAbs_EDGE)
        while ex.More():
            uses[edges.FindIndex(ex.Current())].append(key)
            ex.Next()
    lengths=[]
    for k,names in uses.items():
        if len(set(names))==2:
            c=BRepAdaptor_Curve(TopoDS.Edge_s(edges.FindKey(k)))
            lengths.append(GCPnts_AbscissaPoint.Length_s(c))
    return len(lengths),sum(lengths)


def check(shape,expected):
    return bool(validate(shape) and len(unique(shape,TopAbs_SHELL))==1 and
        BRepCheck_Analyzer(shape,True,False,True).IsValid() and abs(volume(shape)-expected)<1e-7*max(1.,abs(expected)))


def event_run(out,tmp):
    rows=[]
    for d in DISTANCES:
        row=dict(d=d,status="singular",pre="",post="",V="",E="",F="",max_rings="",
                 count="",length="",vol_error="")
        if abs(d-2*R)<1e-12:
            rows.append(row)
            continue
        try:
            part=two_holes(d)
            row["pre"]=int(check(part,expected_volume(d)))
            tmpfile=tmp/"holes.step"
            rt=step_round_trip(part,tmpfile)
            row["post"]=int(check(rt,expected_volume(d)))
            row["V"],row["E"],row["F"]=[len(unique(rt,kind)) for kind in (TopAbs_VERTEX,TopAbs_EDGE,TopAbs_FACE)]
            row["max_rings"]=max(len(unique(f,TopAbs_WIRE)) for f in unique(rt,TopAbs_FACE))
            row["count"],row["length"]=wall_edges(rt)
            row["vol_error"]=abs(volume(rt)-expected_volume(d))
            success=row['pre'] and row['post'] and row['count']==(2 if d<2*R else 0)
            row["status"]="pass" if success else "failed"
            if d in (.9,1.1999,1.2001,1.8):
                shutil.copyfile(tmpfile,out/f"d_{d}.step")
        except Exception as e:
            row["status"]=f"{type(e).__name__} {str(e)[:100]}"
        rows.append(row)
        print(d,row["status"],row["count"],flush=True)
    write_csv(out/"event_step.csv",rows)


def charts(boxes):
    return sew([flat(pts) for pts in extract.vertices(boxes)])


def generation_run(source,out,tmp,tol):
    # Every candidate at the selected tolerance; straight-through denominator.
    records=[]
    exemplars=set()
    for file in sorted(source.glob("*/generation.npz")):
        data=np.load(file,allow_pickle=False)
        kind,seed=file.parent.name.rsplit('_',1)
        for stage in ['raw','corrected']:
            if stage not in data:
                continue
            boxes=extract.snap(decode(data[stage]),tol)
            for i,example in enumerate(boxes):
                st,g,_=extract.valid(example)
                row=dict(model=kind,seed=seed,stage=stage,tol=tol,index=i,genus=g,
                         status=st,pre="",post="",V="",E="",F="",vol_error="",family="",saved="")
                if st=="closed":
                    row['family']=extract.family(example)[1]
                    try:
                        expected=extract.volume(example)
                        part=charts(example)
                        row["pre"]=int(check(part,expected))
                        tmpfile=tmp/"generated.step"
                        rt=step_round_trip(part,tmpfile)
                        row["post"]=int(check(rt,expected))
                        row["V"],row["E"],row["F"]=[len(unique(rt,k)) for k in (TopAbs_VERTEX,TopAbs_EDGE,TopAbs_FACE)]
                        row["vol_error"]=abs(volume(rt)-expected)
                        success=row["pre"] and row["post"] and (row["V"]-row["E"]+row["F"]==2-2*g) and row['F']==32
                        row['status']="pass" if success else "cad_failed"
                        k=(kind,stage,g)
                        if success and k not in exemplars:
                            exemplars.add(k)
                            row['saved']=f"{kind}_{seed}_{stage}_i{i}_g{g}.step"
                            shutil.copyfile(tmpfile,out/row['saved'])
                    except Exception as e:
                        row["status"]=f"{type(e).__name__} {str(e)[:100]}"
                records.append(row)
            print(file.parent.name,stage,sum(r["status"]=="pass" for r in records[-len(boxes):]),len(boxes),flush=True)
    write_csv(out/"generation_step.csv",records)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--generation",type=Path)
    parser.add_argument("--tol",type=float,default=.08)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=False,parents=True)
    Message.DefaultMessenger_s().Printers().Clear()
    with TemporaryDirectory() as work:
        if args.generation:
            generation_run(args.generation,args.out,Path(work),args.tol)
        else:
            event_run(args.out,Path(work))


if __name__=="__main__":
    main()
