"""Fresh air after the soda lime: outlet block with its CO2 sensor, servo pinch valve, room sensor box.

Outlet block frame: axis z, seat on the lid z=0, fresh air port towards -x, sensor towards +y.
Pinch valve frame: servo shaft on the z axis, hose parallel to y, wall plane at x = -V_WALL.
All dimensions in millimetres. Every part is exported in its print orientation.
"""
import math
import cadquery as cq
import reacteur_co2 as R
import raccords_supports as Q

cyl = R.cyl


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def along(w, axis, p):
    """Turn a z-axis solid towards +x, -x, +y or -y, from point p."""
    rot = {"+x": ((0, 1, 0), 90), "-x": ((0, 1, 0), -90), "+y": ((1, 0, 0), -90), "-y": ((1, 0, 0), 90)}[axis]
    return w.rotate((0, 0, 0), *rot).translate(p)


# SCD41 board, measured: 13.65 x 21.85 mm, 7.9 mm thick with the sensor
SCD_W, SCD_L, SCD_T = 13.65, 21.85, 7.9
SCD_EDGE = 6.75          # sensor centre to the nearest short edge
SCD_PLAY = 0.45          # around the board, each side

# outlet block
B_L, B_R, B_BORE = 72.0, 16.5, 10.0
B_WIN_Z = 22.0           # sensor window, before the fresh air comes in
B_PORT_Z = 50.0
B_PORT_X = 24.0          # axis to the seat of the fresh air fitting
B_FLOOR = 9.0            # axis to the pocket floor
B_FACE = 23.5            # axis to the cover
B_BLEED = 1.5            # always open: some oxygen comes in even with the valve closed
P_Z = B_WIN_Z - SCD_EDGE + SCD_L / 2          # pocket centre
P_HW, P_HL = SCD_W / 2 + SCD_PLAY, SCD_L / 2 + SCD_PLAY
C_HW, C_HL = 15.0, 17.5  # cover half sizes
C_HOLES = [(sx * 11.3, sz * 13.5) for sx in (1, -1) for sz in (1, -1)]

# SG90 servo
SV_L, SV_W, SV_H = 22.8, 12.2, 22.7           # case
SV_TAB_L, SV_TAB_T, SV_TAB_Z = 32.4, 2.5, 15.9
SV_HOLES = 27.3                               # measured
SV_OFF = 5.3                                  # shaft to the middle of the case
SPLINE_D, SPLINE_H = 4.7, 3.2                 # press fit, then the small screw of the servo

# pinch valve, silicone hose 9/12
HOSE_OD, HOSE_WALL = 12.0, 1.5
V_ANVIL = 20.0                                # shaft to the wall behind the hose
CAM_R0, CAM_R1, CAM_TRAVEL = 7.5, 17.0, 160.0
CAM_Z, CAM_H = 8.8, 10.0
V_PLATE = SV_H - SV_TAB_Z - SV_TAB_T          # the case ends up flush with the plate
V_WALL = 24.0
HOSE_X, HOSE_Z = V_ANVIL - HOSE_OD / 2 - 0.1, CAM_Z + CAM_H / 2


def outlet_block():
    turn = lambda w: w.rotate((0, 0, 0), (0, 0, 1), 90)                    # thread start, as on the lid
    b = turn(R.head()).union(cyl(B_R, B_L))
    b = b.union(box(-C_HW, C_HW, 0, B_FACE, P_Z - C_HL, B_L))              # sensor side
    b = b.union(box(-B_PORT_X, 0, -18, 18, B_PORT_Z - 18, B_L))            # fresh air side
    b = b.cut(cyl(4.25, 60, -20)).cut(cyl(B_BORE / 2, B_L - 8 - 14, 6)).cut(cyl(8.4, 14, B_L - 16))
    b = b.cut(turn(R.port_cutter(13.1)).translate((0, 0, B_L)))
    b = b.cut(along(R.port_cutter(13.1), "-x", (-B_PORT_X, 0, B_PORT_Z)))
    b = b.cut(along(cyl(4.25, B_PORT_X), "+x", (-B_PORT_X, 0, B_PORT_Z)))
    # sensor pocket, window, seat of the PTFE membrane
    b = b.cut(box(-P_HW, P_HW, B_FLOOR, 60, P_Z - P_HL, P_Z + P_HL))
    b = b.cut(along(cyl(4.5, B_FLOOR + 1), "+y", (0, 0, B_WIN_Z)))
    b = b.cut(along(cyl(7.0, 1.6), "+y", (0, B_FLOOR - 0.6, B_WIN_Z)))
    for x, z in C_HOLES:
        b = b.cut(along(cyl(1.3, 11), "+y", (x, B_FACE - 10, P_Z + z)))
    return b.cut(along(cyl(B_BLEED / 2, 40), "-y", (0, 0, B_PORT_Z)))


