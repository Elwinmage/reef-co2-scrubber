#!/usr/bin/env python3
"""Assembly and usage video, drawn from the CAD model and the real Lovelace card.

    pip install cadquery trimesh manifold3d vtk pillow playwright && playwright install chromium   (and ffmpeg)
    python tools/video/make_video.py --still 12.5 40     a few pictures, to check before the full render
    python tools/video/make_video.py                     docs/img/video-fr.webp and -en.webp, plus MP4 in --work

The values shown on the card are examples.
"""
import argparse
import json
import math
import pathlib
import pickle
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "cad/src"), str(ROOT / "tools"), str(ROOT / "test/card")]

W, H, FPS = 1280, 720, 30
WEBP_W, WEBP_FPS = 768, 12
LANGS = ("fr", "en")
BG = (0.90, 0.925, 0.94)
FONTS = ("/usr/share/fonts/opentype/inter/Inter-{}.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans{}.ttf")

# ------------------------------------------------------------------ texts
PARTS = [  # group, then (part, short name fr, en)
    ("reactor", [("01_base_collee", "Base", "Base"), ("04_grille_basse", "Grille basse", "Lower grid"),
                 ("05_grille_haute_poignee", "Grille haute", "Upper grid"), ("02_collerette_collee", "Collerette", "Collar"),
                 ("03_couvercle", "Couvercle", "Lid"), ("08_bouchon", "Bouchon", "Plug")]),
    ("connect", [("10_prise_vissee_reacteur", "Prise vissée ×4", "Screwed socket ×4"), ("11_prise_tuyau_ecumeur", "Prise tuyau ×2", "Hose socket ×2"),
                 ("12_fiche_tuyau_9_12", "Fiche ×6", "Plug ×6"), ("13_capuchon_etanche", "Capuchon ×2", "Cap ×2"),
                 ("07_embout_tuyau_ext12", "Embout d'air neuf", "Fresh air barb")]),
    ("wall", [("14_clip_mural_D150", "Clip mural ×2", "Wall clip ×2"), ("15_console_murale", "Console", "Bracket"),
              ("21_collier_cote_piege", "Collier, côté piège", "Collar, trap side"), ("22_collier_arriere", "Collier arrière", "Rear collar"),
              ("20_piege_clip_mural_D107", "Clip du piège", "Trap clip"), ("28_clip_silencieux_D50", "Clip silencieux", "Silencer clip")]),
    ("trap", [("16c_piege_tete_flotteur_inox", "Tête", "Head"), ("switch", "Flotteur inox (acheté)", "Float switch (bought)"),
              ("17_piege_cuve", "Cuve", "Bowl"), ("19_piege_vis_de_purge", "Vis de purge", "Drain screw"),
              ("23_bloc_debit_venturi", "Bloc débit", "Flow block")]),
    ("air", [("29_bloc_sortie_air_neuf", "Bloc de sortie", "Outlet block"), ("30_couvercle_capteur", "Couvercle du capteur", "Sensor cover"),
             ("31_pince_corps_SG90", "Pince", "Pinch valve"), ("servo", "Servo SG90 (acheté)", "SG90 servo (bought)"), ("32_pince_came", "Came", "Cam"),
             ("33_boitier_piece", "Boîtier de pièce", "Room box"), ("34_boitier_piece_couvercle", "Son couvercle", "Its cover")]),
    ("rings", [("joint_155", "155 × 4 : couvercle", "155 × 4: lid"), ("joint_105", "105 × 3 : piège à eau", "105 × 3: water trap"),
               ("joint_27", "27 × 3 : flotteur", "27 × 3: float"), ("joint_22", "22 × 2,5 : sous chaque pièce vissée ×8", "22 × 2.5: under each screwed part ×8"),
               ("joint_10", "10 × 2,5 : raccords et purge ×18", "10 × 2.5: connectors and drain ×18"), ("joint_8", "8 × 1,5 : tige du flotteur", "8 × 1.5: float stem")]),
    ("watch", [("24_bras_grand_angle_120", "Bras", "Arm"), ("25_platine_orientable", "Platine", "Hinge plate"),
               ("26_boitier_camera", "Boîtier caméra", "Camera box"), ("27_couvercle_camera", "Couvercle", "Cover")]),
]
TXT = {
    "title": ("Réacteur à chaux sodée en circuit fermé", "Recirculating soda lime CO2 scrubber"),
    "reactor": ("Pièces 1/7 : le réacteur", "Parts 1/7: the reactor"),
    "connect": ("Pièces 2/7 : les raccords rapides", "Parts 2/7: the quick connectors"),
    "wall": ("Pièces 3/7 : les fixations", "Parts 3/7: the mounts"),
    "trap": ("Pièces 4/7 : le piège à eau et le débit", "Parts 4/7: the water trap and the flow block"),
    "watch": ("Pièces 7/7 : la caméra (option)", "Parts 7/7: the camera (option)"),
    "rings": ("Pièces 6/7 : les joints toriques", "Parts 6/7: the O-rings"),
    "aj": ("Joint torique 155 × 4 entre la collerette et le couvercle", "155 × 4 O-ring between the collar and the lid"),
    "air": ("Pièces 5/7 : l'air neuf et le CO₂ (options)", "Parts 5/7: fresh air and CO₂ (options)"),
    "a1": ("Base et collerette collées sur le tube", "Base and collar glued on the tube"),
    "a2": ("Chaux sodée, grille haute, couvercle vissé", "Soda lime, upper grid, screwed lid"),
    "a3": ("Console et clips au mur, puis le réacteur se clipse", "Bracket and clips on the wall, then the reactor snaps in"),
    "a4": ("Le collier se pose sur la base et porte le clip du piège", "The collar sits on the base and holds the trap clip"),
    "a4b": ("En face, un clip tient le silencieux de l'écumeur (air neuf)", "Opposite, a clip holds the skimmer silencer (fresh air)"),
    "a5": ("Piège à eau : flotteur, cuve, vis de purge", "Water trap: float, bowl, drain screw"),
    "a6": ("Bloc débit, puis la caméra en option", "Flow block, then the optional camera"),
    "a7": ("Raccords rapides, puis les tuyaux", "Quick connectors, then the hoses"),
    "a8": ("Bloc de sortie : l'air neuf arrive ici, capteur de CO₂ en option", "Outlet block: fresh air comes in here, optional CO₂ sensor"),
    "a9": ("Option : une pince à servo règle l'air neuf", "Option: a servo pinch valve sets the fresh air"),
    "p1": ("Le pH monte : la vanne laisse entrer de l'air neuf", "The pH rises: the valve lets fresh air in"),
    "p2": ("Le pH redescend : elle se referme", "The pH comes down: it closes again"),
    "ph0": ("pH 8,28", "pH 8.28"), "ph1": ("pH 8,33", "pH 8.33"), "ph2": ("pH 8,37", "pH 8.37"),
    "ak": ("Raccord rapide en coupe : deux joints toriques 10 × 2,5 sur la fiche", "Quick connector, cut open: two 10 × 2.5 O-rings on the plug"),
    "turn": ("Vue à 360°", "360° view"),
    "loop": ("L'air de l'écumeur tourne en boucle dans la chaux", "The skimmer air loops through the soda lime"),
    "w1": ("Alerte 1 : le piège à eau se remplit", "Alert 1: the water trap fills up"),
    "w2": ("Le flotteur prévient, puis ferme la sortie", "The float warns, then closes the outlet"),
    "w3": ("On ouvre la purge, l'air repart", "Open the drain, the air flows again"),
    "f1": ("Alerte 2 : un tuyau se pince, le débit chute", "Alert 2: a hose gets bent, the flow drops"),
    "f2": ("Tuyau dégagé, le débit revient", "Hose freed, the flow is back"),
    "l1": ("Alerte 3 : la caméra suit la couleur de la chaux", "Alert 3: the camera follows the colour of the lime"),
    "l2": ("Chaux remplacée, le compteur repart à 0 %", "Lime replaced, the counter is back to 0 %"),
    "end": ("Plans, firmwares et guide : github.com/Elwinmage/reef-co2-scrubber", "Plans, firmwares and guide: github.com/Elwinmage/reef-co2-scrubber"),
    "skimmer": ("Écumeur", "Skimmer"),
    "fresh": ("Air neuf", "Fresh air"),
    "example": ("Valeurs d'exemple", "Example values"),
}
NOTES = {  # same words as the blueprint in homeassistant/
    "trap": (("Piège à eau à vider", "Arrête l'écumeur, puis ouvre la purge."), ("Water trap to be emptied", "Stop the skimmer, then open the drain.")),
    "flow": (("Débit d'air insuffisant", "120 L/h : vérifie les tuyaux, le piège et l'écumeur."), ("Air flow too low", "120 L/h: check the hoses, the trap and the skimmer.")),
    "lime": (("Chaux sodée à remplacer", "Usée à 82 %."), ("Soda lime to be replaced", "82 % used.")),
}

