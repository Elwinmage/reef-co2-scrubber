"""Side mount and monitoring parts (level, air flow, camera) for the CO2 scrubber.

Frame: tube axis is z, reactor base bottom is z=0, +x towards the trap, +y to the front.
All dimensions in millimetres. Every part is exported in its print orientation.
"""
import math
import cadquery as cq
import reacteur_co2 as R
import raccords_supports as Q
import piege_eau as P
import piege_flotteur_inox as F

rev, cyl, flip = P.rev, R.cyl, P.flip

# two-half collar on the tube, resting on the glued base
COL_T, COL_H = 6.0, 25.0
COL_RI = R.TUBE_OD / 2 + 0.2
COL_X = 90.0                       # mating plane with the trap clip (part 20)
COL_Z = R.SEAT_Z + R.SOCKET_DEPTH  # top of the base sleeve
TRAP_X = COL_X + P.AXIS
TRAP_Z = COL_Z + COL_H + P.RIM_H
ARM_X0, ARM_T = 84.0, 10.0         # inner face and thickness of the camera arm
ARM_HOLES = (38.0, 54.0)

# clip of the skimmer silencer (fresh air inlet), on the side opposite to the trap
SIL_D = 50.0                       # outside diameter of the silencer body, at its lower end
SIL_LEN = 90.0                     # body length, estimated on a photo: drawing only
SIL_CLIP = dict(AXIS=36.0, CLIP_RI=SIL_D / 2 + 0.2, CLIP_T=3.0, CLIP_H=25.0, CLIP_OPEN=60.0,
                LIP_R=5.0, STEM_HALF=22.0, SCREW_Y=12.0, SCREW_D=5.5)
SIL_LEDGE_T, SIL_LEDGE_W = 3.0, 4.0  # inner ledge that carries the silencer; open below for its hose

# venturi
V_UP, V_TH = 10.0, 6.0             # upstream and throat diameters
V_LEN = 53.5
TAP_Z = (10.0, 21.0)

# camera box (Freenove ESP32-S3 WROOM CAM)
PCB_W, PCB_L = 28.15, 50.90
CAM_FROM_TOP = 7.8 + 8.1 / 2
CAM_STACK = 11.9                   # camera front to board back
BOX_W, BOX_H, BOX_D, WALL = 70.0, 88.0, 36.0, 2.4
FRONT = 2.5                        # front plate
PCB_X = -13.0
PCB_TOP = 31.0
CAM_Y = PCB_TOP - CAM_FROM_TOP
MOUNT_Y, MOUNT_P = -12.0, 14.0     # 28 x 28 hole pattern on the cover
POSTS = [(sx * 29.0, sy * 38.0) for sx in (1, -1) for sy in (1, -1)]
PIV = 13.0                         # hinge axis to bracket plate
LENS = {"grand_angle_120": 95.0, "objectif_standard_66": 235.0}  # lens to tube distance
CAM_Z = R.SEAT_Z + R.TUBE_LEN / 2
TONGUE_Z = CAM_Z - (CAM_Y - MOUNT_Y) - COL_Z
PIV_X = ARM_X0 + ARM_T / 2


def pivot_y(dist):
    """Front position of the hinge for a given lens to tube distance."""
    d = R.TUBE_OD / 2 + dist + BOX_D + 3 + 5 + PIV
    return math.sqrt(d * d - PIV_X ** 2)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def hexa(af, h):
    return cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(h)


def along_x(w, x, y, z):
    """Turn a z-axis cutter so that it runs towards +x from the given point."""
    return w.rotate((0, 0, 0), (0, 1, 0), 90).translate((x, y, z))


