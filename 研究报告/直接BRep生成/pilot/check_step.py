"""四组 STEP 往返与干涉测试。长度用 mm，体积用 mm³。手工构造，无生成模型。

python check_step.py                   # 只向标准输出打印 CSV
python check_step.py --keep new_folder # 另存四个 STEP，不覆盖既有目录
测试环境 Python 3.13.5、cadquery-ocp 7.9.3.1.1。只使用 OCP 绑定。
"""

import argparse
import csv
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.Message import Message
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.TopAbs import (
    TopAbs_EDGE,
    TopAbs_FACE,
    TopAbs_SHELL,
    TopAbs_SOLID,
    TopAbs_VERTEX,
)
from OCP.TopExp import TopExp
from OCP.TopTools import TopTools_IndexedMapOfShape

EPS = 1e-6  # mm³，仅用于数值核对，非制造公差
R_HOLE, R_PIN, H = 5.0, 4.9, 10.0


def cylinder(x, radius, bottom):
    axis = gp_Ax2(gp_Pnt(x, 0, bottom), gp_Dir(0, 0, 1))
    return BRepPrimAPI_MakeCylinder(axis, radius, H + 1 - bottom).Shape()


def boolean(op, left, right):
    calc = op(left, right)
    if not calc.IsDone() or calc.Shape().IsNull():
        raise RuntimeError(f"Boolean operation failed: {op.__name__}")
    return calc.Shape()


def examples():
    plate = BRepPrimAPI_MakeBox(gp_Pnt(-20, -15, 0), 40, 30, H).Shape()
    for name, x, bottom in [
        ("through", 0, -1),
        ("offset", 0.25, -1),
        ("blind", 0, 0.1),
    ]:
        yield name, boolean(BRepAlgoAPI_Cut, plate, cylinder(x, R_HOLE, bottom))
    # 刻意保留两块板合并后共面面片之间的分割线。
    left, right = (
        BRepPrimAPI_MakeBox(gp_Pnt(x, -15, 0), 20, 30, H).Shape() for x in (-20, 0)
    )
    joined = boolean(BRepAlgoAPI_Fuse, left, right)
    yield "split", boolean(BRepAlgoAPI_Cut, joined, cylinder(0, R_HOLE, -1))


def unique(shape, kind):
    parts = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape, kind, parts)
    return [parts.FindKey(i) for i in range(1, parts.Extent() + 1)]


def volume(shape):
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props)
    return props.Mass()


def validate(shape):
    shells = unique(shape, TopAbs_SHELL)
    return (
        len(unique(shape, TopAbs_SOLID)) == 1
        and bool(shells)
        and all(shell.Closed() for shell in shells)
        and volume(shape) > EPS
        and BRepCheck_Analyzer(shape).IsValid()
    )


def step_round_trip(model, path):
    writer = STEPControl_Writer()
    if (
        writer.Transfer(model, STEPControl_AsIs) != IFSelect_RetDone
        or writer.Write(str(path)) != IFSelect_RetDone
    ):
        raise RuntimeError(f"STEP write failed: {path}")
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone or reader.TransferRoots() != 1:
        raise RuntimeError(f"STEP read failed: {path}")
    return reader.OneShape()


def offset_volume(d):
    # 圆交叠公式，适用范围 |R-r| < d < R+r。
    R, r = R_HOLE, R_PIN
    a = math.acos((d * d + R * R - r * r) / (2 * d * R))
    b = math.acos((d * d + r * r - R * R) / (2 * d * r))
    overlap = R * R * a + r * r * b - d * R * math.sin(a)
    return H * (math.pi * r * r - overlap)


def run(directory):
    probe = cylinder(0, R_PIN, -1)
    expected = {
        "through": 0,
        "offset": offset_volume(0.25),
        "blind": math.pi * R_PIN**2 * 0.1,
        "split": 0,
    }
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "case",
            "valid_pre",
            "valid_post",
            "solids",
            "faces",
            "edges",
            "vertices",
            "volume_mm3",
            "symmetric_difference_mm3",
            "interference_mm3",
        ]
    )
    for name, original in examples():
        before = validate(original)
        model = step_round_trip(original, directory / (name + ".step"))
        after = validate(model)
        if name == "through":
            ref = model
        diff = volume(boolean(BRepAlgoAPI_Cut, model, ref)) + volume(
            boolean(BRepAlgoAPI_Cut, ref, model)
        )
        contact = volume(boolean(BRepAlgoAPI_Common, model, probe))
        if not (
            before
            and after
            and math.isclose(contact, expected[name], rel_tol=0, abs_tol=EPS)
        ):
            raise RuntimeError(
                f"{name} validation mismatch: {before}, {after}, {contact}"
            )
        if abs(volume(original) - volume(model)) > EPS:
            raise RuntimeError(f"{name} volume drift after STEP round trip")
        if name == "split" and diff > EPS:
            raise RuntimeError("Unexpected difference after coplanar split")
        counts = [
            len(unique(model, kind))
            for kind in (TopAbs_SOLID, TopAbs_FACE, TopAbs_EDGE, TopAbs_VERTEX)
        ]
        writer.writerow(
            [
                name,
                before,
                after,
                *counts,
                f"{volume(model):.6f}",
                f"{diff:.6f}",
                f"{contact:.6f}",
            ]
        )
    if len(unique(ref, TopAbs_FACE)) == len(unique(model, TopAbs_FACE)):
        print(
            "STEP reader may have merged coplanar faces. Check the split example.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep", type=Path, help="将 STEP 保存到新目录")
    args = parser.parse_args()
    Message.DefaultMessenger_s().ChangePrinters().Clear()  # 仅抑制此进程的内核进度消息
    if args.keep:
        args.keep.mkdir(exist_ok=False)
        run(args.keep)
    else:
        with TemporaryDirectory(prefix="brep_demo_") as directory:
            run(Path(directory))