# ------------------------------------------------------------------ timeline (seconds)
SCENES = [("title", 3.0), ("parts", 25.0), ("build", 50.5), ("turn", 9.0), ("loop", 5.5), ("water", 12.5), ("flow", 9.5), ("lime", 13.0), ("ph", 10.0), ("end", 3.0)]
START, _t = {}, 0.0
for _n, _d in SCENES:
    START[_n] = _t
    _t += _d
TOTAL = _t


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def ramp(t, a, b):
    return ease((t - a) / (b - a))


def keys(t, *pts):
    """Smooth interpolation through (time, value) points."""
    if t <= pts[0][0]:
        return np.asarray(pts[0][1], float)
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b:
            return np.asarray(va, float) + (np.asarray(vb, float) - np.asarray(va, float)) * ramp(t, a, b)
    return np.asarray(pts[-1][1], float)


# ------------------------------------------------------------------ meshes (cached: the CAD takes a minute)
def tess(w, tol=0.08, ang=0.2):
    v, t = w.val().tessellate(tol, ang)
    return np.array([p.toTuple() for p in v], np.float32), np.array(t, np.int64)


def cut_half(w, up):
    """Keep the half with y >= 0 of a shape in the trap frame, then place it."""
    import trimesh
    v, t = tess(w, 0.03, 0.15)
    m = trimesh.Trimesh(v, t)
    m.merge_vertices()
    box = trimesh.creation.box(extents=[400, 200, 900])
    box.apply_translation([0, 100, 0])
    m = trimesh.boolean.intersection([m, box], engine="manifold")
    v = np.asarray(m.vertices)
    return np.column_stack([-v[:, 1] + up[0], v[:, 0] + up[1], v[:, 2] + up[2]]).astype(np.float32), np.asarray(m.faces)


def load_meshes(work):
    cache = work / "meshes.pkl"
    newest = max(p.stat().st_mtime for p in [pathlib.Path(__file__), *(ROOT / "cad/src").glob("*.py")])
    if cache.exists() and cache.stat().st_mtime > newest:
        return pickle.loads(cache.read_bytes())
    import cadquery as cq
    import build as B
    F, P, Q, R, S = B.F, B.P, B.Q, B.R, B.S
    out = {"asm": {}, "parts": {}, "cut": {}}
    for n, w, c in B.assembly_items():
        out["asm"][n] = (*tess(w), c)
    trap = (S.TRAP_X, 0, S.TRAP_Z)
    tr = lambda w: w.rotate((0, 0, 0), (0, 0, 1), 90).translate(trap)
    zf = Q.BODY_L + R.HEX_AF / 2 - Q.BODY_R + R.HEX_T
    plg = Q.plug().rotate((0, 0, 0), (0, 0, 1), Q.TURN).translate((0, 0, -1.2)).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zf))
    grey = (.35, .35, .38)
    out["asm"]["fiche_s"] = (*tess(tr(plg.translate((F.X_OUT, 0, P.PLATE_T + S.V_LEN)))), grey)
    out["asm"]["fiche_e"] = (*tess(tr(plg.translate((F.X_IN, 0, P.PLATE_T)))), grey)
    foam = R.ring(49.5, 20.5, 10, -36).cut(R.cyl(24.3, 60, -60).translate((F.X_SW, 0, 0)))
    out["asm"]["mousse"] = (*tess(tr(foam)), (.30, .31, .36))
    # O-rings, each one in the groove of the part that carries it
    ring = lambda d, cs, z=0.0: cq.Workplane(obj=cq.Solid.makeTorus((d + cs) / 2, cs / 2)).translate((0, 0, z))
    face = ring(R.FO_ID, 2.5, R.FO_D - 1.25)
    port = lambda ang: (face.rotate((0, 0, 0), (0, 1, 0), 90).translate((R.PORT_FACE, 0, R.PORT_Z)).rotate((0, 0, 0), (0, 0, 1), ang + 90))
    pair = ring(Q.OR_FLOOR, 2.5, Q.OR_Z[0] + 1.7).union(ring(Q.OR_FLOOR, 2.5, Q.OR_Z[1] + 1.7))
    pair = pair.translate((0, 0, -1.2)).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zf))
    zt = B.Z_TOP
    seal = ring(P.SEAL_ID, 3, P.SEAL_D - 1.5)
    drain = ring(P.V_FLOOR, 2.5, 23.5).union(ring(P.V_FLOOR, 2.5, 42.0))
    rings = {"joint_155": ring(R.GROOVE_ID, 4, zt - R.LID_T + R.GROOVE_D - 2), "j_bloc": face.translate((0, 0, zt)),
             "j_prise_h": face.translate((0, 0, zt + B.A.B_L)), "j_embout": B.A.along(face, "-x", (-B.A.B_PORT_X, 0, zt + B.A.B_PORT_Z)),
             "j_prise_0": port(R.PORT_ANGLES[0]), "j_bouchon": port(R.PORT_ANGLES[1]), "j_fiche_h": pair.translate((0, 0, zt + B.A.B_L)),
             "j_fiche_0": pair.rotate((0, 0, 0), (0, 1, 0), 90).translate((R.PORT_FACE, 0, R.PORT_Z)).rotate((0, 0, 0), (0, 0, 1), R.PORT_ANGLES[0] + 90),
             "j_venturi": tr(face.translate((F.X_OUT, 0, P.PLATE_T))), "j_prise_s": tr(face.translate((F.X_OUT, 0, P.PLATE_T + S.V_LEN))),
             "j_prise_e": tr(face.translate((F.X_IN, 0, P.PLATE_T))), "j_fiche_s": tr(pair.translate((F.X_OUT, 0, P.PLATE_T + S.V_LEN))),
             "j_fiche_e": tr(pair.translate((F.X_IN, 0, P.PLATE_T))), "joint_105": tr(seal), "j_purge": tr(drain.translate((0, 0, P.Z_DRAIN)))}
    black = (.09, .09, .10)
    # the upper connector cut open: only the half behind the section is kept
    import trimesh
    out["conn"] = {}
    slab = trimesh.creation.box(extents=[400, 200, 2000])
    slab.apply_translation([0, -100, 0])
    soc = Q.socket_screwed().rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, zf))
    for n, w, c in (("prise", soc, (.8, .3, .25)), ("fiche", plg, (.55, .57, .62)), ("joints", pair, black), ("joint_22", face, black)):
        m = trimesh.Trimesh(*tess(w.translate((0, 0, zt + B.A.B_L)), .03, .15))
        m.merge_vertices()
        m = trimesh.boolean.intersection([m, slab], engine="manifold")
        out["conn"][n] = (np.asarray(m.vertices, np.float32), np.asarray(m.faces), c)
    out["conn_z"] = float(zt + B.A.B_L)
    for n, w in rings.items():
        out["asm"][n] = (*tess(w), black)
    # bolts of the lid
    zc = out["asm"]["reacteur_couvercle"][0][:, 2].max()
    nuts = cq.Workplane("XY")
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        p = (90 * math.cos(a), 90 * math.sin(a), zc)
        nuts = nuts.union(R.cyl(2.5, 9).translate(p)).union(cq.Workplane("XY").box(16, 3.5, 7, centered=(True, True, False)).rotate((0, 0, 0), (0, 0, 1), 40 * k).translate(p)).union(R.cyl(5, 5).translate(p))
    out["asm"]["ecrous"] = (*tess(nuts), (.75, .77, .8))
    # camera board, in the frame of the box
    f = S.pivot_y(S.LENS["grand_angle_120"])
    yaw = math.degrees(math.atan2(-f, -S.PIV_X))
    X, Y = S.PCB_X, S.CAM_Y
    b = lambda x0, x1, y0, y1, z0, z1: S.box(x0, x1, y0, y1, z0, z1)
    z = S.FRONT
    boards = {"carte": (b(X - 14, X + 14, S.PCB_TOP - 50.9, S.PCB_TOP, z + 10.3, z + 11.9), (.08, .09, .1)),
              "module": (b(X - 8.8, X + 8.8, Y - 8, Y + 8, z + 6.1, z + 10.3), (.7, .72, .74)),
              "objectif": (b(X - 4, X + 4, Y - 4, Y + 4, z + .2, z + 6), (.15, .15, .17))}
    for n, (w, c) in boards.items():
        w = w.rotate((0, 0, 0), (0, 1, 0), 180).translate((0, -S.MOUNT_Y, S.PIV + 5 + 3 + S.BOX_D + S.FRONT))
        w = w.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 180)
        out["asm"][n] = (*tess(w.rotate((0, 0, 0), (0, 0, 1), yaw - 90).translate((S.PIV_X, f, S.COL_Z + S.TONGUE_Z))), c)
    for n, w in (("tete", F.head()), ("cuve", P.bowl()), ("mousse", foam), ("venturi", S.venturi().translate((F.X_OUT, 0, P.PLATE_T))), ("joint_105", seal)):
        out["cut"][n] = (*cut_half(w, trap), out["asm"][n][2])
    allp = B.parts()
    sw = None
    for n, w in F.switch():
        sw = w if sw is None else sw.union(w)
    for n, d, cs in (("155", 155, 4), ("105", 105, 3), ("27", 27, 3), ("22", 22, 2.5), ("10", 10, 2.5), ("8", 8, 1.5)):
        allp["joint_" + n] = ring(d, cs)
    allp["servo"] = B.A.servo()
    allp["switch"] = sw.translate((-F.X_SW, 0, 90))
    cols = {"reactor": (.16, .37, .62), "connect": (.8, .32, .26), "wall": (.45, .6, .3), "trap": (.2, .55, .5), "air": (.16, .37, .62), "rings": black, "watch": (.32, .36, .42)}
    for g, lst in PARTS:
        for n, *_ in lst:
            v, t = tess(allp[n])
            c = (v.max(0) + v.min(0)) / 2
            v = v - np.array([c[0], c[1], v[:, 2].min()], np.float32)
            out["parts"][n] = (v, t, (.72, .75, .78) if n == "switch" else (.12, .28, .75) if n == "servo" else (.8, .32, .26) if n.startswith("32") else (.9, .58, .18) if n.startswith(("24", "04", "05", "21", "22", "31")) else cols[g])
    out["meta"] = {"lift": F.LIFT, "trap": trap, "cam": (*B.A.VALVE_POS, -Q.AXIS + B.A.V_WALL), "travel": B.A.CAM_TRAVEL}
    cache.write_bytes(pickle.dumps(out))
    return out