def collar(side):
    """Half collar; side=1 carries the trap clip and the camera arm, side=-1 the silencer clip."""
    ro, h = COL_RI + COL_T, COL_H
    c = cyl(ro, h)
    for s in (1, -1):
        y0, y1 = sorted((s * 70, s * 95))
        c = c.union(box(-9, 9, y0, y1, 0, h))
    if side > 0:
        c = c.union(box(60, COL_X, -28, 28, 0, h)).union(box(40, ARM_X0, 0, 63, 0, h))
    else:
        c = c.union(box(-COL_X, -60, -SIL_CLIP["STEM_HALF"], SIL_CLIP["STEM_HALF"], 0, h))
    c = c.cut(cyl(COL_RI, h))
    c = c.intersect(box(0.5, 200, -200, 200, -1, 99) if side > 0 else box(-200, -0.5, -200, 200, -1, 99))
    for s in (1, -1):
        c = c.cut(along_x(cyl(2.75, 60), -30, s * 88, h / 2))
    if side > 0:
        for y in (17.0, -17.0):                                   # M5 to the trap clip
            c = c.cut(along_x(cyl(2.75, 60), 50, y, h / 2))
            c = c.cut(along_x(hexa(8.3, 40), COL_X - 7 - 40, y, h / 2))
        for y in ARM_HOLES:                                       # M4 to the arm
            c = c.cut(along_x(cyl(2.2, 80), 30, y, h / 2))
            c = c.cut(along_x(hexa(7.3, 60), ARM_X0 - 7 - 60, y, h / 2))
    else:
        for y in (SIL_CLIP["SCREW_Y"], -SIL_CLIP["SCREW_Y"]):     # M5 to the silencer clip
            c = c.cut(along_x(cyl(2.75, 60), -110, y, h / 2))
            c = c.cut(along_x(hexa(8.3, 40), -COL_X + 7, y, h / 2))
    return c


def silencer_clip():
    """Horseshoe clip for the silencer, after the one of the skimmer: a ledge carries it from below."""
    keep = {k: getattr(Q, k) for k in SIL_CLIP}
    for k, v in SIL_CLIP.items():
        setattr(Q, k, v)
    try:
        c = Q.clip()
    finally:
        for k, v in keep.items():
            setattr(Q, k, v)
    ax, ri = SIL_CLIP["AXIS"], SIL_CLIP["CLIP_RI"]
    a = math.radians(SIL_CLIP["CLIP_OPEN"])
    r_in = ri - SIL_LEDGE_W
    ledge = R.ring(ri + 1, r_in, SIL_LEDGE_T).cut(box(0, 99, -r_in, r_in, -1, 9))
    ledge = ledge.cut(box(ri * math.cos(a), 99, -99, 99, -1, 9))
    return c.union(ledge.translate((ax, 0, 0)))


def silencer():
    """Bought part, drawn from photos: (name, shape, colour), lower face of the body on z=0."""
    r, n = SIL_D / 2, SIL_LEN
    red = (.80, .10, .16)
    body = cyl(r, n).cut(cyl(r - 1.5, n, 2)).cut(cyl(4, 9, -1).translate((8, 0, 0)))
    cap = cyl(r + 3, 5, n).union(cyl(12, n - 15, 15)).cut(cyl(10, n - 20, 14))
    for s in (1, -1):
        cap = cap.union(cyl(2.5, 9, n + 4).translate((0, s * 19, 0)))
    nip = cyl(6, 18, -18).cut(cyl(4.5, 30, -25)).translate((8, 0, 0))
    return [("sil_corps", body, (.80, .88, .93)), ("sil_rouge", cap, red), ("sil_embout", nip, (.12, .13, .15))]


def arm(dist):
    """Camera arm, printed flat. Built in the y-z plane, thickness along x from 0."""
    f = pivot_y(dist)
    zt = TONGUE_Z
    # L shape: it runs below the box, then rises behind it
    prof = [(30, 0), (f + 27, 0), (f + 27, zt + 10), (f - 6, zt + 10), (f - 6, zt - 10),
            (f + 9, zt - 10), (f + 9, 45), (f - 12, 22), (70, 22), (62, 25), (30, 25)]
    a = cq.Workplane("YZ").polyline(prof).close().extrude(ARM_T)
    for y in ARM_HOLES:
        a = a.cut(along_x(cyl(2.2, 40), -5, y, COL_H / 2))
    a = a.cut(cyl(2.2, 30).translate((ARM_T / 2, f, zt - 12)))
    return a