def outlet_cover(blind=False):
    """Outer face on z=0. A 1 mm silicone sheet seals it; the plug presses the board through foam."""
    c = box(-C_HW, C_HW, -C_HL, C_HL, 0, 3).edges("|Z").fillet(2)
    for x, z in C_HOLES:
        c = c.cut(cyl(1.7, 9, -1).translate((x, z, 0)))
    if blind:
        return c
    c = c.union(box(-P_HW + 0.5, P_HW - 0.5, -P_HL + 0.5, -P_HL + 5.5, 2, 6))
    return c.cut(cyl(2.4, 9, -1).translate((0, P_HL - 4, 0)))               # cable, sealed with silicone


def cam_radius(deg):
    d = deg % 360
    if d <= CAM_TRAVEL:
        return CAM_R0 + (CAM_R1 - CAM_R0) * d / CAM_TRAVEL
    if d <= CAM_TRAVEL + 25:
        return CAM_R1
    if d <= CAM_TRAVEL + 100:
        return CAM_R1 + (CAM_R0 - CAM_R1) * (d - CAM_TRAVEL - 25) / 75
    return CAM_R0


def cam_gap(turn):
    """Room left for the hose when the servo has turned by `turn` degrees from fully open."""
    return V_ANVIL - max(cam_radius(a) * math.cos(math.radians(a - turn)) for a in range(360))


def cam():
    """Flat side (servo side) up in use; printed with the screw head recess on the bed."""
    pts = [(cam_radius(a) * math.cos(math.radians(a)), cam_radius(a) * math.sin(math.radians(a))) for a in range(0, 360, 4)]
    c = cq.Workplane("XY").polyline(pts).close().extrude(CAM_H)
    c = c.cut(cyl(SPLINE_D / 2, SPLINE_H + 0.8, 0)).cut(cyl(1.3, 40, -5))
    return c.cut(cyl(3.0, 20, SPLINE_H + 0.8 + 1.8))


def valve_body():
    """Plate on z=0, everything rises from it. The flange at x=-V_WALL goes to the wall."""
    b = box(-V_WALL, V_ANVIL + 5, -28, 28, 0, V_PLATE).union(box(-V_WALL, -10, -41, 41, 0, V_PLATE))
    b = b.union(box(-V_WALL, -V_WALL + 5, -41, 41, 0, 26))
    b = b.union(box(V_ANVIL, V_ANVIL + 5, -28, 28, 0, HOSE_Z + 9))
    for s in (1, -1):
        y0, y1 = sorted((s * 23, s * 28))
        b = b.union(box(4, V_ANVIL + 1, y0, y1, 0, HOSE_Z + 9))
    b = b.cut(cq.Workplane("XZ").center(HOSE_X, HOSE_Z).circle(HOSE_OD / 2 + 0.25).extrude(60, both=True)
              .intersect(box(-60, V_ANVIL, -60, 60, 0, 60)))
    y0 = -SV_OFF
    b = b.cut(box(-SV_W / 2 - 0.2, SV_W / 2 + 0.2, y0 - SV_L / 2 - 0.2, y0 + SV_L / 2 + 0.2, -1, V_PLATE + 1))
    for s in (1, -1):
        b = b.cut(cyl(0.9, 20, -5).translate((0, y0 + s * SV_HOLES / 2, 0)))
        b = b.cut(along(cyl(2.4, 20), "+x", (-V_WALL - 2, s * 35, 15)))
    return b


def servo():
    """SG90, tabs against the underside of the plate."""
    z0 = -SV_TAB_Z - SV_TAB_T
    y0 = -SV_OFF
    s = box(-SV_W / 2, SV_W / 2, y0 - SV_L / 2, y0 + SV_L / 2, z0, z0 + SV_H)
    t = box(-SV_W / 2, SV_W / 2, y0 - SV_TAB_L / 2, y0 + SV_TAB_L / 2, -SV_TAB_T, 0)
    for k in (1, -1):
        t = t.cut(cyl(1, 9, -5).translate((0, y0 + k * SV_HOLES / 2, 0)))
    zt = z0 + SV_H
    return s.union(t).union(cyl(5.9, 4, zt)).union(cyl(2.7, 4, zt).translate((0, -6.2, 0))).union(cyl(2.3, 4 + SPLINE_H, zt))


# room sensor box
RB_W, RB_L, RB_D, RB_T = 15.2, 36.0, 11.5, 1.8