# ------------------------------------------------------------------ pictures of the real card
def card_states():
    s = {}
    def prof(u):
        n = round(32 * u / 100)
        return ("0" * (32 - n) + "9" * n) if n < 2 else "0" * (32 - n - 1) + "36" + "9" * (n - 1)
    def add(key, usage, flow, days, trap=False, low=False, spent=False):
        s[key] = dict(usage=usage, flow=flow, days=days, trap=trap, low=low, spent=spent, profile=prof(usage)[:32].rjust(32, "0"))
    add("ok", 42, 640, 26)
    add("trap1", 42, 640, 26, trap=True)
    add("trap0", 42, 0, 26, trap=True)
    for q in (480, 300, 160):
        add(f"f{q}", 42, q, 26)
    add("flow", 42, 120, 26, low=True)
    for u, d in ((50, 19), (58, 14), (66, 10), (74, 7)):
        add(f"u{u}", u, 640, d)
    add("lime", 82, 640, 4, spent=True)
    add("new", 0, 640, None)
    for v in (0, 15, 30, 50, 70):
        add(f"v{v}", 4, 640 - 2 * v, 52)
    return s


def with_options(st, valve):
    """The card of a device with its CO2 sensors and its valve."""
    return st | {"sensor.scrubber_co2_outlet": 58, "sensor.scrubber_co2_room": 830, "sensor.scrubber_co2_passing": 7,
                 "sensor.scrubber_fresh_air_valve": valve, "switch.scrubber_automatic_valve": "on"}


def shoot_cards(work):
    stamp = work / "cards.txt"
    key = str((ROOT / "lovelace/co2-scrubber-card.js").stat().st_mtime) + json.dumps(NOTES) + "v6"
    if stamp.exists() and stamp.read_text() == key:
        return
    from playwright.sync_api import sync_playwright
    from test_card import PAGE, SETUP, states
    scale = 1.15
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for lang in LANGS:
            g = b.new_page(viewport={"width": 354, "height": 900}, device_scale_factor=scale)
            g.set_content(PAGE)
            g.add_script_tag(path=str(ROOT / "lovelace/co2-scrubber-card.js"))
            for k, v in card_states().items():
                st = states() | {"sensor.scrubber_lime_usage": v["usage"], "sensor.scrubber_air_flow": v["flow"],
                                 "sensor.scrubber_lime_days_left": "unknown" if v["days"] is None else v["days"], "sensor.scrubber_lime_profile": v["profile"],
                                 "binary_sensor.scrubber_trap_full": "on" if v["trap"] else "off", "binary_sensor.scrubber_air_flow_low": "on" if v["low"] else "off",
                                 "binary_sensor.scrubber_lime_spent": "on" if v["spent"] else "off"}
                if k[0] == "v":
                    st = with_options(st, int(k[1:]))
                g.evaluate(SETUP, [st, "", lang, "", {"device": "d1", "show_photo": False}])
                g.wait_for_timeout(120)
                g.locator("co2-scrubber-card").screenshot(path=str(work / f"card_{k}_{lang}.png"))
            for k, v in NOTES.items():
                title, text = v[LANGS.index(lang)]
                g.set_content(f"""<body style="margin:0;background:transparent;font:16px Inter,system-ui"><div id=n style="width:330px;box-sizing:border-box;background:#17242b;color:#fff;border-radius:14px;padding:14px 16px;display:flex;gap:12px">
                  <div style="flex:none;width:38px;height:38px;border-radius:9px;background:#18bcf2;display:grid;place-items:center"><svg width=24 height=24 viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width=2 stroke-linecap=round stroke-linejoin=round><path d="M6 17V11a6 6 0 0 1 12 0v6l2 2H4zM10 21h4"/></svg></div>
                  <div><div style="font-size:12px;opacity:.75">Home Assistant</div><b>{title}</b><div style="font-size:14.5px;line-height:1.35;margin-top:2px">{text}</div></div></div>""")
                g.locator("#n").screenshot(path=str(work / f"note_{k}_{lang}.png"), omit_background=True)
                g.set_content(PAGE)
                g.add_script_tag(path=str(ROOT / "lovelace/co2-scrubber-card.js"))
        b.close()
    stamp.write_text(key)


# ------------------------------------------------------------------ 2D
def font(size, bold=False):
    for pat, n in zip(FONTS, (("SemiBold" if bold else "Regular"), ("-Bold" if bold else ""))):
        p = pat.format(n)
        if pathlib.Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


