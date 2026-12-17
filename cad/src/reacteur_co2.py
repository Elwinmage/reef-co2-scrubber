"""Recirculating CO2 scrubber (soda lime) for a 150/145 mm clear tube.

Parametric CadQuery model, exported by build.py.
All dimensions in millimetres. Every part is exported in its print orientation.
"""
import math
import cadquery as cq

# ---------------------------------------------------------------- parameters
TUBE_OD = 150.0
TUBE_ID = 145.0
TUBE_LEN = 300.0        # only used for the assembly view
GLUE_GAP = 0.35         # radial gap between tube and sockets (glue + tolerance)
SOCKET_DEPTH = 30.0
SOCKET_WALL = 5.0

# main lid seal: O-ring 155 x 4, or 4 mm silicone cord
SEAL_CS = 4.0
GROOVE_ID = 157.0
GROOVE_W = 5.2
GROOVE_D = 3.0          # 25 % squeeze

N_BOLTS = 8             # M5 x 25 hex head
BOLT_R = 90.0
BOLT_HOLE = 5.5
BOLT_HEX_AF = 8.3
BOLT_HEAD_H = 4.2
FLANGE_R = 97.0
COLLAR_T = 10.0
LID_T = 8.0

# base
FLOOR_T = 5.0
PLENUM_R = 67.0
PORT_Z = 22.0
LEDGE_Z = 42.0
PORT_FACE = 88.0        # distance from axis to the flat port face
PORT_ANGLES = (-30.0, 30.0)
GRID_T = 5.0
GRID_R = 71.5

# screwed fittings (custom printed thread)
TH_MAJOR = 20.0
TH_PITCH = 2.5
TH_DEPTH = 1.3
TH_LEN = 12.0
TH_CLEAR = 0.30         # radial clearance added to the female thread
HEX_AF = 34.0
HEX_T = 8.0
FO_ID = 22.0            # O-ring 22 x 2.5 groove
FO_W = 3.2
FO_D = 1.9

# barbs: (root diameter, barb diameter, bore)
BARB_HOSE_ID12 = (12.0, 13.2, 8.5)   # hose 12 mm inside
BARB_HOSE_OD12 = (9.0, 10.0, 6.5)    # hose 9/12 (12 mm outside)


SOCKET_R = TUBE_OD / 2 + GLUE_GAP
SLEEVE_R = SOCKET_R + SOCKET_WALL
SEAT_Z = LEDGE_Z + GRID_T


def cyl(r, h, z=0.0):
    return cq.Workplane("XY").workplane(offset=z).circle(r).extrude(h)


def ring(ro, ri, h, z=0.0):
    return cq.Workplane("XY").workplane(offset=z).circle(ro).circle(ri).extrude(h)


def thread(length, clear=0.0, over=0.0):
    """External thread going from z=0 (seat) to z=-length. `over` extends both ends."""
    rmaj = TH_MAJOR / 2 + clear
    rmin = rmaj - TH_DEPTH
    p = TH_PITCH
    # ridge built from ruled helical faces: flanks near 45 degrees, flat crest
    root = 0.5 * p * 0.86 + clear * 0.3
    crest = root - 0.75
    turns = math.ceil(length / p) + 3
    z0 = -(math.ceil(length / p) + 1.5) * p
    e = 0.2                              # ridge sinks into the core
    prof = [(rmin - e, -root - 0.1), (rmaj, -crest), (rmaj, crest), (rmin - e, root + 0.1)]
    hel = [cq.Wire.makeHelix(p, turns * p, r, cq.Vector(0, 0, z0 + dz)) for r, dz in prof]
    faces = [cq.Face.makeRuledSurface(hel[i], hel[(i + 1) % 4]) for i in range(4)]
    shells = [f for sh in faces for f in sh.Faces()]
    for zz in (z0, z0 + turns * p):
        shells.append(cq.Face.makeFromWires(cq.Wire.makePolygon(
            [cq.Vector(r, 0, zz + dz) for r, dz in prof], close=True)))
    ridge = cq.Workplane(obj=cq.Solid.makeSolid(cq.Shell.makeShell(shells)).fix())
    box = cyl(rmaj + 2, length + 2 * over, -length - over)
    core = cyl(rmin, length + 2 * over, -length - over)
    return core.union(ridge.intersect(box))