def room_base():
    w, l, t = RB_W / 2 + RB_T, RB_L / 2 + RB_T, RB_T
    b = box(-w, w, -l, l, 0, 2 + RB_D).edges("|Z").fillet(2.5)
    b = b.cut(box(-RB_W / 2, RB_W / 2, -RB_L / 2, RB_L / 2, 2, 40))
    top = RB_L / 2
    b = b.union(box(-RB_W / 2 - .5, RB_W / 2 + .5, top - SCD_L - 2.1, top - SCD_L - 0.6, 1, 4.6)
                .cut(box(-4.5, 4.5, -60, 60, 2, 40)))                     # stop under the board, wires in between
    b = b.cut(box(-2.2, 2.2, -l - 1, -RB_L / 2 + 1, 2 + RB_D - 4.4, 40))   # cable
    for y in (RB_L / 2 - 6, -RB_L / 2 + 6):
        b = b.cut(cyl(1.8, 9, -1).translate((0, y, 0)))
    for s in (1, -1):                                                     # air slits, sensor end
        for z in (5.5, 9.0):
            b = b.cut(box(s * w - 3, s * w + 3, top - 13, top - 2, z, z + 1.8))
    return b


def room_cover():
    """Outer face on z=0; the lip slides into the base."""
    w, l = RB_W / 2 + RB_T, RB_L / 2 + RB_T
    c = box(-w, w, -l, l, 0, 2).edges("|Z").fillet(2.5)
    o, i = (RB_W / 2 - .15, RB_L / 2 - .15), (RB_W / 2 - 1.35, RB_L / 2 - 1.35)
    lip = box(-o[0], o[0], -o[1], o[1], 1, 4).cut(box(-i[0], i[0], -i[1], i[1], 0, 9)).cut(box(-3, 3, -40, -10, 2, 9))
    c = c.union(lip)
    for k in range(4):
        c = c.cut(box(-5, 5, RB_L / 2 - 4 - 3.2 * k, RB_L / 2 - 2.2 - 3.2 * k, -1, 3))
    return c


def scd41():
    """Board flat on z=0, sensor up, sensor end towards +y; origin under the sensor."""
    y1 = SCD_EDGE
    b = box(-SCD_W / 2, SCD_W / 2, y1 - SCD_L, y1, 0, 1.4)
    return b, box(-5.05, 5.05, -5.05, 5.05, 1.4, 1.9).union(box(-4.2, 4.2, -4.2, 4.2, 1.9, SCD_T))


def build():
    u = Q.up
    flip = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 180)
    return {
        "29_bloc_sortie_air_neuf": u(flip(outlet_block())),
        "30_couvercle_capteur": outlet_cover(),
        "30b_couvercle_sans_capteur": outlet_cover(True),
        "31_pince_corps_SG90": valve_body(),
        "32_pince_came": u(flip(cam())),
        "33_boitier_piece": room_base(),
        "34_boitier_piece_couvercle": room_cover(),
    }


VALVE_POS = (-196.0, 250.0)      # centre of the pinch valve on the wall: x, height above the bracket


def placed(z_top, turn=60.0):
    """Parts in working position. z_top: upper face of the lid."""
    blue, org, gry, grn = (.15, .35, .6), (.9, .6, .2), (.3, .32, .36), (.45, .6, .3)
    pcb, can = (.10, .20, .50), (.80, .78, .72)
    res = [("bloc", outlet_block().translate((0, 0, z_top)), blue)]
    front = lambda w: w.rotate((0, 0, 0), (1, 0, 0), 90)                   # z -> -y, y -> z
    res.append(("bloc_couvercle", front(outlet_cover()).translate((0, B_FACE + 4, z_top + P_Z)), gry))
    board, sensor = scd41()
    for n, w, c in (("scd_carte", board, pcb), ("scd_capteur", sensor, can)):
        w = w.rotate((0, 0, 0), (0, 0, 1), 180)                            # sensor end down
        res.append((n, front(w).translate((0, B_FLOOR + SCD_T, z_top + B_WIN_Z)), c))
    res.append(("embout_air", along(R.barb(*R.BARB_HOSE_OD12), "-x", (-B_PORT_X, 0, z_top + B_PORT_Z)), (.8, .3, .25)))
    # valve: hose vertical, flange on the wall (y = -AXIS), plate towards the reactor
    x, z = VALVE_POS
    def wall(w):
        w = w.rotate((0, 0, 0), (0, 0, 1), 90).rotate((0, 0, 0), (0, 1, 0), -90)   # x -> y, y -> z.. , z -> -x
        return w.translate((x, -Q.AXIS + V_WALL, z))
    res.append(("pince", wall(valve_body()), org))
    res.append(("servo", wall(servo()), (.12, .28, .75)))
    res.append(("came", wall(cam().rotate((0, 0, 0), (0, 0, 1), -turn).translate((0, 0, CAM_Z))), (.8, .3, .25)))
    return res