class Overlay:
    def __init__(self, work, lang):
        self.i = LANGS.index(lang)
        self.lang = lang
        self.img, self.cap = {}, {}
        for k in card_states():
            self.img[k] = self._rounded(Image.open(work / f"card_{k}_{lang}.png").convert("RGB"), 15)
        for k in NOTES:
            self.img["n_" + k] = Image.open(work / f"note_{k}_{lang}.png").convert("RGBA")
        self.small = font(22)
        self.label = font(21, True)

    @staticmethod
    def _rounded(im, r):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
        im.putalpha(m)
        return im

    def caption(self, im, key, alpha, width=W, big=False):
        if alpha <= 0.01:
            return
        ck = (key, width, big)
        if ck not in self.cap:
            size = 40 if big else 31
            f = font(size, True)
            text = TXT[key][self.i]
            while f.getlength(text) > width - 90:
                size -= 1
                f = font(size, True)
            w = int(f.getlength(text)) + 56
            c = Image.new("RGBA", (w, size + 34), (0, 0, 0, 0))
            d = ImageDraw.Draw(c)
            d.rounded_rectangle((0, 0, w - 1, size + 33), 14, fill=(23, 36, 43, 235))
            d.text((28, (size + 34) / 2), text, font=f, fill="white", anchor="lm")
            self.cap[ck] = c
        self.paste(im, self.cap[ck], ((width - self.cap[ck].width) // 2, H - self.cap[ck].height - 26), alpha)

    @staticmethod
    def paste(im, pic, pos, alpha=1.0):
        if alpha <= 0.01:
            return
        m = pic.getchannel("A")
        if alpha < 0.995:
            m = m.point(lambda v: int(v * alpha))
        im.paste(pic, (int(pos[0]), int(pos[1])), m)


# ------------------------------------------------------------------ 3D
class Stage:
    def __init__(self, meshes):
        import vtk
        self.vtk = vtk
        self.m = meshes
        self.ren = vtk.vtkRenderer()
        self.ren.SetBackground(*BG)
        self.win = vtk.vtkRenderWindow()
        self.win.SetOffScreenRendering(1)
        self.win.SetSize(W, H)
        self.win.SetMultiSamples(8)
        self.win.AddRenderer(self.ren)
        self.cam = self.ren.GetActiveCamera()
        self.cam.SetViewAngle(26)
        self.a = {n: self.actor(v, t, c) for n, (v, t, c) in meshes["asm"].items()}
        for n in ("reacteur_tube",):
            self.a[n].GetProperty().SetColor(.80, .90, .96)
        self.cut = {n: self.actor(v, t, c) for n, (v, t, c) in meshes["cut"].items()}
        self.conn = {n: self.actor(v, t, c) for n, (v, t, c) in meshes["conn"].items()}
        self.p = {n: self.actor(v, t, c) for n, (v, t, c) in meshes["parts"].items()}
        self.wall = self.actor(*self.box((-1400, 1500, -112, -103, -900, 1200)), (.885, .878, .85))
        self.wall.GetProperty().LightingOff()
        self._lime()
        self._water()
        self._hoses()
        self._skimmer()
        sph = vtk.vtkSphereSource()
        sph.SetRadius(5.5)
        sph.SetThetaResolution(12)
        sph.SetPhiResolution(10)
        sph.Update()
        self.dots = []
        for _ in range(64):
            mp = vtk.vtkPolyDataMapper()
            mp.SetInputData(sph.GetOutput())
            d = vtk.vtkActor()
            d.SetMapper(mp)
            d.GetProperty().SetColor(.12, .6, .95)
            d.GetProperty().SetAmbient(.45)
            self.ren.AddActor(d)
            self.dots.append(d)
        self.every = [*self.a.values(), *self.cut.values(), *self.conn.values(), *self.p.values(), self.wall, self.lime, self.water, *self.hose, *self.skim, *self.dots]

    def poly(self, v, t):
        from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
        d = self.vtk.vtkPolyData()
        p = self.vtk.vtkPoints()
        p.SetData(numpy_to_vtk(np.ascontiguousarray(v, np.float32), deep=1))
        c = self.vtk.vtkCellArray()
        c.ImportLegacyFormat(numpy_to_vtkIdTypeArray(np.column_stack([np.full(len(t), 3), t]).astype(np.int64).ravel(), deep=1))
        d.SetPoints(p)
        d.SetPolys(c)
        return d

    def actor(self, v, t, color, smooth=True):
        vtk = self.vtk
        clean = vtk.vtkCleanPolyData()
        clean.SetInputData(self.poly(v, t))
        nrm = vtk.vtkPolyDataNormals()
        nrm.SetInputConnection(clean.GetOutputPort())
        nrm.SetFeatureAngle(32)
        nrm.Update()
        mp = vtk.vtkPolyDataMapper()
        mp.SetInputData(nrm.GetOutput())
        a = vtk.vtkActor()
        a.SetMapper(mp)
        q = a.GetProperty()
        q.SetColor(*color)
        q.SetAmbient(.22)
        q.SetDiffuse(.82)
        q.SetSpecular(.12)
        q.SetSpecularPower(18)
        self.ren.AddActor(a)
        return a

    @staticmethod
    def box(b):
        x0, x1, y0, y1, z0, z1 = b
        v = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], np.float32)
        t = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
        return v, t

    def _lime(self):
        """Grains drawn as vertex colours on a slightly bumpy cylinder."""
        from scipy.ndimage import gaussian_filter
        rng = np.random.default_rng(3)
        nz, na = 150, 300
        g = gaussian_filter(rng.normal(size=(nz, na)), 1.1, mode="wrap")
        self.grain = g / g.std()
        self.edge = gaussian_filter(rng.normal(size=(nz, na)), 1.6, mode="wrap")
        self.edge /= self.edge.std()
        ang = np.linspace(0, 2 * np.pi, na, endpoint=False)
        self.lz = np.linspace(0, 1, nz)
        r = 71.2 + .16 * self.grain
        z = 50 + 250 * self.lz
        self.lv = np.stack([r * np.cos(ang), r * np.sin(ang), np.repeat(z[:, None], na, 1)], -1).reshape(-1, 3)
        i = np.arange(nz - 1)[:, None] * na + np.arange(na)
        j = np.arange(nz - 1)[:, None] * na + (np.arange(na) + 1) % na
        t = np.concatenate([np.stack([i, j, j + na], -1).reshape(-1, 3), np.stack([i, j + na, i + na], -1).reshape(-1, 3)])
        top = len(self.lv)
        self.lv = np.vstack([self.lv, [[0, 0, 300]]])
        k = (nz - 1) * na
        t = np.vstack([t, np.stack([k + np.arange(na), k + (np.arange(na) + 1) % na, np.full(na, top)], -1)])
        self.lime = self.actor(self.lv, t, (1, 1, 1))
        d = self.poly(self.lv, t)
        n = self.vtk.vtkPolyDataNormals()
        n.SetInputData(d)
        n.SplittingOff()
        n.Update()
        self.ld = n.GetOutput()
        mp = self.vtk.vtkPolyDataMapper()
        mp.SetInputData(self.ld)
        self.lime.SetMapper(mp)
        self.lime_state = None

    def set_lime(self, fill, front):
        """fill: 0..1 height of product; front: 0..1 share that has turned violet."""
        from vtk.util.numpy_support import numpy_to_vtk
        st = (round(fill, 4), round(front, 4))
        if st == self.lime_state:
            return
        self.lime_state = st
        v = self.lv.copy()
        v[:, 2] = 50 + (v[:, 2] - 50) * max(fill, .002)
        h = self.lz[:, None] * np.ones_like(self.grain)
        k = np.clip((front * 1.04 - .02 - h + .018 * self.edge) / .03 + .5, 0, 1)[..., None]
        base = np.array([236, 233, 224.]) * (1 - k) + np.array([126, 90, 170.]) * k
        c = np.clip(base * (1 + .085 * self.grain[..., None]), 0, 255).reshape(-1, 3)
        c = np.vstack([c, c[-self.grain.shape[1]:].mean(0)]).astype(np.uint8)
        self.ld.GetPoints().SetData(numpy_to_vtk(v.astype(np.float32), deep=1))
        s = numpy_to_vtk(c, deep=1)
        self.ld.GetPointData().SetScalars(s)
        self.ld.Modified()

    def _water(self):
        self.water = self.vtk.vtkActor()
        self.wm = self.vtk.vtkPolyDataMapper()
        self.water.SetMapper(self.wm)
        q = self.water.GetProperty()
        q.SetColor(.2, .55, .92)
        q.SetOpacity(.62)
        q.SetAmbient(.35)
        self.ren.AddActor(self.water)

    def set_water(self, level, half):
        """Water in the bowl up to `level` (trap frame); half: behind the section plane."""
        ri = lambda z: 49.2 if z > -90 else max(6.4, 49.2 - (-90 - z))
        zs = [-132.0] + ([-90.0] if level > -90 else []) + [level]
        prof = [(0, zs[0])] + [(ri(z), z) for z in zs] + [(0, level)]
        n = 48
        a0, a1 = (0, math.pi) if half else (0, 2 * math.pi)
        ang = np.linspace(a0, a1, n + 1)
        p = np.array(prof)
        x = p[:, 0][:, None] * np.cos(ang)
        y = p[:, 0][:, None] * np.sin(ang)
        z = np.repeat(p[:, 1][:, None], n + 1, 1)
        tx, ty, tz = self.m["meta"]["trap"]
        v = np.stack([-y + tx, x + ty, z + tz], -1).reshape(-1, 3)
        t = []
        for i in range(len(p) - 1):
            for j in range(n):
                a, b = i * (n + 1) + j, (i + 1) * (n + 1) + j
                t += [[a, a + 1, b + 1], [a, b + 1, b]]
        if half:  # flat face of the section
            for i in range(len(p) - 1):
                a, b, c, d = i * (n + 1), (i + 1) * (n + 1), (i + 1) * (n + 1) + n, i * (n + 1) + n
                t += [[a, b, c], [a, c, d]]
        nr = self.vtk.vtkPolyDataNormals()
        nr.SetInputData(self.poly(v, np.array(t)))
        nr.SetFeatureAngle(30)
        nr.Update()
        self.wm.SetInputData(nr.GetOutput())

    @staticmethod
    def spline(pts, n=160):
        from scipy.interpolate import CubicSpline
        p = np.asarray(pts, float)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        c = CubicSpline(d, p)
        q = c(np.linspace(0, d[-1], 600))
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        u = np.linspace(0, s[-1], n)
        return np.column_stack([np.interp(u, s, q[:, k]) for k in range(3)])

    def _hoses(self):
        a30 = math.radians(60)
        inl = np.array([math.cos(a30), math.sin(a30), 0])
        e0 = np.array([0, 0, 22.0]) + inl * 160
        self.path = {
            "cup": self.spline([(470, 10, 262), (470, 10, 300), (400, 20, 345), (260, 34, 340), (170, 34, 270), (162, 34, 225), (162, 34, 190)]),
            "link": self.spline([(162, -32, 245), (162, -32, 275), (185, 10, 320), (232, 100, 250), (225, 190, 120), (150, 220, 40), tuple(e0 + inl * 25), tuple(e0)]),
            "back": self.spline([(0, 0, 504), (0, 0, 537), (80, 5, 590), (280, 10, 585), (480, 60, 450), (545, 90, 200), (530, 70, 30), (500, 45, -60)]),
            "fresh": self.spline([(-66, 0, 410), (-105, -8, 409), (-175, -45, 375), (-209.8, -64, 300), (-209.8, -64, 250), (-209.8, -64, 200), (-207, -62, 110), (-178, -36, 30), (-146, -8, 18), (-134, 0, 64)]),
        }
        self.hose, self.hose_m, self.hose_state = [], [], {}
        for _ in self.path:
            mp = self.vtk.vtkPolyDataMapper()
            h = self.vtk.vtkActor()
            h.SetMapper(mp)
            h.GetProperty().SetColor(.62, .73, .80)
            h.GetProperty().SetAmbient(.3)
            h.GetProperty().SetSpecular(.3)
            self.ren.AddActor(h)
            self.hose.append(h)
            self.hose_m.append(mp)

    def set_hoses(self, grow, pinch=0.0, names=None, valve=1.0):
        for i, (n, p) in enumerate(self.path.items()):
            on = grow > 0.01 and (names is None or n in names)
            self.hose[i].SetVisibility(on)
            st = (round(grow, 3), round(pinch, 3) if n == "link" else round(valve, 3) if n == "fresh" else 0)
            if not on or self.hose_state.get(n) == st:
                continue
            self.hose_state[n] = st
            k = max(3, int(len(p) * grow))
            pts = self.vtk.vtkPoints()
            line = self.vtk.vtkCellArray()
            line.InsertNextCell(k)
            rad = self.vtk.vtkFloatArray()
            rad.SetName("r")
            for j in range(k):
                pts.InsertNextPoint(*p[j])
                line.InsertCellPoint(j)
                rad.InsertNextValue(6.0 * (1 - (.72 * pinch * math.exp(-((j - 92) / 4.0) ** 2) if n == "link" else .7 * (1 - valve) * math.exp(-((p[j][2] - 250) / 9) ** 2) if n == "fresh" and p[j][0] < -205 else 0)))
            d = self.vtk.vtkPolyData()
            d.SetPoints(pts)
            d.SetLines(line)
            d.GetPointData().SetScalars(rad)
            tb = self.vtk.vtkTubeFilter()
            tb.SetInputData(d)
            tb.SetNumberOfSides(18)
            tb.SetVaryRadiusToVaryRadiusByAbsoluteScalar()
            tb.CappingOn()
            tb.Update()
            self.hose_m[i].SetInputData(tb.GetOutput())
            self.hose_m[i].ScalarVisibilityOff()
            self.hose[i].GetProperty().SetColor(*(np.array([.62, .73, .80]) * (1 - pinch) + np.array([.9, .35, .3]) * pinch if n == "link" else (.62, .73, .80)))

    def _skimmer(self):
        """Plain stand-in for a protein skimmer."""
        def lathe(prof, c, o=1.0):
            p = np.array(prof, float)
            n = 56
            ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
            v = np.stack([470 + p[:, 0][:, None] * np.cos(ang), 10 + p[:, 0][:, None] * np.sin(ang), np.repeat(p[:, 1][:, None], n, 1)], -1).reshape(-1, 3)
            t = []
            for i in range(len(p) - 1):
                for j in range(n):
                    a, b, k = i * n + j, (i + 1) * n + j, (j + 1) % n
                    t += [[a, i * n + k, (i + 1) * n + k], [a, (i + 1) * n + k, b]]
            x = self.actor(v, np.array(t), c)
            x.GetProperty().SetOpacity(o)
            x._o = o
            return x
        self.skim = [lathe([(0, -150), (66, -150), (66, -128), (0, -128)], (.2, .22, .26)),
                     lathe([(0, -128), (42, -128), (42, -20), (30, 60), (24, 120), (0, 120)], (.93, .97, 1.0)),
                     lathe([(56, -128), (56, 20), (38, 100), (38, 130)], (.6, .78, .9), .35),
                     lathe([(38, 130), (62, 140), (62, 236)], (.65, .7, .72), .4),
                     lathe([(0, 236), (65, 236), (65, 250), (10, 250), (8, 264), (0, 264)], (.2, .22, .26)),
                     self.actor(*self.box((462, 530, 20, 70, -150, -70)), (.2, .22, .26))]
        self.skim[-1]._o = 1.0

    # -------------------------------------------------- one frame
    def reset(self):
        for x in self.every:
            x.VisibilityOff()
            x.SetPosition(0, 0, 0)
            x.SetOrientation(0, 0, 0)
            x.SetScale(1)

    def show(self, x, pos=(0, 0, 0), alpha=1.0):
        if alpha <= 0.01:
            return
        x.VisibilityOn()
        x.SetPosition(*pos)
        x.GetProperty().SetOpacity(alpha)

    def look(self, focal, dist, az, el, shift=0.0):
        a, e = math.radians(az), math.radians(el)
        f = np.asarray(focal, float)
        self.cam.SetFocalPoint(*f)
        self.cam.SetPosition(*(f + dist * np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])))
        self.cam.SetViewUp(0, 0, 1)
        self.cam.SetWindowCenter(shift, 0)
        self.ren.ResetCameraClippingRange()

    def project(self, p):
        self.ren.SetWorldPoint(*p, 1)
        self.ren.WorldToDisplay()
        x, y, _ = self.ren.GetDisplayPoint()
        return x, H - y

    def picture(self):
        from vtk.util.numpy_support import vtk_to_numpy
        self.ren.ResetCameraClippingRange()
        self.win.Render()
        arr = self.vtk.vtkUnsignedCharArray()
        self.win.GetPixelData(0, 0, W - 1, H - 1, 0, arr, 0)
        return Image.fromarray(np.ascontiguousarray(vtk_to_numpy(arr).reshape(H, W, 3)[::-1]))