def bracket():
    """Fork: plate on z=0, hinge axis along y at height 5 + PIV."""
    b = box(-20, 20, -20, 20, 0, 5)
    for s in (1, -1):
        y0, y1 = sorted((s * 10.2, s * 15.2))
        e = box(-8, 8, y0, y1, 0, 5 + PIV)
        c = cq.Workplane("XZ").center(0, 5 + PIV).circle(8).extrude(-(y1 - y0)).translate((0, y0, 0))
        b = b.union(e).union(c)
    b = b.cut(cq.Workplane("XZ").center(0, 5 + PIV).circle(2.2).extrude(60, both=True))
    for sx in (1, -1):
        for sy in (1, -1):
            b = b.cut(cyl(1.7, 20, -5).translate((sx * MOUNT_P, sy * MOUNT_P, 0)))
    return b


def cam_box():
    """Box body, front face down on z=0, seen from the back (board drops in from +z)."""
    w, h, t = BOX_W / 2, BOX_H / 2, WALL
    top = FRONT + BOX_D
    b = box(-w, w, -h, h, 0, top).edges("|Z").fillet(4)
    b = b.cut(box(-w + t, w - t, -h + t, h - t, FRONT, top))
    for x, y in POSTS:
        b = b.union(cyl(4.2, top - 1, 1).translate((x, y, 0)).intersect(box(-w, w, -h, h, 0, top)))
        b = b.cut(cyl(1.3, 14, top - 14).translate((x, y, 0)))
    # wide-angle opening; a clear 25 x 25 sheet is glued flat on the outer face
    b = b.cut(cq.Workplane("XY").circle(5.3 + FRONT * 1.2).workplane(offset=FRONT).circle(5.3).loft()
              .translate((PCB_X, CAM_Y, 0)))
    # side guides for the board
    g = PCB_W / 2 + 0.3
    yb = PCB_TOP - PCB_L
    for s in (1, -1):
        x0, x1 = sorted((PCB_X + s * g, PCB_X + s * (g + 2)))
        b = b.union(box(x0, x1, yb + 8, PCB_TOP - 3, FRONT - 0.5, FRONT + CAM_STACK + 1.5))
    for s in (1, -1):                                  # top corners, antenna free in between
        x0, x1 = sorted((PCB_X + s * 10, PCB_X + s * (g + 2)))
        b = b.union(box(x0, x1, PCB_TOP + 0.3, PCB_TOP + 2.3, FRONT - 0.5, FRONT + CAM_STACK + 1.5))
    # rests on the module shield, on both sides of the camera
    for s in (1, -1):
        x0, x1 = sorted((PCB_X + s * 5.4, PCB_X + s * 8.0))
        b = b.union(box(x0, x1, CAM_Y - 4, CAM_Y + 4, FRONT - 0.5, FRONT + 6))
    # cable openings at the bottom: USB-C in front of the board, sensors on the other side
    b = b.cut(box(PCB_X - 14, PCB_X + 14, -h - 1, -h + t + 1, FRONT + 2, FRONT + 18))
    b = b.cut(box(8, 23, -h - 1, -h + t + 1, FRONT + 16, top + 1))
    # wire hole for a 5 V LED strip glued on the front
    b = b.cut(cyl(2, 10, -1).translate((18, -30, 0)))
    return b


def cover():
    """Box cover, outer face down. Mirrored in x with respect to the box body."""
    w, h = BOX_W / 2, BOX_H / 2
    c = box(-w, w, -h, h, 0, 3).edges("|Z").fillet(4)
    c = c.union(box(-w + WALL + .3, w - WALL - .3, h - WALL - 2.3, h - WALL - .3, 2, 5))
    for x, y in POSTS:
        c = c.cut(cyl(5, 10, 3).translate((x, y, 0))).cut(cyl(1.7, 9, -1).translate((x, y, 0)))
    L = BOX_D - CAM_STACK - 1.5                        # 1.5 mm foam pad
    c = c.union(box(-PCB_X - 7, -PCB_X + 7, CAM_Y - 7, CAM_Y + 8, 2, 3 + L))
    for sx in (1, -1):
        for sy in (1, -1):
            p = (sx * MOUNT_P, MOUNT_Y + sy * MOUNT_P, 0)
            c = c.cut(cyl(1.7, 9, -1).translate(p))
    return c


