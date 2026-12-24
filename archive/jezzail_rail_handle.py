# -*- coding: utf-8 -*-
"""
Jezzail cocking handle with its own trigger, riding in a rail (v1, 2026-12-06).

The spring pushes a plunger forward in the tube; a bolt through the plunger
stands in the 12 mm slot of the wooden stock, its top 32 mm under the wood and
10..20 mm above the tube (owner). The friend pulled it by a rod screwed into the
plunger, and the rod flew forward on the shot. The owner wants a handle that
cocks and fires, printed, no home-made metal, and not fitted to the stock's
carved shape (screws only).

  rail ...... two printed sections screwed along the slot (ST3.5). Two walls
              with lips over a channel; the carriage's foot runs under the lips.
              The lips take the strut's upward push (as big as the pull: 45 deg),
              which no hand could hold down. A notch in the right wall at the
              rear is the latch;
  carriage .. foot under the lips, waist between them, body and an upright grip
              on top, one part. A flexible tongue on its right side carries a
              tooth that rides on the wall top and drops into the notch at the
              end of the pull: the carriage is latched and holds the spring;
  strut ..... a fork on an M4 axle in the foot, down the slot at 45 deg to the
              bolt's top front edge, with a 625 bearing (5 x 16 x 5) on an M5
              screw at its end. The bolt's push runs along the strut, BIAS past
              the axle, so it would turn the strut up; a thin tail above the axle
              stops it on
  trigger ... a lever on an M3 axle in the body, its blade along the grip's front.
              Its nose stands in front of the tail. Squeeze: the nose lifts, the
              strut turns, the bearing rolls up over the bolt edge, the bolt runs.

Cocking: carriage forward with the trigger squeezed (the strut swings over the
bolt), let go of the trigger (the strut drops in front of the bolt), pull back
till the tongue clicks into the notch. Shot: squeeze. Next: lift the tongue's tab,
slide forward, again. Nothing is fixed to the plunger; nothing flies forward.

Model axes: z forward (muzzle), y up, y = 0 the wood surface over the slot, x
across (+x right). z = 0 is the slot's rear end. Modelled cocked.

GUESSES: bolt Ø8, spring 150 N, the wood as a flat-topped block (the rail sits
on screws, not on a fitted face), stroke 200.

Print (no supports): rail upside down (wall and lip tops on the bed); carriage on
its left side (the -x face down: foot, waist groove and body are vertical walls,
the strut slot's roof a 3-side-supported bridge); strut and trigger flat.
"""
import math
import os

import FreeCAD as App
import Part

try:
    REPO
except NameError:
    REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _ovr(name, default):
    return globals().get(name, default)


# ---------------------------------------------------------------- parameters
SLOT_W = 12.0                  # owner
BOLT_D = _ovr("JEZZAIL_BOLT_D", 8.0)        # GUESS
BOLT_TOP = -32.0               # owner
BOLT_SHOW = 10.0               # owner: 10..20 above the tube, worst case
BOLT_Z = 6.0                   # cocked bolt centre, ahead of the slot's rear end
STROKE = _ovr("JEZZAIL_STROKE", 200.0)      # GUESS
SPRING_N = _ovr("JEZZAIL_SPRING_N", 150.0)  # GUESS
MU = 0.3

# rail (cross-section)
WALL_X = (9.0, 15.0)           # wall, |x|
LIP_X = 6.0                    # lips from the wall in to |x| = LIP_X
RAIL_H = 12.0
LIP_T = 3.0
RAIL_SEG = 2                   # print sections
SCREW_PITCH = 45.0
NOTCH_DEPTH = 3.5

# carriage
CLR = 0.3
FOOT_HW = WALL_X[0] - 0.4
WAIST_HW = LIP_X - 0.2
BODY_TOP = 26.0
STRUT_SLOT_HW = 5.8
TS_HW = 2.2                    # tail / trigger slot
GRIP = (17.2, 28.0, 85.0)      # width (flats), depth, height
TONGUE = (2.4, 34.0, 5.4)      # thickness (y), free length, width (x)
TOOTH_L = 4.0
OVERTRAVEL = 2.5