TUBE = ["reacteur_" + n for n in ("base", "grille_basse", "tube", "grille_haute", "collerette", "couvercle")] + ["ecrous"]
CONN = ["reacteur_" + n for n in ("prise_0", "fiche_0", "bouchon", "prise_h", "fiche_h")]
# O-rings follow the part that carries them
RIDE = {"joint_155": "reacteur_couvercle", "j_bloc": "bloc", "j_prise_h": "reacteur_prise_h", "j_embout": "embout_air", "j_prise_0": "reacteur_prise_0",
        "j_bouchon": "reacteur_bouchon", "j_fiche_h": "reacteur_fiche_h", "j_fiche_0": "reacteur_fiche_0", "j_venturi": "venturi", "j_prise_s": "prise_s",
        "j_prise_e": "prise_e", "j_fiche_s": "fiche_s", "j_fiche_e": "fiche_e", "joint_105": "tete", "j_purge": "purge"}
BLOCK = ["bloc", "scd_carte", "scd_capteur", "bloc_couvercle", "embout_air"]
PINCH = ["pince", "servo", "came"]
MOUNT = ["reacteur_console", "reacteur_clip_bas", "reacteur_clip_haut"]
SIL = ["sil_rouge", "sil_embout", "sil_corps"]
SIDE = ["collier_a", "collier_b", "clip_piege", "clip_silencieux"] + SIL
SWITCH = ["tige", "circlip", "flotteur", "joint_27x3", "joint_8x1.5"]
TRAP = ["tete", "mousse", "cuve", "purge"] + SWITCH
TOP = ["venturi", "prise_s", "prise_e", "fiche_s", "fiche_e"]
CAM = ["bras", "platine", "boitier", "carte", "module", "objectif", "couvercle"]
ALPHA = {"reacteur_tube": .13, "cuve": .55, "sil_corps": .38}
JOINT_T, JOINT_D = 7.5, 3.5    # when the O-ring of the lid comes in, and for how long
SIL_T, SIL_D = 16.3, 4.0       # when the silencer comes in, and for how long
CONN_T, CONN_D = 27.38, 5.0   # same for the connector cut open, just before the hoses
AIR_T, AIR_D = 25.5, 7.0       # same for the outlet block and the valve, in the time without the silencer