def port_cutter(depth):
    """Female thread cutter, seat plane at z=0, hole towards -z."""
    r = TH_MAJOR / 2 + TH_CLEAR
    cham = cq.Workplane("XY").circle(r + 0.5).workplane(offset=-1.5).circle(r - 1.0).loft()
    return thread(depth, TH_CLEAR, over=0.5).union(cham)


def head(through=0.0):
    """Hex head with face O-ring groove and thread; seat plane z=0, thread towards -z."""
    h = cq.Workplane("XY").polygon(6, HEX_AF / math.cos(math.pi / 6)).extrude(HEX_T)
    h = h.cut(ring(FO_ID / 2 + FO_W, FO_ID / 2, FO_D))
    t = thread(TH_LEN)
    # lead-in chamfer at the thread tip
    cone = (cq.Workplane("XY").workplane(offset=-TH_LEN).circle(TH_MAJOR / 2 - 1.5)
            .workplane(offset=TH_LEN).circle(TH_MAJOR / 2 - 1.5 + TH_LEN).loft())
    h = h.union(t.intersect(cone))
    if through:
        h = h.cut(cyl(through / 2, 80, -40))
    return h


def barb(root, tip, bore, n=4, step=6.0):
    z0 = HEX_T
    r1, r2, rb = root / 2, tip / 2, bore / 2
    cone_h = (HEX_AF / 2 - r1) * 0.9
    stem = z0 + cone_h
    pts = [(rb, z0 - 1), (HEX_AF / 2, z0 - 1), (HEX_AF / 2, z0), (r1, stem), (r1, stem + 1)]
    z = stem + 1
    for _ in range(n):
        pts += [(r2, z), (r2, z + 0.8), (r1, z + step)]
        z += step
    pts += [(rb, z)]
    body = cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))
    return head(bore).union(body)


def base():
    b = cyl(SLEEVE_R, SEAT_Z + SOCKET_DEPTH)
    for a in PORT_ANGLES:
        boss = cq.Workplane("XY").box(PORT_FACE, 40, LEDGE_Z, centered=(False, True, False))
        b = b.union(boss.rotate((0, 0, 0), (0, 0, 1), a))
    b = b.cut(cyl(PLENUM_R, 200, FLOOR_T))
    b = b.cut(cyl(GRID_R + 0.8, 200, LEDGE_Z))
    b = b.cut(cyl(SOCKET_R, 200, SEAT_Z))
    # glue lead-in
    zt = SEAT_Z + SOCKET_DEPTH
    b = b.cut(cq.Workplane("XY").workplane(offset=zt - 2).circle(SOCKET_R)
              .workplane(offset=2).circle(SOCKET_R + 2).loft())
    # posts carrying the grid
    pts = [(0, 0)] + [(40 * math.cos(math.radians(a)), 40 * math.sin(math.radians(a)))
                      for a in range(0, 360, 60)]
    b = b.union(cq.Workplane("XY").workplane(offset=FLOOR_T - 1).pushPoints(pts)
                .circle(5).extrude(LEDGE_Z - FLOOR_T + 1))
    for a in PORT_ANGLES:
        c = (port_cutter(PORT_FACE - PLENUM_R + 3).rotate((0, 0, 0), (0, 1, 0), 90)
             .translate((PORT_FACE, 0, PORT_Z)).rotate((0, 0, 0), (0, 0, 1), a))
        b = b.cut(c)
    return b


def bolts():
    return cq.Workplane("XY").polarArray(BOLT_R, 22.5, 360, N_BOLTS)


def collar():
    """Printed sealing face down; sealing face is z=0, tube enters from the top."""
    c = cyl(FLANGE_R, COLLAR_T).union(cyl(SLEEVE_R, 5 + SOCKET_DEPTH))
    c = c.cut(cyl(TUBE_ID / 2, 100)).cut(cyl(SOCKET_R, 100, 5))
    zt = 5 + SOCKET_DEPTH
    c = c.cut(cq.Workplane("XY").workplane(offset=zt - 2).circle(SOCKET_R)
              .workplane(offset=2).circle(SOCKET_R + 2).loft())
    c = c.cut(bolts().circle(BOLT_HOLE / 2).extrude(COLLAR_T))
    c = c.cut(cq.Workplane("XY").workplane(offset=COLLAR_T - BOLT_HEAD_H)
              .polarArray(BOLT_R, 22.5, 360, N_BOLTS)
              .polygon(6, BOLT_HEX_AF / math.cos(math.pi / 6)).extrude(20))
    return c