# strut
STRUT_DEG = 40.0
BIAS = 2.0                     # push line past the axle, turning the strut up (release side)
PIVOT_Y = 4.5
BAND = 10.0
STRUT_T = 11.0                 # in the 12 mm slot
BRG = (8.0, 5.0, 2.5)          # 625: radius, width, bore radius
HUB_R = 3.8
TAIL_T = 4.0
TAIL_TOP = 21.0

# trigger
TRIG_PIV = (-16.0, 23.0)       # (dz from the strut axle, y): the arm runs over the tail
NOSE_ENGAGE = 2.0
SQUEEZE = 12.0                 # blade-top travel

BED = 256.0
NAME = "jezzail_rail_handle"
OUT_DIR = os.path.join(REPO, "exports", NAME)

V = App.Vector
O = V(0, 0, 0)
VX, VY, VZ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ---------------------------------------------------------------- derived
br = BOLT_D / 2
y_tube = BOLT_TOP - BOLT_SHOW
a = math.radians(STRUT_DEG)
uz, uy = math.cos(a), math.sin(a)          # along the strut, towards the axle
nz, ny = -math.sin(a), math.cos(a)         # across it, back and up
Cz, Cy = BOLT_Z + br, BOLT_TOP             # bolt top front edge
Rz, Ry = Cz + BRG[0] * uz, Cy + BRG[0] * uy  # bearing centre
L = (PIVOT_Y - Cy + BIAS * ny) / uy
Pz, Py = Cz + L * uz - BIAS * nz, PIVOT_Y  # strut axle
PIV = V(0, Py, Pz)
TPz, TPy = Pz + TRIG_PIV[0], TRIG_PIV[1]
TPIV = V(0, TPy, TPz)
body_z = (Pz - 62.0, Pz + 18.0)
foot_z = (Pz - 50.0, Pz + 14.0)
grip_z = body_z[0] + 4 + GRIP[1] / 2
rail_z = (body_z[0] - 12.0, body_z[1] + STROKE + 6.0)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def yz_prism(pts, x0, t):
    w = Part.makePolygon([V(x0, y, z) for z, y in pts] + [V(x0, pts[0][1], pts[0][0])])
    return Part.Face(w).extrude(V(t, 0, 0))


def xcyl(r, y, z, x0, x1):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), VX)


def ycyl(r, x, z, y0, y1):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), VY)


def rot(shape, piv, deg):
    s = shape.copy()
    s.rotate(piv, VX, deg)                 # + : y -> z (up-front ends move forward-down... see checks)
    return s


def move(shape, dz=0.0, dy=0.0):
    s = shape.copy()
    s.translate(V(0, dy, dz))
    return s


def clash(p, q):
    return p.common(q).Volume


# ---------------------------------------------------------------- strut
def SP(s, t):
    return (Cz + s * uz + t * nz, Cy + s * uy + t * ny)


hw = STRUT_T / 2
strut = yz_prism([SP(BRG[0], -BAND / 2), SP(BRG[0], BAND / 2), SP(L, BAND / 2), SP(L, -BAND / 2)], -hw, STRUT_T)
strut = strut.fuse(xcyl(BRG[0] + 0.4, Ry, Rz, -hw, hw))                       # fork round the bearing
strut = strut.cut(box(-10, 10, RAIL_H - LIP_T - CLR - 0.3, 60, Pz - 20.0, Pz + 20.0))  # under the waist
strut = strut.cut(box(-10, 10, RAIL_H - LIP_T - CLR - 1.5, 60, Pz - 20.0, Pz - 1.0))   # room to turn up
strut = strut.fuse(xcyl(HUB_R, Py, Pz, -hw, hw))                              # hub on the axle
strut = strut.fuse(box(-TAIL_T / 2, TAIL_T / 2, Py, TAIL_TOP, Pz - 3.0, Pz + 3.0))  # tail
strut = strut.cut(xcyl(BRG[0] + 0.6, Ry, Rz, -BRG[1] / 2 - 0.2, BRG[1] / 2 + 0.2))  # bearing pocket
strut = strut.cut(xcyl(BRG[2] + 0.1, Ry, Rz, -10, 10))                        # M5 through the bearing
strut = strut.cut(xcyl(2.1, Py, Pz, -10, 10))                                 # M4
strut = strut.removeSplitter()
bearing = xcyl(BRG[0], Ry, Rz, -BRG[1] / 2, BRG[1] / 2).cut(xcyl(BRG[2], Ry, Rz, -5, 5))