class Film:
    """draw(t) sets the stage and returns the 2D overlay calls."""

    def __init__(self, stage):
        self.s = stage
        self.lift = stage.m["meta"]["lift"]

    def full(self, names, pos=(0, 0, 0)):
        for n in names:
            self.s.show(self.s.a[n], pos, ALPHA.get(n, 1.0))

    def device(self, front=0.0, trap=True, fill=1.0):
        self.full(TUBE + CONN + MOUNT + SIDE + BLOCK + PINCH + TOP + CAM + (TRAP if trap else []))
        self.s.set_lime(fill, front)
        self.s.show(self.s.lime)

    def draw(self, t):
        s = self.s
        s.reset()
        name = [n for n, _ in SCENES if START[n] <= t][-1]
        u = t - START[name]
        calls = getattr(self, "do_" + name)(u, dict(SCENES)[name])
        for ring, part in RIDE.items():
            r, p = s.a[ring], s.a[part]
            if p.GetVisibility() and not r.GetVisibility():
                s.show(r, p.GetPosition(), p.GetProperty().GetOpacity())
        return calls

    def do_title(self, u, d):
        self.device(.35)
        self.s.show(self.s.wall)
        self.s.look((70, 0, 130), 1500, 38 - 4 * u, 16)
        return [("cap", "title", ramp(u, .2, .7) * (1 - ramp(u, d - .4, d)), True)]

    def do_parts(self, u, d):
        s, per = self.s, d / len(PARTS)
        gi = min(len(PARTS) - 1, int(u / per))
        key, lst = PARTS[gi]
        v = u - gi * per
        gap = 22
        size = [s.m["parts"][n][0] for n, *_ in lst]
        least = {"connect": 66, "wall": 165, "trap": 92, "air": 108, "rings": 118, "watch": 120}.get(key, 60)
        wid = [max(np.hypot(q[:, 0], q[:, 1]).max() * 2, least) for q in size]
        total = sum(wid) + gap * (len(wid) - 1)
        x = -total / 2
        out = [("cap", key, ramp(v, 0, .35) * (1 - ramp(v, per - .3, per)))]
        tall = max(q[:, 2].max() for q in size)
        s.look((0, -total * .03, tall * .12), max(total * 1.36, tall * 3.2), 180, 33)
        for k, (n, *names) in enumerate(lst):
            cx = x + wid[k] / 2
            x += wid[k] + gap
            e = ramp(v, .10 * k, .10 * k + .45)
            a = s.p[n]
            s.show(a, (cx, 0, (1 - e) * 60), e * (1 - ramp(v, per - .25, per)))
            a.SetOrientation(0, 0, -25 + 24 * v + 15 * k)
            px, py = s.project((cx, -np.hypot(size[k][:, 0], size[k][:, 1]).max() * (.75 if key == "watch" else 1), 0))
            out.append(("label", px, min(py + 16, H - 130), n.split("_")[0] if n not in ("switch", "servo") and not n.startswith("joint") else "", names, e * (1 - ramp(v, per - .25, per))))
        return out

    def do_build(self, real, d):
        s = self.s
        j = min(max(real - JOINT_T, 0), JOINT_D)               # time spent on the O-ring of the lid
        real, d = real - j, d - JOINT_D
        w = min(max(real - SIL_T, 0), SIL_D)                   # time spent on the silencer
        u, d = real - w, d - SIL_D - AIR_D - CONN_D
        v = min(max(u - AIR_T, 0), AIR_D)                      # time spent on the block and the valve
        u -= v
        cut = min(max(u - CONN_T, 0), CONN_D)                   # time spent on the connector cut open
        u -= cut
        off = {}                                               # part -> (offset, alpha)

        def fly(names, t0, vec, dur=.9, base=(0, 0, 0)):
            e = ramp(u, t0, t0 + dur)
            for n in names:
                off[n] = (np.asarray(base, float) + np.asarray(vec, float) * (1 - e), ramp(u, t0, t0 + .3))
        g = np.array([0, 330, 0]) * (1 - ramp(u, 12.2, 13.6))  # the reactor waits in front of the wall
        fly(["reacteur_base"], 0, (0, 0, 0), .1, g)
        fly(["reacteur_grille_basse"], .7, (0, 0, 220), .9, g)
        fly(["reacteur_tube"], 1.6, (0, 0, 330), 1.1, g)
        fly(["reacteur_collerette"], 2.9, (0, 0, 230), .9, g)
        fly(["reacteur_grille_haute"], 6.7, (0, 0, 260), .9, g)
        fly(["reacteur_couvercle"], 7.6, (0, 0, 190), .9, g)
        fly(["ecrous"], 8.4, (0, 0, 80), .7, g)
        fly(["reacteur_console"], 9.9, (-330, 0, 0))
        fly(["reacteur_clip_bas"], 10.5, (-330, 0, 0))
        fly(["reacteur_clip_haut"], 11.0, (-330, 0, 0))
        fly(["collier_b"], 14.2, (-170, 0, 0))
        fly(["collier_a"], 14.2, (190, 0, 0))
        fly(["clip_piege"], 15.3, (170, 0, 0), .8)
        h = np.array([150, 0, 60]) * (1 - ramp(u, 20.4, 21.4))
        fly(["tete"], 16.4, (0, 0, 60), .7, h)
        fly(SWITCH, 17.1, (0, 0, -150), 1.0, h)
        fly(["mousse"], 18.1, (0, 0, -110), .7, h)
        fly(["cuve"], 18.7, (0, 0, -210), 1.0, h)
        fly(["purge"], 19.6, (0, 0, -90), .7, h)
        fly(["venturi"], 21.7, (0, 0, 130), .8)
        fly(["bras"], 22.3, (0, 190, 0), .8)
        fly(["platine"], 23.0, (0, 130, 0), .7)
        fly(["boitier"], 23.5, (-60, -110, 40), .7)
        fly(["carte", "module", "objectif"], 24.0, (50, 150, 0), .8)
        fly(["couvercle"], 24.6, (50, 170, 0), .8)
        for k, n in enumerate(("0", "h")):
            q = {"0": (60, 105, 0), "h": (0, 0, 120)}[n]
            fly(["reacteur_prise_" + n], 25.6 + .12 * k, q, .7)
            fly(["reacteur_fiche_" + n], 26.2 + .12 * k, np.array(q) * 1.3, .7)
        fly(["reacteur_bouchon"], 25.8, (-60, 105, 0), .7)
        for n in "se":
            fly(["prise_" + n], 25.7, (0, 0, 110), .7)
            fly(["fiche_" + n], 26.4, (0, 0, 140), .7)
        if j > 0:
            off["joint_155"] = (g + np.array([0, 0, 150.0]) * (1 - ramp(j, .8, 2.2)), ramp(j, .3, .7))
        for names, t0, vec in ((["clip_silencieux"], .3, (-150, 0, 0)), (SIL, 1.6, (-170, 0, 0))):
            e = ramp(w, t0, t0 + .9)
            for n in names:
                off[n] = (np.array(vec, float) * (1 - e), ramp(w, t0, t0 + .3))
        for names, t0, vec in ((["bloc"], .2, (0, 0, 110)), (["scd_carte", "scd_capteur"], 1.1, (0, 130, 0)), (["bloc_couvercle"], 1.9, (0, 150, 0)),
                               (["embout_air"], 2.5, (-120, 0, 0)), (["pince"], 3.7, (0, 170, 0)), (["servo"], 4.5, (110, 0, 0)), (["came"], 5.2, (-110, 0, 0))):
            e = ramp(v, t0, t0 + .8)
            for n in names:
                off[n] = (np.array(vec, float) * (1 - e), ramp(v, t0, t0 + .3))
        for n, (o, a) in off.items():
            if u >= 0 and a > 0:
                s.show(s.a[n], o, a * ALPHA.get(n, 1.0))
        if .5 < cut < CONN_D - .5:                             # the cut one takes the place of the real one
            for n in ("reacteur_prise_h", "reacteur_fiche_h"):
                s.a[n].VisibilityOff()
            up = 42 * ramp(cut, .5, 1.1) * (1 - ramp(cut, 1.9, 3.0))
            s.show(s.conn["prise"])
            s.show(s.conn["joint_22"])
            for n in ("fiche", "joints"):
                s.show(s.conn[n], (0, 0, up))
        fill = ramp(u, 4.3, 6.5)
        if fill > 0:
            s.set_lime(fill, 0)
            s.show(s.lime, g)
        s.show(s.wall, alpha=ramp(u, 9.0, 9.8))
        grow = ramp(u, 27.4, 29.4)
        s.set_hoses(grow)
        if u > 27:
            for x in s.skim:
                s.show(x, alpha=x._o * ramp(u, 27, 27.8))
        c = keys(u, (0, (0, 330, 90, 1050, 30, 20)), (2.4, (0, 330, 190, 1350, 34, 14)), (6.6, (0, 330, 190, 1300, 28, 16)), (8.8, (0, 330, 200, 1450, 24, 22)),
                 (10.2, (0, 120, 110, 1800, 36, 12)), (13.4, (0, 20, 130, 1550, 30, 12)), (14.6, (40, 10, 110, 1150, 42, 22)), (16.4, (120, 10, 90, 1150, 50, 12)),
                 (19.8, (170, 10, 45, 1300, 52, 8)), (21.6, (120, 20, 110, 1150, 42, 16)), (23.6, (100, 120, 140, 1050, 74, 18)), (25.4, (70, 60, 170, 1500, 36, 16)),
                 (27.6, (220, 20, 160, 1950, 24, 12)), (d, (220, 20, 160, 1950, 14, 12)))
        c = c + (np.array((0, 330, 375, 640, 28, 30)) - c) * ramp(j, 0, .8) * (1 - ramp(u, 8.5, 9.4))
        c = c + (np.array((-70, 10, 110, 1000, -38, 16)) - c) * ramp(w, 0, 1.1) * (1 - ramp(w, SIL_D - 1.0, SIL_D))
        c = c + (np.array((0, 0, 385, 700, 8, 14)) - c) * ramp(v, 0, .9) * (1 - ramp(v, 3.0, 3.8))
        c = c + (np.array((-190, -70, 260, 620, -38, 16)) - c) * ramp(v, 3.0, 3.8) * (1 - ramp(v, AIR_D - .9, AIR_D))
        s.look(c[:3], c[3], c[4], c[5])
        c = c + (np.array((0, 0, s.m["conn_z"] + 38, 330, 12, 9)) - c) * ramp(cut, 0, .7) * (1 - ramp(cut, CONN_D - .7, CONN_D))
        s.look(c[:3], c[3], c[4], c[5])
        if 0 < cut < CONN_D:
            return [("cap", "ak", ramp(cut, 0, .3) * (1 - ramp(cut, CONN_D - .25, CONN_D)))]
        if 0 < j < JOINT_D:
            return [("cap", "aj", ramp(j, 0, .3) * (1 - ramp(j, JOINT_D - .25, JOINT_D)))]
        if 0 < v < AIR_D:
            return [("cap", k, ramp(v, a, a + .3) * (1 - ramp(v, b - .25, b))) for k, a, b in (("a8", 0, 3.3), ("a9", 3.3, AIR_D)) if a <= v < b]
        if 0 < w < SIL_D:
            return [("cap", "a4b", ramp(w, 0, .3) * (1 - ramp(w, SIL_D - .25, SIL_D)))]
        caps = (("a1", 0, 4.2), ("a2", 4.2, 9.4), ("a3", 9.4, 14.0), ("a4", 14.0, 16.3), ("a5", 16.3, 21.5), ("a6", 21.5, 25.5), ("a7", 25.5, d))
        return [("cap", k, ramp(u, a, a + .3) * (1 - ramp(u, b - .25, b))) for k, a, b in caps if a <= u < b]

    def do_turn(self, u, d):
        self.device(0)
        az = 20 + 360 * (ramp(u, 0, d) * .35 + .65 * u / d)
        c = math.cos(math.radians(az))
        self.s.show(self.s.wall, alpha=ramp(c, .45, .85))
        self.s.look((60, 20, 140), 1430, az, 15)
        return [("cap", "turn", ramp(u, 0, .4) * (1 - ramp(u, d - .4, d)))]

    # ---------------- use: the air loop on the left, Home Assistant on the right
    def air(self, t, speed=1.0, alpha=1.0, stop=None):
        """Bubbles along the loop. `stop`: 0..1, share of them that still move."""
        s = self.s
        seg = [s.path["cup"], np.array([[162, 34, 190], [162, 34, 120], [162, 0, 60], [162, -32, 110], [162, -32, 245]], float), s.path["link"],
               np.array([[55, 95, 22], [35, 60, 30], [40, 62.5, 60], [40, 62.5, 180], [38, 60, 300], [0, 0, 340], [0, 0, 504]], float), s.path["back"]]
        p = np.vstack(seg)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        n = len(s.dots)
        pos = ((np.arange(n) / n) + t * .085 * speed) % 1
        for k, d in enumerate(s.dots):
            q = [np.interp(pos[k] * L[-1], L, p[:, j]) for j in range(3)]
            toward = np.array([.35, .9, .2]) * 8.5        # in front of the hose, so that it shows
            s.show(d, np.array(q) + toward, alpha)

    def use(self, front, trap=True):
        s = self.s
        for h in s.hose:
            h.GetProperty().SetOpacity(1)
        self.device(front, trap)
        s.show(s.wall)
        s.set_hoses(1.0)
        for x in s.skim:
            s.show(x, alpha=x._o)

    WIDE = (235, 20, 175, 2350, 20, 11)

    def do_loop(self, u, d):
        self.use(.42)
        self.air(u)
        c = keys(u, (0, (220, 20, 160, 1950, 14, 12)), (1.4, self.WIDE))
        self.s.look(c[:3], c[3], c[4], c[5], .31 * ramp(u, 0, 1.4))
        return [("ha", "ok", None, ramp(u, 1.2, 1.8), 0), ("cap2", "loop", ramp(u, 0, .4) * (1 - ramp(u, d - .3, d))),
                ("tag", "skimmer", (470, 10, 290), ramp(u, 1.4, 1.9) * (1 - ramp(u, d - .4, d))), ("tag", "fresh", (-126, 0, 215), ramp(u, 1.4, 1.9) * (1 - ramp(u, d - .4, d)))]

    def do_water(self, u, d):
        s = self.s
        close = ramp(u, .2, 1.6) * (1 - ramp(u, d - 1.3, d - .1))
        cut = close > .45
        self.use(.42, trap=not cut)
        level = float(keys(u, (1.2, -104), (4.2, -62), (6.0, -55), (8.4, -55), (10.6, -126)))
        lift = float(np.interp(level, (-62, -55.5), (0, self.lift)))
        if cut:
            for n in ("venturi",):
                s.a[n].VisibilityOff()
            for n, a in s.cut.items():
                s.show(a, alpha=1.0)
            self.full(["tige", "circlip", "joint_8x1.5"])
            self.full(["flotteur", "joint_27x3"], (0, 0, lift))
            turns = ramp(u, 8.0, 8.5) * (1 - ramp(u, 10.7, 11.1))
            self.full(["purge"], (0, 0, -7.5 * turns))
            for n in CAM + CONN + ["clip_piege", "prise_s", "fiche_s", "prise_e", "fiche_e"]:
                s.a[n].VisibilityOff()
            self.full(["prise_e"])
        else:
            self.full(["flotteur", "joint_27x3"], (0, 0, lift))
        s.set_water(level, cut)
        s.show(s.water, alpha=.62)
        clear = 1 - ramp(close, .08, .42)                    # nothing between the eye and the section
        for x in s.skim + s.hose:
            x.GetProperty().SetOpacity(max(.01, clear * getattr(x, "_o", 1.0)))
            if clear <= .01:
                x.VisibilityOff()
        if close < .3:
            self.air(5.5 + u)
        w, n = np.array(self.WIDE), np.array((162, 0, 45, 640, 86, 3))
        c = w + (n - w) * close
        s.look(c[:3], c[3], c[4], c[5], .31)
        state = "trap1" if 4.6 <= u < 6.0 else "trap0" if 6.0 <= u < 10.9 else "ok"
        caps = (("w1", 0, 4.4), ("w2", 4.4, 8.0), ("w3", 8.0, d))
        out = [("ha", state, "n_trap", 1.0, ramp(u, 5.0, 5.4) * (1 - ramp(u, 10.4, 10.8)))]
        return out + [("cap2", k, ramp(u, a, a + .3) * (1 - ramp(u, b - .25, b))) for k, a, b in caps if a <= u < b]

    def do_flow(self, u, d):
        s = self.s
        pinch = ramp(u, .8, 2.6) * (1 - ramp(u, 6.8, 7.6))
        self.use(.42)
        s.set_hoses(1.0, pinch)
        # distance travelled by the bubbles: integral of the speed
        self.flow_x = np.interp(u, *FLOW_TABLE)
        self.air(FLOW_T0 + self.flow_x)
        w, n = np.array(self.WIDE), np.array((190, 60, 190, 1450, 32, 14))
        c = w + (n - w) * ramp(u, .2, 1.5) * (1 - ramp(u, d - 1.6, d - .3))
        s.look(c[:3], c[3], c[4], c[5], .31)
        state = "ok"
        for a, k in ((1.2, "f480"), (1.7, "f300"), (2.2, "f160"), (3.3, "flow"), (7.2, "f300"), (7.6, "f480"), (8.0, "ok")):
            if u >= a:
                state = k
        caps = (("f1", 0, 6.6), ("f2", 6.6, d))
        return [("ha", state, "n_flow", 1.0, ramp(u, 3.6, 4.0) * (1 - ramp(u, 7.4, 7.8)))] + [
            ("cap2", k, ramp(u, a, a + .3) * (1 - ramp(u, b - .25, b))) for k, a, b in caps if a <= u < b]

    def do_lime(self, u, d):
        s = self.s
        front = float(keys(u, (.8, .42), (5.2, .82))) if u < 8.6 else 0.0
        empty = ramp(u, 8.0, 8.6) * (1 - ramp(u, 9.0, 10.2))
        self.use(front)
        s.set_lime(max(.002, 1 - empty), front)
        up = ramp(u, 7.4, 8.0) * (1 - ramp(u, 10.2, 10.9))
        for n in ["reacteur_couvercle", "ecrous", "reacteur_prise_h"] + BLOCK:
            s.a[n].SetPosition(0, 0, 130 * up)
        s.a["reacteur_grille_haute"].SetPosition(0, 0, 75 * up)
        away = ramp(u, 7.1, 7.5) * (1 - ramp(u, 10.8, 11.3))
        s.show(s.a["reacteur_fiche_h"], (0, 0, 130 * up), 1 - away)
        if away > 0:
            s.a["reacteur_fiche_h"].GetProperty().SetOpacity(max(.01, 1 - away))
            for k in (2, 3):
                s.hose[k].GetProperty().SetOpacity(max(.01, 1 - away))
        if u < 7 or u > 11.4:
            self.air(FLOW_T0 + FLOW_TABLE[1][-1] + (u if u < 7 else u - 4.4))
        w, n = np.array(self.WIDE), np.array((20, 40, 215, 1450, -14, 12))
        c = w + (n - w) * ramp(u, .2, 1.6) * (1 - ramp(u, d - 1.6, d - .3))
        s.look(c[:3], c[3], c[4], c[5], .31)
        state = "ok"
        for a, k in ((2.1, "u50"), (2.8, "u58"), (3.4, "u66"), (4.1, "u74"), (5.2, "lime"), (11.3, "new")):
            if u >= a:
                state = k
        caps = (("l1", 0, 7.1), ("l2", 7.1, d))
        return [("ha", state, "n_lime", 1.0, ramp(u, 5.5, 5.9) * (1 - ramp(u, 10.9, 11.3)))] + [
            ("cap2", k, ramp(u, a, a + .3) * (1 - ramp(u, b - .25, b))) for k, a, b in caps if a <= u < b]

    def turn_cam(self, opening):
        a, (x, z, y) = self.s.a["came"], self.s.m["meta"]["cam"]
        a.SetOrigin(x, y, z)
        a.SetOrientation(self.s.m["meta"]["travel"] * (1 - opening) - 60, 0, 0)       # drawn at 60 degrees

    def do_ph(self, u, d):
        s = self.s
        self.use(.04)
        opening = float(keys(u, (1.6, 0), (4.4, .7), (6.4, .7), (8.6, 0)))
        self.turn_cam(opening)
        s.set_hoses(1.0, valve=opening)
        # fresh air only, from the silencer to the outlet block
        p = s.path["fresh"][::-1]
        x = np.interp(u, *PH_TABLE)
        for k, dot in enumerate(s.dots[:18]):
            q = p[int(((k / 18 + x) % 1) * (len(p) - 1))]
            s.show(dot, q + np.array([-.45, .85, .2]) * 8.5, 1.0 if opening > .02 else .01)
        w, n = np.array(self.WIDE), np.array((-175, -40, 262, 760, -66, 10))
        c = w + (n - w) * ramp(u, .1, 1.5)
        s.look(c[:3], c[3], c[4], c[5], .31)
        state = "v0"
        for a, k in ((2.3, "v15"), (2.8, "v30"), (3.3, "v50"), (4.0, "v70"), (7.0, "v50"), (7.4, "v30"), (7.9, "v15"), (8.5, "v0")):
            if u >= a:
                state = k
        tag = "ph0" if u < 2.3 or u >= 8.2 else "ph2" if 4.0 <= u < 7.0 else "ph1"
        caps = (("p1", 0, 6.2), ("p2", 6.2, d))
        return [("ha", state, None, 1.0, 0), ("tag", tag, (-215, -60, 345), ramp(u, 1.3, 1.7))] + [
            ("cap2", k, ramp(u, a, a + .3) * (1 - ramp(u, b - .25, b))) for k, a, b in caps if a <= u < b]

    def do_end(self, u, d):
        self.device(0)
        self.s.show(self.s.wall)
        self.s.look((70, 0, 130), 1500, 26 + 4 * u, 16)
        return [("cap", "end", ramp(u, .1, .5), False)]


