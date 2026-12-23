"""Quick connectors (bayonet + double O-ring) and wall mount for the CO2 scrubber.

All dimensions in millimetres. Every part is exported in its print orientation.
"""
import math
import cadquery as cq
import reacteur_co2 as R


# ------------------------------------------------------------ quick connector
HOSE_ROOT, HOSE_TIP, BORE = 9.2, 10.2, 7.0   # hose 9/12

SEAL_BORE = 14.6        # female sealing bore
SPIGOT = 14.1           # male spigot
OR_FLOOR = 10.6         # groove floor for O-ring 10 x 2.5 (about 18 % squeeze)
OR_W = 3.4
OR_Z = (6.5, 12.5)      # groove start, from the skirt floor
SPIGOT_L = 19.0

BODY_R = 11.0           # female outer radius
LUG_R = 13.6
LUG_HALF = 12.0         # lug half angle, degrees
SKIRT_RI = 11.3
SLOT_R = 13.9
SKIRT_RO = 16.5
SKIRT_H = 17.5
SLOT_HALF = 14.5
TURN = 50.0             # locking rotation, degrees
HOOK = 1.0              # axial drop that keeps the lug locked
BODY_L = 19.0           # straight female length

# ------------------------------------------------------------------ wall mount
AXIS = 102.0            # tube axis to wall
CLIP_RI = R.TUBE_OD / 2 + 0.2
CLIP_T = 6.0
CLIP_H = 25.0
CLIP_OPEN = 62.0        # half opening angle, degrees
LIP_R = 11.0            # radius of the curled lips
STEM_HALF = 35.0
SCREW_Y = 22.0
SCREW_D = 5.0
LOW_CLIP_Z = 130.0      # lower clip centre above the shelf, clear of the side collar
HEAD_D = 10.5

CONS_W = 50.0
CONS_T = 8.0
CONS_LEN = AXIS + R.SLEEVE_R + 6.0
CONS_UP, CONS_DOWN = 35.0, 130.0


def rev(pts, angle=360.0, start=0.0):
    """Revolve an (r, z) profile around Z over `angle`, starting at `start` degrees."""
    w = cq.Workplane("XZ").polyline(pts).close().revolve(angle, (0, 0, 0), (0, 1, 0))
    b = w.val().BoundingBox()
    if angle < 360:                       # normalise direction: sweep towards +angle
        mid = w.val().Center()
        if math.degrees(math.atan2(mid.y, mid.x)) < 0:
            w = w.rotate((0, 0, 0), (0, 0, 1), angle)
    return w.rotate((0, 0, 0), (0, 0, 1), start)


def barb_pts(z0, n=4, step=5.5):
    """Outer barb contour going up from z0, ending on the bore."""
    r1, r2 = HOSE_ROOT / 2, HOSE_TIP / 2
    pts, z = [(r1, z0), (r1, z0 + 1)], z0 + 1
    for _ in range(n):
        pts += [(r2, z), (r2, z + 0.8), (r1, z + step)]
        z += step
    return pts + [(BORE / 2, z)]


def female_core(inner_bore, length):
    """Socket, mouth at z=0, body towards +z."""
    rb = SEAL_BORE / 2
    cone = rb - inner_bore / 2
    body = rev([(0, 0), (BODY_R - 0.6, 0), (BODY_R, 0.6), (BODY_R, length), (0, length)])
    for a in (0, 180):
        # no profile point may sit on the body surface, it breaks the boolean
        lug = [(BODY_R - 1, 4), (LUG_R, 4 + LUG_R - BODY_R + 1),
               (LUG_R, 10), (BODY_R - 1, 10 + LUG_R - BODY_R + 1)]
        body = body.union(rev(lug, 2 * LUG_HALF, a - LUG_HALF))
    cut = rev([(0, -1), (rb + 1.3, -1), (rb + 1.3, 0), (rb, 4), (rb, 19.5),
               (inner_bore / 2, 19.5 + cone), (0, 19.5 + cone)])
    return body, cut


def socket_screwed():
    """Female socket with the reactor thread; printed mouth down."""
    bore = 8.5
    flare = R.HEX_AF / 2 - BODY_R
    body, cut = female_core(bore, BODY_L + 1)
    zf = BODY_L + flare
    body = body.union(rev([(0, BODY_L), (BODY_R, BODY_L), (R.HEX_AF / 2, zf), (0, zf)]))
    h = R.head().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zf + R.HEX_T))
    body = body.union(h)
    return body.cut(cut).cut(R.cyl(bore / 2, 100, 15))


def socket_inline():
    """Female socket with a hose barb, for the skimmer side; printed mouth down."""
    L = 24.0
    body, cut = female_core(BORE, L)
    top = L + (BODY_R - HOSE_ROOT / 2)
    stem = rev([(0, L - 1), (BODY_R, L - 1), (BODY_R, L)] + barb_pts(top) +
               [(0, top + 1 + 4 * 5.5)])
    return body.union(stem).cut(cut).cut(R.cyl(BORE / 2, 100, 15))