# ---------------------------------------------------------------- trigger
nose_z0 = Pz + 3.0 + 0.1
trig = box(-TAIL_T / 2, TAIL_T / 2, TAIL_TOP + 0.5, BODY_TOP - 0.5, TPz - 3, nose_z0 + 5)   # arm over the tail
trig = trig.fuse(box(-TAIL_T / 2, TAIL_T / 2, TAIL_TOP - NOSE_ENGAGE, BODY_TOP - 0.5, nose_z0, nose_z0 + 5))
trig = trig.fuse(xcyl(3.5, TPy, TPz, -TAIL_T / 2, TAIL_T / 2))
blade_z = (grip_z + GRIP[1] / 2 + SQUEEZE + 1.0, grip_z + GRIP[1] / 2 + SQUEEZE + 7.0)
trig = trig.fuse(box(-TAIL_T / 2, TAIL_T / 2, TPy, BODY_TOP + 2, TPz - 3, blade_z[1]))
trig = trig.fuse(box(-4.0, 4.0, BODY_TOP + 2, BODY_TOP + GRIP[2] - 15, blade_z[0], blade_z[1]))
trig = trig.cut(xcyl(1.6, TPy, TPz, -10, 10)).removeSplitter()

# ---------------------------------------------------------------- carriage (cocked)
foot = box(-FOOT_HW, FOOT_HW, CLR, LIP_T * 0 + (RAIL_H - LIP_T) - CLR, foot_z[0], foot_z[1])
waist = box(-WAIST_HW, WAIST_HW, RAIL_H - LIP_T - CLR - 0.01, RAIL_H + CLR + 0.01, foot_z[0], foot_z[1])
body = box(-FOOT_HW, FOOT_HW, RAIL_H + CLR, BODY_TOP, body_z[0], body_z[1])
gw, gd, gh = GRIP
ell = Part.Ellipse(V(0, 0, grip_z), 9.5, gd / 2) if False else None
grip = Part.makeCylinder(gd / 2, gh, V(0, BODY_TOP - 1, grip_z), VY)
grip.scale(1.0)
mat = App.Matrix()
mat.scale(9.5 / (gd / 2), 1, 1)
grip = Part.makeCylinder(gd / 2, gh, V(0, 0, 0), VY).transformGeometry(mat)
grip.translate(V(0, BODY_TOP - 1, grip_z))
grip = grip.common(box(-gw / 2, gw / 2, 0, 200, -100, 400))
carr = foot.fuse(waist).fuse(body).fuse(grip)
carr = carr.cut(box(-STRUT_SLOT_HW, STRUT_SLOT_HW, -1, RAIL_H - LIP_T - CLR, Pz - 36.0, foot_z[1] + 1))
carr = carr.cut(box(-TS_HW, TS_HW, RAIL_H - LIP_T - 1, BODY_TOP + 1, TPz - 5.5, Pz + 16.0))
carr = carr.cut(box(-TS_HW, TS_HW, BODY_TOP - 1, BODY_TOP + 3, TPz - 5.5, blade_z[1] + 2))
carr = carr.cut(xcyl(2.1, Py, Pz, -20, 20)).cut(xcyl(1.6, TPy, TPz, -20, 20))
# tongue on the right: root at the front, tab out behind the body, tooth into the rail notch
t_th, t_len, t_w = TONGUE
tz0 = body_z[0] - 8.0
tongue = box(FOOT_HW, FOOT_HW + t_w, RAIL_H + CLR, RAIL_H + CLR + t_th, tz0, body_z[0] + t_len)
root = box(FOOT_HW - 0.5, FOOT_HW + 0.01, RAIL_H + CLR, RAIL_H + CLR + t_th, body_z[0] + t_len - 6, body_z[0] + t_len)
tooth_z = (body_z[0] + 2.0, body_z[0] + 2.0 + TOOTH_L)
tooth = box(FOOT_HW + 1.0, FOOT_HW + t_w - 0.5, RAIL_H - NOTCH_DEPTH + 0.5, RAIL_H + CLR + 0.01,
            tooth_z[0], tooth_z[1])