_u = np.linspace(0, 9.5, 400)
_sp = np.array([1 - .86 * ramp(x, .8, 2.6) * (1 - ramp(x, 6.8, 7.6)) for x in _u])
FLOW_TABLE = (_u, np.r_[0, np.cumsum((_sp[1:] + _sp[:-1]) / 2 * np.diff(_u))])
FLOW_T0 = 5.5 + 12.5
_u = np.linspace(0, 10, 400)
_sp = np.array([.32 * float(keys(x, (1.6, 0), (4.4, .7), (6.4, .7), (8.6, 0))) for x in _u])
PH_TABLE = (_u, np.r_[0, np.cumsum((_sp[1:] + _sp[:-1]) / 2 * np.diff(_u))])


def compose(base, calls, ov, stage):
    im = base.copy()
    for c in calls:
        kind = c[0]
        if kind == "cap":
            ov.caption(im, c[1], c[2], W, len(c) > 3 and c[3])
        elif kind == "cap2":
            ov.caption(im, c[1], c[2], W - 440)
        elif kind == "label":
            _, x, y, num, names, a = c
            if a < .6:
                continue
            d = ImageDraw.Draw(im)
            text = names[ov.i]
            words, lines = text.split(" "), [""]
            for w in words:
                if ov.label.getlength((lines[-1] + " " + w).strip()) > 190:
                    lines.append(w)
                else:
                    lines[-1] = (lines[-1] + " " + w).strip()
            if num:
                d.text((x, y), num, font=ov.small, fill=(11, 114, 133), anchor="mt")
            for k, ln in enumerate(lines):
                d.text((x, y + (26 if num else 0) + 25 * k), ln, font=ov.label, fill=(23, 36, 43), anchor="mt")
        elif kind == "tag":
            if c[3] < .5:
                continue
            x, y = stage.project(c[2])
            text = TXT[c[1]][ov.i]
            d = ImageDraw.Draw(im)
            w = ov.label.getlength(text)
            d.rounded_rectangle((x - w / 2 - 10, y - 18, x + w / 2 + 10, y + 16), 9, fill=(255, 255, 255))
            d.text((x, y - 1), text, font=ov.label, fill=(23, 36, 43), anchor="mm")
        elif kind == "ha":
            _, state, note, a, na = c
            card = ov.img[state]
            x = W - card.width - 26 + int(60 * (1 - a))
            d = ImageDraw.Draw(im)
            if a > .9:
                d.text((x + 4, 34), "Home Assistant", font=ov.label, fill=(23, 36, 43), anchor="lm")
                d.text((x + card.width - 4, 34), TXT["example"][ov.i], font=font(17), fill=(93, 111, 120), anchor="rm")
            ov.paste(im, card, (x, 56), a)
            if note:
                n = ov.img[note]
                ov.paste(im, n, (x, 56 + card.height + 22 + 40 * (1 - na)), na)
    return im


