#!/usr/bin/env python3
"""Render PNG views of the assembly from out/parts.json with VTK (off-screen).

    .venv/bin/python tools/render.py                    # all doc images into docs/images/
    .venv/bin/python tools/render.py check out.png iso [part-substring ...]   # quick look at some parts
"""
import json
import os
import sys

import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))

VIEWS = {   # camera position direction (from focal point), view-up
    "iso": ((-0.9, -1.1, 0.75), (0, 0, 1)),
    "iso_rear": ((1.0, -1.0, 0.7), (0, 0, 1)),
    "top": ((0, 0, 1), (-1, 0, 0)),
    "under": ((0, 0, -1), (-1, 0, 0)),
    "side": ((0, -1, 0), (0, 0, 1)),
    "front": ((-1, 0, 0.12), (0, 0, 1)),
}


def poly(part, shift=(0, 0, 0)):
    p = np.array(part["pos"], dtype=float).reshape(-1, 3) + np.array(shift)
    idx = np.array(part["idx"], dtype=np.int64).reshape(-1, 3)
    pts = vtk.vtkPoints()
    pts.SetData(numpy_to_vtk(p, deep=True))
    cells = vtk.vtkCellArray()
    cells.SetCells(len(idx), numpy_to_vtkIdTypeArray(np.hstack([np.full((len(idx), 1), 3), idx]).ravel(), deep=True))
    pd = vtk.vtkPolyData()
    pd.SetPoints(pts)
    pd.SetPolys(cells)
    n = vtk.vtkPolyDataNormals()
    n.SetInputData(pd)
    n.SetFeatureAngle(35)
    n.Update()
    return n.GetOutput()


def render(parts, out, view="iso", explode=0.0, size=(1600, 1000), alpha=None, zoom=1.0, bg=(1, 1, 1)):
    ren = vtk.vtkRenderer()
    ren.SetBackground(*bg)
    ren.SetUseFXAA(True)
    for part in parts:
        ex = [e * explode for e in part.get("explode", (0, 0, 0))]
        m = vtk.vtkPolyDataMapper()
        m.SetInputData(poly(part, ex))
        a = vtk.vtkActor()
        a.SetMapper(m)
        pr = a.GetProperty()
        pr.SetColor(*part["color"])
        pr.SetSpecular(0.25)
        pr.SetSpecularPower(25)
        pr.SetDiffuse(0.85)
        pr.SetAmbient(0.18)
        if alpha and part.get("material") in alpha:
            pr.SetOpacity(alpha[part["material"]])
        ren.AddActor(a)
    ren.SetUseDepthPeeling(True)
    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.SetAlphaBitPlanes(1)
    win.SetMultiSamples(0)
    win.AddRenderer(ren)
    win.SetSize(*size)
    cam = ren.GetActiveCamera()
    d, up = VIEWS[view]
    ren.ResetCamera()
    fp = cam.GetFocalPoint()
    cam.SetPosition(fp[0] + d[0] * 1000, fp[1] + d[1] * 1000, fp[2] + d[2] * 1000)
    cam.SetViewUp(*up)
    if view in ("top", "under", "side", "front"):
        cam.ParallelProjectionOn()
    ren.ResetCamera()
    cam.Zoom(1.15 * zoom)
    light = vtk.vtkLight()
    light.SetLightTypeToCameraLight()
    light.SetPosition(0.4, 0.6, 1)
    light.SetIntensity(0.55)
    ren.AddLight(light)
    win.Render()
    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(win)
    w2i.Update()
    wr = vtk.vtkPNGWriter()
    wr.SetFileName(out)
    wr.SetInputConnection(w2i.GetOutputPort())
    wr.Write()
    print(out)


def load():
    with open(os.path.join(ROOT, "out", "parts.json")) as f:
        d = json.load(f)
    hw = []
    hw_path = os.path.join(ROOT, "out", "hardware.json")
    if os.path.exists(hw_path):
        with open(hw_path) as f:
            hw = json.load(f)
    return d, hw


def main():
    d, hw = load()
    parts = [p for p in d["parts"] if "optional" not in p["name"]]
    parts += [h for h in hw if h["name"].startswith("Winglets")]      # the sheet winglets belong to the outside view
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        out, view = sys.argv[2], sys.argv[3]
        sel = [p for p in parts + hw if not sys.argv[4:] or any(s in p["name"] for s in sys.argv[4:])]
        render(sel, out, view)
        return
    img = os.path.join(ROOT, "docs", "images")
    os.makedirs(img, exist_ok=True)
    render(parts, os.path.join(img, "hero.png"), "iso")
    render(parts, os.path.join(img, "top.png"), "top")
    render(parts, os.path.join(img, "underside.png"), "under")
    render(parts, os.path.join(img, "exploded.png"), "iso", explode=1.0)
    xr = [p for p in parts if p["name"] not in ("05_canopy",)] + [h for h in hw if not h["name"].startswith("Winglets")]
    render(xr, os.path.join(img, "xray.png"), "top", alpha={"LW-PLA": 0.25, "LW-PLA-VASE": 0.35, "PLA": 0.9})
    bay = [p for p in parts if p["name"] in ("02a_body_front", "02b_body_rear", "06_battery_tray", "07_o4_lite_tray", "08_fc_plate", "01_nose")] + hw
    render(bay, os.path.join(img, "bay.png"), "iso", zoom=1.7)
    trays = [p for p in parts if "tray" in p["name"] or "fc_plate" in p["name"]]
    render(trays, os.path.join(img, "trays.png"), "iso", explode=0.25)


if __name__ == "__main__":
    main()
