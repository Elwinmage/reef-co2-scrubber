#!/usr/bin/env python3
"""Export every printable part (STL + STEP) and the full assembly.

Usage: pip install cadquery trimesh manifold3d && python cad/src/build.py [--check] [--no-export]
  --check      also verify that the parts of the full assembly do not collide
Edit the parameters at the top of each module, then run this again.
"""
import argparse
import pathlib
import sys

import cadquery as cq

import air_neuf as A
import piege_eau as P
import piege_flotteur_inox as F
import raccords_supports as Q
import reacteur_co2 as R
import surveillance as S

ROOT = pathlib.Path(__file__).resolve().parent.parent


def parts():
    out = {}
    for mod in (R, Q, P, F, S, A):
        out.update(mod.build())
    return dict(sorted(out.items()))


Z_TOP = R.SEAT_Z + R.TUBE_LEN + 5 + R.LID_T    # upper face of the lid


def assembly_items(lens="grand_angle_120", lift=0.0, turn=60.0):
    """Every part in working position: (name, shape, colour). Ports face +y, the wall is at y=-AXIS."""
    items = list(S.placed(lens, lift)) + A.placed(Z_TOP, turn)

    def walk(node, loc, colour):
        loc = loc * node.loc
        colour = node.color.toTuple()[:3] if node.color else colour
        if node.obj is not None:
            w = cq.Workplane(obj=node.obj.val().moved(loc))
            w = w.translate((-Q.AXIS, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 90)
            items.append(("reacteur_" + node.name, w, colour))
        for child in node.children:
            walk(child, loc, colour)

    walk(Q.assembly(A.B_L), cq.Location(), (.5, .5, .5))
    return items


def weld(points, faces, tol=1e-5):
    """Mesh whose points closer than `tol` (mm) are one point.

    trimesh merges by rounding: a point computed twice, with another last digit
    on another processor, can stay double and leave the mesh open.
    """
    import numpy as np
    import trimesh
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    p, f = np.asarray(points, float), np.asarray(faces)
    i, j = cKDTree(p).query_pairs(tol, output_type="ndarray").T
    group = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(len(p),) * 2), directed=False)[1]
    first = np.unique(group, return_index=True)[1]
    f = group[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    return trimesh.Trimesh(p[first], f, process=False)


def to_mesh(shape):
    v, t = shape.val().tessellate(0.03, 0.15)
    return weld([p.toTuple() for p in v], t)


def overlap(a, b):
    """Common volume of two parts (shape, mesh), in mm3."""
    import trimesh
    if a[1].is_volume and b[1].is_volume:
        return trimesh.boolean.intersection([a[1], b[1]], engine="manifold").volume
    return a[0].val().intersect(b[0].val()).Volume()     # exact shapes: slower, needs no closed mesh


def check():
    bad = 0
    for lens, lift in (("grand_angle_120", 0.0), ("grand_angle_120", F.LIFT), ("objectif_standard_66", 0.0)):
        shapes = [(n, w) for n, w, _ in assembly_items(lens, lift)]
        shapes.append(("mur", cq.Workplane().box(900, 20, 1000).translate((100, -Q.AXIS - 10, 150))))
        ms = [(n, w, to_mesh(w)) for n, w in shapes]
        for n, _, m in ms:
            if not m.is_volume:
                print(f"note: the mesh of {n} is not closed here, exact shapes used instead")
        for i in range(len(ms)):
            for j in range(i + 1, len(ms)):
                (a, wa, ma), (b, wb, mb) = ms[i], ms[j]
                if (ma.bounds[0] > mb.bounds[1]).any() or (mb.bounds[0] > ma.bounds[1]).any():
                    continue
                if {a, b} & {"joint_27x3", "joint_8x1.5"}:
                    continue                          # O-rings are meant to be squeezed
                if {a, b} == {"tige", "circlip"} or {a, b} == {"tige", "tete"}:
                    continue                          # bought part; its thread is drawn as a cylinder
                v = overlap((wa, ma), (wb, mb))
                if v > 0.5:
                    bad += 1
                    print(f"COLLISION {lens}: {a} / {b}: {v:.1f} mm3")
        print(f"{lens}, float lift {lift:.1f} mm: {len(ms)} parts checked")
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--no-export", action="store_true")
    opt = ap.parse_args()
    errors = 0
    for name, w in parts().items():
        bb = w.val().BoundingBox()
        m = to_mesh(w)
        ok = w.solids().size() == 1 and w.val().isValid() and m.is_watertight
        errors += not ok
        print(f"{name:32s} {bb.xlen:6.1f} x {bb.ylen:6.1f} x {bb.zlen:6.1f} mm  "
              f"{w.val().Volume() / 1000:6.1f} cm3  {'ok' if ok else 'INVALID'}")
        if not opt.no_export:
            for d in ("stl", "step"):
                (ROOT / d).mkdir(exist_ok=True)
            cq.exporters.export(w, str(ROOT / "stl" / f"{name}.stl"), tolerance=0.03, angularTolerance=0.15)
            cq.exporters.export(w, str(ROOT / "step" / f"{name}.step"))
    if not opt.no_export:
        a = cq.Assembly()
        for n, w, c in assembly_items():
            a.add(w, name=n, color=cq.Color(*c))
        a.export(str(ROOT / "step" / "assemblage_complet.step"))
    if opt.check:
        errors += check()
    sys.exit(1 if errors else 0)