def plug(blind=False):
    """Male plug. Skirt floor at z=0, skirt and spigot towards +z; barb towards -z."""
    ro, rs, rf = SKIRT_RO, SPIGOT / 2, OR_FLOOR / 2
    t = 5.0
    p = rev([(0, -t), (ro - 0.8, -t), (ro, -t + 0.8), (ro, SKIRT_H), (SKIRT_RI + 0.8, SKIRT_H),
             (SKIRT_RI, SKIRT_H - 0.8), (SKIRT_RI, 0), (0, 0)])
    sp = [(0, -1), (rs, -1)]
    for z in OR_Z:
        sp += [(rs, z), (rf, z), (rf, z + OR_W), (rs - 0.4, z + OR_W), (rs, z + OR_W + 0.4)]
    sp += [(rs, SPIGOT_L - 1), (rs - 1, SPIGOT_L), (0, SPIGOT_L)]
    p = p.union(rev(sp))
    # J slots: the lug travels towards negative angles (clockwise locking)
    def roof(d):
        return [(SKIRT_RI - 0.6, 10 + d + LUG_R - SKIRT_RI + 0.6), (SLOT_R, 10 + d + LUG_R - SLOT_R)]
    for a in (0, 180):
        entry = [(SKIRT_RI - .6, 4.7), (SLOT_R, 4.7), (SLOT_R, 40), (SKIRT_RI - .6, 40)]
        p = p.cut(rev(entry, 2 * SLOT_HALF, a - SLOT_HALF))
        (r1, z1), (r2, z2) = roof(0.7)
        p = p.cut(rev([(r1, 4.7), (r2, 4.7), (r2, z2), (r1, z1)], TURN + 2 * SLOT_HALF,
                      a - TURN - SLOT_HALF))
        (r1, z1), (r2, z2) = roof(0.7 + HOOK)
        p = p.cut(rev([(r1, 4.7), (r2, 4.7), (r2, z2), (r1, z1)], 2 * SLOT_HALF,
                      a - TURN - SLOT_HALF))
    # finger grips, and a ridge showing the slot entries
    for i in range(18):
        if i % 9:
            g = R.cyl(1.6, 60, -30).translate((ro + 0.7, 0, 0))
            p = p.cut(g.rotate((0, 0, 0), (0, 0, 1), i * 20))
    for a in (0, 180):
        rib = cq.Workplane("XY").box(2.2, 2.4, SKIRT_H + t - 1.6).translate(
            (ro + 0.1, 0, (SKIRT_H - t) / 2))
        p = p.union(rib.rotate((0, 0, 0), (0, 0, 1), a))
    if blind:
        return p
    c = ro - 0.8 - HOSE_ROOT / 2
    prof = [(0, t - 1), (ro - 0.8, t - 1), (ro - 0.8, t)] + barb_pts(t + c) + [(0, t + c + 1 + 4 * 5.5)]
    tail = rev(prof).rotate((0, 0, 0), (1, 0, 0), 180)
    return p.union(tail).cut(R.cyl(BORE / 2, 200, -100))


def clip():
    """Horseshoe clip. Wall plane is x=0, tube axis at x=AXIS, z from 0 to CLIP_H."""
    ri, ro = CLIP_RI, CLIP_RI + CLIP_T
    h = CLIP_H
    c = R.ring(ro, ri, h)
    w = 300.0
    a = math.radians(CLIP_OPEN)
    wedge = cq.Workplane("XY").polyline(
        [(0, 0), (w * math.cos(a), w * math.sin(a)), (2 * w, 0),
         (w * math.cos(a), -w * math.sin(a))]).close().extrude(h)
    c = c.cut(wedge)
    # curled lips: a short arc bending outwards, finished by a round bead
    rm = ri + CLIP_T / 2
    rl = LIP_R
    for s in (1, -1):
        cx, cy = (rm + rl) * math.cos(a), s * (rm + rl) * math.sin(a)
        lip = R.ring(rl + CLIP_T / 2, rl - CLIP_T / 2, h).translate((cx, cy, 0))
        th0 = math.degrees(math.atan2(-cy, -cx))       # from lip centre to clip arm end
        sector = cq.Workplane("XY").polyline([(0, 0)] + [
            (40 * math.cos(math.radians(th0 + s * k)), 40 * math.sin(math.radians(th0 + s * k)))
            for k in (0, 25, 50, 75)]).close().extrude(h).translate((cx, cy, 0))
        lip = lip.intersect(sector)
        e = math.radians(th0 + s * 75)
        bead = R.cyl(CLIP_T / 2, h).translate((cx + rl * math.cos(e), cy + rl * math.sin(e), 0))
        c = c.union(lip).union(bead)
    c = c.translate((AXIS, 0, 0))
    stem = cq.Workplane("XY").box(AXIS, 2 * STEM_HALF, h, centered=(False, True, False))
    stem = stem.cut(R.cyl(ri + 1, h).translate((AXIS, 0, 0)))
    c = c.union(stem)
    for y in (SCREW_Y, -SCREW_Y):
        c = c.cut(cq.Workplane("YZ").center(y, h / 2).circle(SCREW_D / 2).extrude(60))
        c = c.cut(cq.Workplane("YZ").workplane(offset=7).center(y, h / 2).circle(HEAD_D / 2).extrude(60))
    return c


