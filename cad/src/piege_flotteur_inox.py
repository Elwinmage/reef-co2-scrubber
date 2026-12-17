"""Water trap head built around a purchased stainless float switch (M10 x 1.5, 75 mm).

The float carries an O-ring resting on its middle ridge: when water rises, the switch
reports it and the O-ring closes the outlet seat.

PROVISIONAL: the switch dimensions below were read on a seller's picture. The upper stop of
the float is a sealed ring, so the seat must close between the height where the contact
changes and that stop. Measure the real switch, edit the values, then print.
Frame: bowl rim / head sealing plane is z=0, bowl goes towards -z. Millimetres.
"""
import math
import cadquery as cq
import reacteur_co2 as R
import raccords_supports as Q
import piege_eau as P

rev, cyl, flip = P.rev, R.cyl, P.flip

# purchased switch, read from the seller's drawing: measure yours before printing
SW_L = 75.0              # tip to sealing face
SW_TIP = 4.3             # tip to float bottom at rest
FLOAT_D = 27.0           # body diameter above the ridge (ridge about 28)
FLOAT_H = 28.0
TRAVEL = 8.5             # float travel up to the upper stop ring
STEM_D = 8.0

BIG_OR = 3.0             # O-ring 27 x 3 on the float ridge
SMALL_OR = 1.5           # O-ring 8 x 1.5 on the stem, under the stop ring

X_SW, X_OUT, X_IN = -4.0, -32.0, 34.0
POST_Z = -13.5           # end of the threaded post
TUBE_RI, TUBE_RO = 17.0, 20.0
SEAT_R = 15.25
LIFT = TRAVEL - SMALL_OR
RIDGE_Z = POST_Z - SW_L + SW_TIP + FLOAT_H / 2          # ridge at rest
_r = BIG_OR / 2
OR_DZ = 0.2 + _r                                        # ring centre above the ridge
SEAT_Z = RIDGE_Z + LIFT + OR_DZ + (FLOAT_D / 2 + _r - SEAT_R) + _r * math.sqrt(2)


def at(w, x):
    return w.translate((x, 0, 0))


def head():
    PT, SL = P.PLATE_T, P.SKIRT_L
    h = cyl(P.HEAD_R, PT + SL, -SL)
    h = h.cut(P.thread(length=SL, clear=0.35, over=0.0, **P.BIG)).cut(
        rev([(0, -SL - 1), (P.BIG["major"] + 1.5, -SL - 1), (P.BIG["major"] - 1.5, -SL + 2), (0, -SL + 2)]))
    # inlet: short boss, ending above the foam disc
    h = h.union(at(cyl(14, 23, -22), X_IN))
    h = h.cut(at(rev([(0, -5), (10, -5), (10, -7), (8, -9), (8, -30), (0, -30)]), X_IN))
    # suction chamber: seat tube around the switch, side duct to the outlet port
    low = SEAT_Z - 2.25
    out = at(cyl(TUBE_RO, 1 - low, low), X_SW).union(at(cyl(14, 20, -19), X_OUT))
    out = out.union(cq.Workplane("XY").box(X_SW - X_OUT, 20, 20, centered=(False, True, False))
                    .translate((X_OUT, 0, -19)))
    out = out.union(at(rev([(17.5, -34), (20, -34), (24, -38), (24, -40), (17.5, -40)]), X_SW))
    k = TUBE_RI - SEAT_R
    out = out.cut(at(rev([(0, 0), (TUBE_RI, 0), (TUBE_RI, SEAT_Z + k), (SEAT_R, SEAT_Z),
                          (SEAT_R + 2.5, SEAT_Z - 2.5), (0, SEAT_Z - 2.5)]), X_SW))
    out = out.cut(at(cyl(8.6, 14, -16), X_OUT))
    out = out.cut(cq.Workplane("XY").box(X_SW - X_OUT, 14, 9.5, centered=(False, True, False))
                  .translate((X_OUT, 0, -16)))
    h = h.union(out)
    # threaded post for the switch, cable bore to the dry side
    post = cyl(9.5, 1 - POST_Z, POST_Z)
    h = h.union(at(post, X_SW))
    t = P.thread(5.0, 1.5, 0.92, 0.6, 14.0, clear=0.22, over=0.5)
    h = h.cut(at(t.translate((0, 0, POST_Z + 14.0)), X_SW))
    h = h.cut(at(cyl(4.2, 30, POST_Z + 10), X_SW))
    h = h.cut(at(rev([(0, POST_Z - 1), (6.3, POST_Z - 1), (4.3, POST_Z + 1), (0, POST_Z + 1)]), X_SW))
    # ports, main O-ring groove, grip, marking
    for x, d in ((X_IN, 13.4), (X_OUT, 13.1)):
        h = h.cut(at(R.port_cutter(d).translate((0, 0, PT)), x))
    h = h.cut(R.ring(P.SEAL_ID / 2 + P.SEAL_W, P.SEAL_ID / 2, P.SEAL_D + 1, -1))
    for k in range(24):
        h = h.cut(cyl(2.5, 60, -30).translate((P.HEAD_R + 1.2, 0, 0)).rotate((0, 0, 0), (0, 0, 1), 15 * k))
    for txt, x in (("ENTRÉE", 30), ("SORTIE", -30)):
        h = h.cut(cq.Workplane("XY").workplane(offset=PT).center(x, -29).text(txt, 7, -0.6))
    return h


def switch(lift=0.0):
    """Envelope of the switch with both O-rings: (name, shape)."""
    tip = POST_Z - SW_L
    stem = cyl(STEM_D / 2, SW_L, tip).union(
        cq.Workplane("XY").polygon(6, 17).extrude(5).translate((0, 0, POST_Z - 5)))
    stem = stem.union(cyl(4.0, 12, POST_Z))
    clip = R.ring(7, 4, 0.8, tip + SW_TIP + FLOAT_H + TRAVEL)
    z = tip + SW_TIP + lift
    flo = R.ring(FLOAT_D / 2, 4.7, FLOAT_H, z).union(R.ring(14, 13, 0.8, z + FLOAT_H / 2 - 0.4))
    tor = lambda rm, cs, zz: cq.Workplane("XZ").center(rm, zz).circle(cs / 2).revolve(360, (-rm, 0, 0), (-rm, 1, 0))
    big = tor(FLOAT_D / 2 + _r, BIG_OR, z + FLOAT_H / 2 + OR_DZ)
    small = tor(STEM_D / 2 + SMALL_OR / 2, SMALL_OR, tip + SW_TIP + FLOAT_H + TRAVEL - SMALL_OR / 2)
    return [(n, at(w, X_SW)) for n, w in
            (("tige", stem), ("circlip", clip), ("flotteur", flo), ("joint_27x3", big), ("joint_8x1.5", small))]


def build():
    return {"16c_piege_tete_flotteur_inox": Q.up(flip(head()))}