def venturi():
    """Flow block: M20 thread and O-ring seat at z=0, female M20 port at the top."""
    b = R.head().union(cyl(16.5, V_LEN))
    b = b.cut(flip(R.port_cutter(13.1)).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, V_LEN)))
    ru, rt = V_UP / 2, V_TH / 2
    b = b.cut(rev([(0, -20), (4.25, -20), (4.25, 3), (ru, 4), (ru, 14), (rt, 18), (rt, 24),
                   (ru, 39), (8.4, 41.5), (8.4, 45), (0, 45)]))
    for z in TAP_Z:                                    # 4 mm PTFE tube, then a 1.5 mm hole
        b = b.cut(along_x(cyl(0.75, 30), 0, 0, z)).cut(along_x(cyl(2.1, 30), 8, 0, z))
    return b


def build():
    u = Q.up
    out = {
        "21_collier_cote_piege": collar(1),
        "22_collier_arriere": collar(-1),
        "23_bloc_debit_venturi": u(flip(venturi())),
        "25_platine_orientable": bracket(),
        "26_boitier_camera": cam_box(),
        "27_couvercle_camera": cover(),
        "28_clip_silencieux_D50": silencer_clip(),
    }
    for n, d in LENS.items():
        out[f"24_bras_{n}"] = u(arm(d).rotate((0, 0, 0), (0, 1, 0), 90))
    return dict(sorted(out.items()))


def placed(lens="grand_angle_120", lift=0.0):
    """Monitoring parts in working position: (name, shape, colour)."""
    blue, org, gry, grn = (.15, .35, .6), (.9, .6, .2), (.3, .32, .36), (.45, .6, .3)
    res = [("collier_a", collar(1).translate((0, 0, COL_Z)), org),
           ("collier_b", collar(-1).translate((0, 0, COL_Z)), org),
           ("clip_piege", P.wall_clip().translate((COL_X, 0, COL_Z)), grn)]
    left = lambda w: w.rotate((0, 0, 0), (0, 0, 1), 180).translate((-COL_X, 0, COL_Z))
    res.append(("clip_silencieux", left(silencer_clip()), grn))
    for n, w, c in silencer():
        res.append((n, left(w.translate((SIL_CLIP["AXIS"], 0, SIL_LEDGE_T))), c))
    tr = lambda w: w.rotate((0, 0, 0), (0, 0, 1), 90).translate((TRAP_X, 0, TRAP_Z))
    soc = flip(Q.socket_screwed()).translate((0, 0, Q.BODY_L + R.HEX_AF / 2 - Q.BODY_R + R.HEX_T))
    res += [("tete", tr(F.head()), (.2, .55, .5)), ("cuve", tr(P.bowl()), (.7, .85, .95)),
            ("purge", tr(P.drain().translate((0, 0, P.Z_DRAIN))), gry),
            ("venturi", tr(venturi().translate((F.X_OUT, 0, P.PLATE_T))), blue),
            ("prise_s", tr(soc.translate((F.X_OUT, 0, P.PLATE_T + V_LEN))), (.8, .3, .25)),
            ("prise_e", tr(soc.translate((F.X_IN, 0, P.PLATE_T))), (.8, .3, .25))]
    for n, w in F.switch(lift):
        res.append((n, tr(w), (.6, .62, .66) if "joint" not in n else (.1, .1, .1)))
    d = LENS[lens]
    f = pivot_y(d)
    yaw = math.degrees(math.atan2(-f, -PIV_X))          # direction towards the tube axis
    res.append(("bras", arm(d).translate((ARM_X0, 0, COL_Z)), org))
    def aim(w):
        """Local z (viewing direction) to the tube axis, local y up, origin on the hinge."""
        w = w.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 180)
        return w.rotate((0, 0, 0), (0, 0, 1), yaw - 90).translate((PIV_X, f, COL_Z + TONGUE_Z))
    res.append(("platine", aim(flip(bracket()).translate((0, 0, PIV + 5))), gry))
    z0 = PIV + 5
    res.append(("couvercle", aim(cover().translate((0, -MOUNT_Y, z0))), gry))
    res.append(("boitier", aim(cam_box().rotate((0, 0, 0), (0, 1, 0), 180)
                .translate((0, -MOUNT_Y, z0 + 3 + BOX_D + FRONT))), (.12, .13, .15)))
    return res