carr_rigid = carr.removeSplitter()
carr = carr.fuse(tongue).fuse(root).fuse(tooth).removeSplitter()

# ---------------------------------------------------------------- rail
def rail_profile(z0, z1):
    r = box(-WALL_X[1], -WALL_X[0], 0, RAIL_H, z0, z1).fuse(box(WALL_X[0], WALL_X[1], 0, RAIL_H, z0, z1))
    r = r.fuse(box(-WALL_X[0], -LIP_X, RAIL_H - LIP_T, RAIL_H, z0, z1))
    r = r.fuse(box(LIP_X, WALL_X[0], RAIL_H - LIP_T, RAIL_H, z0, z1))
    return r


rail = rail_profile(*rail_z)
notch = box(WALL_X[0] - 0.01, WALL_X[1] + 0.01, RAIL_H - NOTCH_DEPTH, RAIL_H + 1,
            tooth_z[0] - OVERTRAVEL, tooth_z[1] + 0.05)
rail = rail.cut(notch)
n_scr = int((rail_z[1] - rail_z[0]) // SCREW_PITCH)
for i in range(n_scr + 1):
    z = rail_z[0] + 8 + i * (rail_z[1] - rail_z[0] - 16) / n_scr
    if notch.BoundBox.ZMin - 4 < z < notch.BoundBox.ZMax + 4:
        continue
    for xs in (-1, 1):
        x = xs * sum(WALL_X) / 2
        rail = rail.cut(ycyl(1.9, x, z, -1, RAIL_H + 1))
        rail = rail.cut(Part.makeCone(1.9, 3.6, 1.7, V(x, RAIL_H - 1.7, z), VY))
rail = rail.removeSplitter()
seg_len = (rail_z[1] - rail_z[0]) / RAIL_SEG
rail_parts = [rail.common(box(x0, x1, -10, 50, rail_z[0] + i * seg_len, rail_z[0] + (i + 1) * seg_len))
              for i in range(RAIL_SEG) for x0, x1 in ((-50, 0), (0, 50))]     # left and right strips

# ---------------------------------------------------------------- references
wood = box(-30, 30, y_tube, 0, -80, rail_z[1] + 30)
wood = wood.cut(box(-SLOT_W / 2, SLOT_W / 2, y_tube - 1, 1, BOLT_Z, rail_z[1] + 40))
wood = wood.cut(ycyl(SLOT_W / 2, 0, BOLT_Z, y_tube - 1, 1))


def bolt_at(z):
    return ycyl(br, 0, z, y_tube - 6, BOLT_TOP)


plunger = box(-17, 17, y_tube - 20, y_tube, -60, rail_z[1])
ax_m4 = xcyl(2.0, Py, Pz, -FOOT_HW, FOOT_HW)
ax_m3t = xcyl(1.5, TPy, TPz, -FOOT_HW, FOOT_HW)
ax_m5b = xcyl(BRG[2], Ry, Rz, -hw, hw)

# ---------------------------------------------------------------- checks
EPS = 1e-3
bolt = bolt_at(BOLT_Z - 0.05)
moving = strut.fuse(bearing)
th_sq = -math.degrees(math.atan2(SQUEEZE, BODY_TOP + GRIP[2] - 15 - TPy))   # blade top back
trig_sq = rot(trig, TPIV, th_sq)
run = bolt_at(BOLT_Z).fuse(box(-br, br, y_tube - 6, BOLT_TOP, BOLT_Z, BOLT_Z + 60))
th_free = None
for k in range(1, 61):
    if clash(rot(moving, PIV, k), run) < EPS:
        th_free = k
        break
free_ok = th_free is not None and all(
    max(clash(rot(strut, PIV, t), carr), clash(rot(strut, PIV, t), trig_sq), clash(rot(strut, PIV, t), rail),
        clash(rot(moving, PIV, t), wood)) < EPS for t in range(1, th_free + 1, 2))
travel = [d for d in range(0, int(STROKE) + 1, 20)]
# re-hook: sliding forward with the trigger squeezed, the strut swings up until the bearing clears the bolt top
th_over = next((k for k in range(1, 61) if rot(moving, PIV, k).BoundBox.YMin > BOLT_TOP + 0.5), None)
over_ok = th_over is not None and all(
    max(clash(rot(strut, PIV, t), carr), clash(rot(strut, PIV, t), trig_sq), clash(rot(strut, PIV, t), rail)) < EPS
    for t in range(1, th_over + 1, 2))
F_s = SPRING_N / math.cos(a)
r_tail = TAIL_TOP - NOSE_ENGAGE / 2 - Py
N_nose = F_s * BIAS / r_tail
F_finger = (MU * N_nose * (nose_z0 + 2.5 - TPz) + 0) / (BODY_TOP + GRIP[2] - 15 - TPy - 25)
up_force = SPRING_N * math.tan(a)
lip_len = foot_z[1] - foot_z[0]
q = up_force / (2 * lip_len)
lip_s = q * (WALL_X[0] - LIP_X) / 2 * 6 / LIP_T ** 2
t_strain = 3 * t_th * (NOTCH_DEPTH) / (2 * t_len ** 2)

checks = {
    "one solid each: 4 rail strips, carriage, strut, trigger":
        all(len(p.Solids) == 1 for p in rail_parts + [carr, strut, trig]),
    "cocked: no part hits another, the wood, the bolt or the plunger":
        max(clash(carr, rail), clash(carr, strut), clash(carr, trig), clash(strut, trig),
            clash(moving, bolt), clash(moving, wood), clash(carr, wood), clash(moving, plunger),
            clash(trig, rail)) < EPS,
    "bearing holds the bolt (bolt +1 mm forward clashes)": clash(bearing, bolt_at(BOLT_Z + 1.0)) > 0.3,
    "push line %.1f past the axle, towards release" % BIAS: BIAS > 0,
    "trigger nose holds the tail (strut +1 deg clashes the trigger)": clash(rot(strut, PIV, 1.0), trig) > 0.05,
    "squeezed trigger (%.1f deg) clear of the carriage" % th_sq: clash(trig_sq, carr) < EPS,
    "squeezed: nose clears the tail (strut free to turn)": clash(rot(strut, PIV, 3.0), trig_sq) < EPS,
    "shot: bolt runs free at %s deg of strut turn (<= 40)" % th_free: th_free is not None and th_free <= 40,
    "shot: turning that far hits nothing": free_ok,
    "re-hook: strut swings %s deg up, bearing over the bolt top, hits nothing" % th_over: over_ok,
    "rail holds the carriage down (carriage +1 up clashes the lips)": clash(move(carr_rigid, 0, 1.0), rail) > 1.0,
    "latch: tooth in the notch, carriage +1 forward clashes": clash(move(tooth, 1.0), rail) > 0.5,
    "latch: overtravel %.1f to the notch's rear wall" % OVERTRAVEL: clash(move(tooth, -OVERTRAVEL - 0.5), rail) > 0.1,
    "carriage slides the whole stroke (rigid part clear of the rail)":
        all(clash(move(carr_rigid, d), rail) < EPS and clash(move(strut, d), wood) < EPS for d in travel),
    "strut clear of the tube by >= 1": moving.BoundBox.YMin >= y_tube + 1.0,
    "lip bending %.1f MPa <= 10" % lip_s: lip_s <= 10,
    "tongue strain %.2f %% <= 1.5 (PLA; PETG better)" % (100 * t_strain): t_strain <= 0.015,
    "rail sections fit the bed": all(p.BoundBox.ZLength < BED - 10 for p in rail_parts),
    "carriage fits the bed": max(carr.BoundBox.YLength, carr.BoundBox.ZLength) < BED - 10,
}
report = [
    NAME,
    "  bolt                    : Ø%.0f (GUESS) top %.0f under the wood, %.0f above the tube; cocked %.0f ahead of the slot end"
    % (BOLT_D, -BOLT_TOP, BOLT_SHOW, BOLT_Z),
    "  rail                    : %.0f long, %d sections x (left, right strip), %.0f wide x %.0f, lips %.0f apart; ST3.5 every ~%.0f"
    % (rail_z[1] - rail_z[0], RAIL_SEG, 2 * WALL_X[1], RAIL_H, 2 * LIP_X, SCREW_PITCH),
    "  carriage                : foot %.1f wide under the lips, body %.0f long, grip %.0f x %.0f x %.0f"
    % (2 * FOOT_HW, body_z[1] - body_z[0], gw, gd, gh),
    "  strut                   : %.0f deg, %.1f from the bolt edge to the M4 axle, push line %.1f past it; 625 bearing on an M5 screw"
    % (STRUT_DEG, L, BIAS),
    "  shot                    : squeeze %.0f mm (%.1f deg), strut turns %s deg, bolt free" % (SQUEEZE, -th_sq, th_free),
    "  loads at %.0f N         : strut %.0f N, up on the lips %.0f N (%.1f MPa), nose %.0f N, finger ~%.1f N + return spring"
    % (SPRING_N, F_s, up_force, lip_s, N_nose, F_finger),
    "  volume                  : rail %.0f, carriage %.0f, strut %.1f, trigger %.1f cm3 (~%.0f g PLA)"
    % (rail.Volume / 1000, carr.Volume / 1000, strut.Volume / 1000, trig.Volume / 1000,
       (rail.Volume + carr.Volume + strut.Volume + trig.Volume) / 1000 * 1.24),
]
for k, v in checks.items():
    report.append("  [%s] %s" % ("OK " if v else "FAIL", k))
print("\n".join(report))

# ---------------------------------------------------------------- output
os.makedirs(OUT_DIR, exist_ok=True)
if NAME in App.listDocuments():
    App.closeDocument(NAME)
doc = App.newDocument(NAME)
g_print = doc.addObject("App::DocumentObjectGroup", "Print")
g_buy = doc.addObject("App::DocumentObjectGroup", "Purchased")
g_ref = doc.addObject("App::DocumentObjectGroup", "Reference")


def add(name, shape, group, color, transp=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    group.addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    return o


printed = []
for i, p in enumerate(rail_parts):
    printed.append(add("Rail_%d%s" % (i // 2 + 1, "LR"[i % 2]), p, g_print, (0.30, 0.45, 0.70)))
printed.append(add("Carriage", carr, g_print, (0.85, 0.45, 0.15)))
printed.append(add("Strut", strut, g_print, (0.90, 0.75, 0.20)))
printed.append(add("Trigger", trig, g_print, (0.20, 0.60, 0.30)))
add("Bearing_625", bearing, g_buy, (0.6, 0.6, 0.65))
add("Axle_M4", ax_m4, g_buy, (0.4, 0.4, 0.45))
add("Axle_M3_trigger", ax_m3t, g_buy, (0.4, 0.4, 0.45))
add("Axle_M5_bearing", ax_m5b, g_buy, (0.4, 0.4, 0.45))
add("Ref_stock", wood, g_ref, (0.85, 0.72, 0.50), 60)
add("Ref_bolt", bolt_at(BOLT_Z), g_ref, (0.25, 0.25, 0.3))
add("Ref_plunger", plunger, g_ref, (0.95, 0.95, 0.95), 70)
add("Ref_strut_shot", rot(moving, PIV, th_free or 20), g_ref, (0.90, 0.75, 0.20), 70)
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")


def to_print(s, how):
    s = s.copy()
    if how == "rail":                       # tops down
        s.rotate(O, VX, -90)                 # +y -> -z
    elif how == "side":                      # -x face down
        s.rotate(O, VY, -90)
    s.translate(V(-s.BoundBox.XMin, -s.BoundBox.YMin, -s.BoundBox.ZMin))
    return s


doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
Part.export(printed, os.path.join(OUT_DIR, NAME + ".step"))
import MeshPart
out = [(to_print(p, "rail"), "jezzail_rail_%d%s.stl" % (i // 2 + 1, "LR"[i % 2])) for i, p in enumerate(rail_parts)]
out += [(to_print(carr, "side"), "jezzail_carriage.stl"), (to_print(strut, "side"), "jezzail_strut.stl"),
        (to_print(trig, "side"), "jezzail_trigger.stl")]
for shp, fn in out:
    MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.02, AngularDeflection=0.1).write(os.path.join(OUT_DIR, fn))
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("written to", OUT_DIR)