def lid():
    """Printed outer face down; seal groove faces up."""
    d = cyl(FLANGE_R, LID_T).union(cyl(18, 16))
    ro = TUBE_ID / 2 - 0.8
    d = d.union(ring(ro, ro - 4, 5, LID_T - 1))
    for a in range(0, 180, 60):
        d = d.union(cq.Workplane("XY").box(2 * ro - 4, 4, 5, centered=(True, True, False))
                    .translate((0, 0, LID_T - 1)).rotate((0, 0, 0), (0, 0, 1), a))
    d = d.cut(ring(GROOVE_ID / 2 + GROOVE_W, GROOVE_ID / 2, 10, LID_T - GROOVE_D))
    d = d.cut(bolts().circle(BOLT_HOLE / 2).extrude(LID_T))
    d = d.cut(port_cutter(16).rotate((0, 0, 0), (1, 0, 0), 180))
    return d


def grid(handle=False):
    slot, bar, seg, rib = 2.0, 2.4, 18.0, 2.4
    g = cyl(GRID_R, GRID_T)
    rin = GRID_R - 4
    pts = []
    ny = int(rin // (slot + bar))
    for j in range(-ny, ny + 1):
        for i in range(-4, 5):
            pts.append((i * (seg + rib), j * (slot + bar)))
    cut = cq.Workplane("XY").pushPoints(pts).rect(seg, slot).extrude(GRID_T)
    cut = cut.intersect(cyl(rin, GRID_T))
    g = g.cut(cut)
    if handle:
        knob = (cq.Workplane("XZ").polyline([(0, 0), (9.3, 0), (9.3, GRID_T), (7, GRID_T + 2), (7, 14), (12, 19), (12, 23), (0, 23)])
                .close().revolve(360, (0, 0, 0), (0, 1, 0)))
        g = g.union(knob)
    return g


def flip(w):
    b = w.rotate((0, 0, 0), (1, 0, 0), 180)
    return b.translate((0, 0, -b.val().BoundingBox().zmin))


def build():
    return {
        "01_base_collee": base(),
        "02_collerette_collee": collar(),
        "03_couvercle": lid(),
        "04_grille_basse": grid(),
        "05_grille_haute_poignee": grid(True),
        "06_embout_tuyau_int12": flip(barb(*BARB_HOSE_ID12)),
        "07_embout_tuyau_ext12": flip(barb(*BARB_HOSE_OD12)),
        "08_bouchon": flip(head()),
        "09_prise_air_4mm": flip(head(4.0)),
        "00_bague_test_tube": ring(SOCKET_R + 3, SOCKET_R, 6),
    }


def assembly(p):
    a = cq.Assembly()
    zc = SEAT_Z + TUBE_LEN + 5                     # sealing plane
    fit = barb(*BARB_HOSE_ID12)
    def side(w, ang):
        return (w.rotate((0, 0, 0), (0, 1, 0), 90).translate((PORT_FACE, 0, PORT_Z))
                .rotate((0, 0, 0), (0, 0, 1), ang))
    a.add(p["01_base_collee"], name="base", color=cq.Color(.15, .35, .6))
    a.add(p["04_grille_basse"].translate((0, 0, LEDGE_Z)), name="grille_basse", color=cq.Color(.9, .6, .2))
    a.add(ring(TUBE_OD / 2, TUBE_ID / 2, TUBE_LEN, SEAT_Z), name="tube", color=cq.Color(.7, .85, .95, .3))
    a.add(p["05_grille_haute_poignee"].translate((0, 0, zc - 50)), name="grille_haute", color=cq.Color(.9, .6, .2))
    a.add(p["02_collerette_collee"].rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zc)),
          name="collerette", color=cq.Color(.15, .35, .6))
    a.add(p["03_couvercle"].rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zc + LID_T)),
          name="couvercle", color=cq.Color(.2, .55, .5))
    a.add(side(fit, -30), name="entree_1", color=cq.Color(.8, .3, .25))
    a.add(side(fit, 30), name="entree_2", color=cq.Color(.8, .3, .25))
    a.add(fit.translate((0, 0, zc + LID_T)), name="sortie", color=cq.Color(.8, .3, .25))
    return a