def console():
    """Load-bearing bracket under the base. Shelf top is z=0, wall plane x=0."""
    t, L, dn, up = CONS_T, CONS_LEN, CONS_DOWN, CONS_UP
    foot = dn - 28
    p = (cq.Workplane("XZ").polyline([(0, up), (t, up), (t, 0), (AXIS + R.SLEEVE_R + 1, 0),
         (AXIS + R.SLEEVE_R + 3, 2), (L, 2), (L, -t), (t, -foot), (t, -dn), (0, -dn)])
         .close().extrude(CONS_W / 2, both=True))
    # triangular window parallel to the diagonal
    sl = (foot - t) / (L - t)
    off = t * math.sqrt(1 + sl * sl)
    def zd(x):
        return -t - (L - x) * sl + off
    x2 = L - (off) / sl
    win = (cq.Workplane("XZ").polyline([(t, -t), (x2, -t), (t, zd(t))]).close()
           .extrude(CONS_W, both=True).edges("|Y").fillet(3))
    p = p.cut(win)
    # keep the front stop clear of the port bosses
    for y in (32.5, -32.5):
        p = p.cut(cq.Workplane("XY").box(60, 35, 10, centered=(False, True, False))
                  .translate((L - 30, y, 0)))
    for z in (up - 12, -dn + 12):
        for y in (14, -14):
            p = p.cut(cq.Workplane("YZ").center(y, z).circle(SCREW_D / 2).extrude(t))
    return p


def up(w):
    """Drop a part on the print bed."""
    return w.translate((0, 0, -w.val().BoundingBox().zmin))


def build():
    return {
        "10_prise_vissee_reacteur": socket_screwed(),
        "11_prise_tuyau_ecumeur": socket_inline(),
        "12_fiche_tuyau_9_12": up(plug()),
        "13_capuchon_etanche": up(plug(True)),
        "14_clip_mural_D150": clip(),
        "15_console_murale": up(console().rotate((0, 0, 0), (1, 0, 0), 90)),
    }


def assembly(top=0.0):
    """`top`: height of what is screwed between the lid and the upper connector."""
    a = R.assembly(R.build())
    for n in ("entree_1", "entree_2", "sortie"):
        a.remove(n)
    b = cq.Assembly()
    # ports face away from the wall
    b.add(a, name="reacteur", loc=cq.Location(cq.Vector(AXIS, 0, 0)))
    zf = BODY_L + R.HEX_AF / 2 - BODY_R + R.HEX_T
    soc = socket_screwed().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zf))
    # plug locked on the socket (1.7 mm pull-back, locking angle)
    plg = (plug().rotate((0, 0, 0), (0, 0, 1), TURN).translate((0, 0, -1.2))
           .rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zf)))
    red, grey = cq.Color(.8, .3, .25), cq.Color(.35, .35, .38)
    ztop = R.SEAT_Z + R.TUBE_LEN + 5 + R.LID_T + top
    def side(w, ang):
        return (w.rotate((0, 0, 0), (0, 1, 0), 90).translate((R.PORT_FACE, 0, R.PORT_Z))
                .rotate((0, 0, 0), (0, 0, 1), ang).translate((AXIS, 0, 0)))
    b.add(side(soc, R.PORT_ANGLES[0]), name="prise_0", color=red)
    b.add(side(plg, R.PORT_ANGLES[0]), name="fiche_0", color=grey)
    b.add(side(R.head(), R.PORT_ANGLES[1]), name="bouchon", color=grey)
    b.add(soc.translate((AXIS, 0, ztop)), name="prise_h", color=red)
    b.add(plg.translate((AXIS, 0, ztop)), name="fiche_h", color=grey)
    g = cq.Color(.45, .6, .3)
    b.add(console(), name="console", color=g)
    b.add(clip().translate((0, 0, LOW_CLIP_Z - CLIP_H / 2)), name="clip_bas", color=g)
    b.add(clip().translate((0, 0, R.TUBE_LEN - 5 - CLIP_H / 2)), name="clip_haut", color=g)
    return b
