"""Water trap for the air return line of the CO2 scrubber: bowl, drain valve, wall clip.

The head with the float switch is in piege_flotteur_inox.py.
Working frame: bowl rim / head sealing plane is z=0, bowl goes towards -z.
All dimensions in millimetres. Every part is exported in its print orientation.
"""
import math
import cadquery as cq
import reacteur_co2 as R
import raccords_supports as Q

rev, cyl = Q.rev, R.cyl

# bowl
BOWL_RI, BOWL_T = 50.0, 3.5
BOWL_CYL = 90.0                 # straight inner length
RIM_H = 16.0
BIG = dict(major=59.5, pitch=4.0, depth=1.5, flank=1.2)     # bowl thread (radius)
BOSS_R = 15.0
# head
PLATE_T = 8.0
SKIRT_L = 14.0
HEAD_R = 64.5
SEAL_ID, SEAL_W, SEAL_D = 105.5, 4.0, 2.2                   # O-ring 105 x 3
# drain valve, heights measured upwards from the knob seat
V_BORE, V_SPIGOT, V_FLOOR = 14.6, 14.1, 10.6                # O-rings 10 x 2.5
V_TOP = 44.0

CONE_H = BOWL_RI - V_BORE / 2
Z_DRAIN = -(BOWL_CYL + CONE_H + V_TOP)


def thread(major, pitch, depth, flank, length, clear=0.0, over=0.0):
    """External thread from z=0 down to z=-length (major is a radius)."""
    rmaj, p, e = major + clear, pitch, 0.2
    rmin = rmaj - depth
    root = 0.43 * p + clear * 0.3
    crest = root - flank
    turns = math.ceil(length / p) + 3
    z0 = -(math.ceil(length / p) + 1.5) * p
    prof = [(rmin - e, -root - 0.1), (rmaj, -crest), (rmaj, crest), (rmin - e, root + 0.1)]
    hel = [cq.Wire.makeHelix(p, turns * p, r, cq.Vector(0, 0, z0 + dz)) for r, dz in prof]
    sh = [f for i in range(4) for f in cq.Face.makeRuledSurface(hel[i], hel[(i + 1) % 4]).Faces()]
    for zz in (z0, z0 + turns * p):
        sh.append(cq.Face.makeFromWires(cq.Wire.makePolygon(
            [cq.Vector(r, 0, zz + dz) for r, dz in prof], close=True)))
    ridge = cq.Workplane(obj=cq.Solid.makeSolid(cq.Shell.makeShell(sh)).fix())
    # the kernel sometimes drops a body on tangent cuts: check the volume and nudge the end
    for extra in (0, 0.13, 0.27, 0.41, 0.56):
        h = length + extra + 2 * over
        z = -length - extra - over
        t = cyl(rmin, h, z).union(ridge.intersect(cyl(rmaj + 2, h, z)))
        fill = (t.val().Volume() / (math.pi * h) - rmin ** 2) / (rmaj ** 2 - rmin ** 2)
        if t.val().isValid() and 0.35 < fill < 0.85:
            return t
    raise RuntimeError("thread generation failed")


def lead_in(major, length, c=1.5):
    """Cone trimming the free end of an external thread."""
    return rev([(0, 1), (major + 2, 1), (major + 2, -length + c + 2), (major - c, -length), (0, -length)])


def flip(w):
    return w.rotate((0, 0, 0), (1, 0, 0), 180)


def bowl():
    core = BIG["major"] - BIG["depth"]
    ro = BOWL_RI + BOWL_T
    k = BOWL_T * math.tan(math.radians(22.5))
    zc = -BOWL_CYL - k
    b = rev([(0, -RIM_H + 4), (core, -RIM_H + 4), (core, -RIM_H), (ro, -RIM_H), (ro, zc),
             (BOSS_R, zc - (ro - BOSS_R)), (BOSS_R, Z_DRAIN), (0, Z_DRAIN)])
    t = thread(length=RIM_H - 3, **BIG)
    top = rev([(0, 0), (core, 0), (BIG["major"] + 1, -2.5), (BIG["major"] + 1, -40), (0, -40)])
    b = b.union(t.intersect(top))
    rb = V_BORE / 2
    zd = lambda h: Z_DRAIN + h
    inner = rev([(0, 1), (BOWL_RI, 1), (BOWL_RI, -BOWL_CYL), (rb, zd(V_TOP)), (rb, zd(40)),
                 (rb + 2, zd(38)), (rb + 2, zd(27.5)), (rb, zd(25.5)), (rb, zd(14.7)),
                 (rb + 1.1, zd(13.7)), (rb + 1.1, zd(9)), (0, zd(9))])
    b = b.cut(flip(R.port_cutter(13.1)).translate((0, 0, Z_DRAIN)))
    return b.cut(inner)


def drain():
    """Drain screw in valve frame: seat plane z=0, stem up, hose barb down."""
    k = 10.0
    kn = cyl(19, k, -k)
    for i in range(16):
        kn = kn.cut(cyl(2, 40, -30).translate((20, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 22.5 * i))
    t = R.thread(10.5)
    tip = rev([(0, 1), (12, 1), (12, -10.5 + 3.5), (8.5, -10.5), (0, -10.5)])
    b = kn.union(flip(t.intersect(tip)))
    rs, rf = V_SPIGOT / 2, V_FLOOR / 2
    sp = [(0, -3), (rs, -3)]
    for z, rl in ((21.8, rs), (40.3, 6.4)):
        sp += [(rs, z), (rf, z), (rf, z + 3.4), (rl, z + 3.4)]
    sp += [(6.4, 44.7), (5.9, 45.2), (0, 45.2)]
    b = b.union(rev(sp))
    c = 17.4 - Q.HOSE_ROOT / 2
    tail = rev([(0, k - 1), (17.4, k - 1), (17.4, k)] + Q.barb_pts(k + c, n=2) + [(0, k + c + 12)])
    b = b.union(flip(tail))
    b = b.cut(rev([(0, -60), (3, -60), (3, 36.3), (0.6, 38.7), (0, 38.7)]))
    for a in (0, 90):
        b = b.cut(cq.Workplane("XZ").center(0, 35.5).circle(2.4).extrude(20, both=True)
                  .rotate((0, 0, 0), (0, 0, 1), a))
    return b


def wall_clip():
    """Horseshoe clip for the bowl; the rim ledge rests on it and carries the weight."""
    keep = {k: getattr(Q, k) for k in ("AXIS", "CLIP_RI", "CLIP_T", "STEM_HALF", "SCREW_Y")}
    Q.AXIS, Q.CLIP_RI, Q.CLIP_T, Q.STEM_HALF, Q.SCREW_Y = AXIS, BOWL_RI + BOWL_T + 0.2, 5.0, 28.0, 17.0
    try:
        return Q.clip()
    finally:
        for k, v in keep.items():
            setattr(Q, k, v)


AXIS = 72.0


def build():
    u = Q.up
    return {
        "17_piege_cuve": u(flip(bowl())),
        "19_piege_vis_de_purge": u(drain()),
        "20_piege_clip_mural_D107": wall_clip(),
    }