def render(work, t0, t1, name):
    stage = Stage(load_meshes(work))
    film = Film(stage)
    ovs = {lang: Overlay(work, lang) for lang in LANGS}
    enc = {}
    for lang in LANGS:
        tmp = work / f"{name}_{lang}.part.mp4"
        enc[lang] = (tmp, subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-threads", "1", str(tmp)], stdin=subprocess.PIPE))
    for i in range(round(t0 * FPS), round(t1 * FPS)):
        calls = film.draw(i / FPS)
        base = stage.picture()
        for lang, (_, p) in enc.items():
            p.stdin.write(compose(base, calls, ovs[lang], stage).tobytes())
    for lang, (tmp, p) in enc.items():
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
        tmp.rename(work / f"{name}_{lang}.mp4")


def small_frames(mp4):
    h = WEBP_W * H // W
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(mp4), "-vf", f"fps={WEBP_FPS},scale={WEBP_W}:{h}:flags=lanczos",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    while data := p.stdout.read(WEBP_W * h * 3):
        yield Image.frombytes("RGB", (WEBP_W, h), data)


def to_webp(mp4, webp, quality):
    """Not with ffmpeg: without regular key frames, slow fades leave traces of the old background."""
    frames = small_frames(mp4)
    next(frames).save(webp, save_all=True, append_images=frames, duration=round(1000 / WEBP_FPS), loop=0,
                      quality=quality, method=4, kmin=6, kmax=12, minimize_size=False)


def finish(work, quality):
    for lang in LANGS:
        lst = work / f"list_{lang}.txt"
        lst.write_text("".join(f"file '{n}_{lang}.mp4'\n" for n, _ in SCENES))
        mp4 = work / f"reef-co2-scrubber-{lang}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(mp4)], check=True)
        webp = ROOT / "docs/img" / f"video-{lang}.webp"
        to_webp(mp4, webp, quality)
        print(webp, round(webp.stat().st_size / 1e6, 1), "MB;", mp4, round(mp4.stat().st_size / 1e6, 1), "MB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=pathlib.Path, default=pathlib.Path("/tmp/scrubber-video"))
    ap.add_argument("--still", type=float, nargs="+", help="times in seconds")
    ap.add_argument("--scene", nargs="+", help="render only these scenes, then join")
    ap.add_argument("--join", action="store_true", help="only join and convert")
    ap.add_argument("--no-join", action="store_true")
    ap.add_argument("--quality", type=int, default=60)
    o = ap.parse_args()
    o.work.mkdir(parents=True, exist_ok=True)
    if not o.join:
        shoot_cards(o.work)
        if o.still:
            stage = Stage(load_meshes(o.work))
            film = Film(stage)
            for t in o.still:
                calls = film.draw(t)
                base = stage.picture()
                for lang in LANGS:
                    compose(base, calls, Overlay(o.work, lang), stage).save(o.work / f"still_{t:06.2f}_{lang}.png")
            return
        for n, d in SCENES:
            if not o.scene or n in o.scene:
                render(o.work, START[n], START[n] + d, n)
                print(n, "done", flush=True)
    if not o.no_join:
        finish(o.work, o.quality)


if __name__ == "__main__":
    main()
