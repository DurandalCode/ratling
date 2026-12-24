# -*- coding: utf-8 -*-
"""
Jezzail trigger and sear, v1 (recessed bolt: the bolt never reaches the wood surface).

Side project: a spring-and-plunger launcher that throws a tennis ball. A steel
bolt goes radially (vertical) through the plunger; it runs in a SLOT_W slot cut
along the top of the wooden stock, its top BOLT_DEPTH below the wood surface,
and it sticks BOLT_STICK out of the plunger. Nothing on the surface can touch it:
whatever holds it reaches down into the slot. This file is the trigger: a sear
that holds the bolt at the rear of the slot, a trigger the finger pulls, and a
saddle that carries both, screwed onto the stock around the rear of the slot.

Parts (printed):
  saddle .. one block screwed onto the stock top (5 x ST3.5 wood screws, radial),
            left and right cheeks over the slot joined behind it. Carries the
            sear pin (Ø4 steel rod across both cheeks) and, on the right, the
            trigger under a roof.
  sear .... a pendulum plate SEAR_T thick (fills the slot), hanging from the pin
            6 mm above the wood. Its tooth reaches down the slot in front of the
            bolt's top end; its tail runs forward over the slot to the trigger
            nose. The pin is AHEAD of the tooth (tilt SEAR_TILT): the bolt pushed
            back during cocking swings the tooth up and back over it, the bolt
            pushing forward swings it forward, through the bottom of its arc and
            up off the bolt. So cocking and release turn the sear opposite ways,
            and the trigger only has to block release.
  trigger . a bell crank on a vertical axle (M4 screw through the saddle roof
            into the wood): the nose lies over the sear tail tip and blocks it;
            the arm runs out to the right and a blade hangs down the right flank
            for the index finger. Pulling the blade back swings the nose forward
            off the tail; the bolt then swings the sear away by itself. The nose
            top is chamfered: on the next cocking the tail comes down from above,
            cams the nose forward and slips under it.

Cocking is by a RAMROD through the muzzle (the jezzail is a muzzle loader): push
the plunger back until the sear clicks, pull the rod out, put the ball in. Nothing
the hand holds is in the slot or rides forward on the shot, and the sear can fill
the slot (a hook in the slot would share 10 mm with the sear: two 4 mm blades).

Cycle:
  1. after a shot the sear rests at S_N (a light extension spring Q->A centres
     it there): tooth down in the slot, tail above the trigger nose.
  2. ramrod pushes the plunger back; the bolt pushes the tooth back and up, the
     tail comes down past the nose (chamfer pushes the trigger aside), the bolt
     passes under the tooth.
  3. the spring drops the tooth in front of the bolt; the tail stops under the
     nose (s = 0). Let go: the bolt moves forward onto the tooth: cocked.
  4. pull the blade: the nose leaves the tail, the bolt swings the sear forward
     past the bottom of its arc and goes. The spring brings the sear back to S_N.

Model axes: z forward (muzzle), y up, x to the right; the stock axis is z, the
slot is centred on x = 0 and ends at z = 0 (its rear end). Built cocked.

Print: saddle roof down (the stock seat faces up), sear flat on its side, trigger
top face down (the blade and the axle sleeve stand up). No supports.

GUESSES (owner to measure): stock Ø at the slot, slot length, bolt Ø, tooth
engagement, tube ID, the spring force (strength and trigger pull only).
Overrides via globals, prefix JEZZAIL_:
    JEZZAIL_STOCK_D = 80.0; JEZZAIL_BOLT_DEPTH = 32.0; JEZZAIL_BOLT_STICK = 10.0
    exec(open(REPO + '/jezzail/trigger_sear.py').read())
"""

import math
import os

import FreeCAD as App
import Part

try:
    REPO
except NameError:
    try:
        REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        REPO = os.path.expanduser("~/ratling")

V = App.Vector
G = globals()
import time as _time
_T0 = _time.time()


def _tick(m):
    if G.get("JEZZAIL_PROFILE"):
        print("[t %6.1f] %s" % (_time.time() - _T0, m), flush=True)


# ---------------------------------------------------------------- parameters
STOCK_D = G.get("JEZZAIL_STOCK_D", 80.0)        # GUESS: stock Ø at the slot (round assumed)
BOLT_DEPTH = G.get("JEZZAIL_BOLT_DEPTH", 32.0)  # owner: wood surface -> bolt top
BOLT_STICK = G.get("JEZZAIL_BOLT_STICK", 10.0)  # owner: bolt out of the plunger, 10..20 (worst case)
BOLT_D = G.get("JEZZAIL_BOLT_D", 8.0)           # GUESS: M8
SLOT_W = G.get("JEZZAIL_SLOT_W", 10.0)          # owner
SLOT_LEN = G.get("JEZZAIL_SLOT_LEN", 210.0)     # GUESS: stroke 200 + bolt
TUBE_OD = G.get("JEZZAIL_TUBE_OD", 40.0)        # owner, coaxial with the stock
TUBE_ID = G.get("JEZZAIL_TUBE_ID", 36.0)        # GUESS
SPRING_F = G.get("JEZZAIL_SPRING_F", 150.0)     # GUESS: main spring at full cock, N
MU = 0.3                                        # PLA on steel / PLA, dry
PLUNGER_R = 17.0                                # plunger head <= Ø34: the slab under the bolt

EPS = 0.01                                      # mm3: "no clash"
CLR = 0.5                                       # running clearance, per side

# sear
SEAR_T = SLOT_W - 0.8                           # plate thickness: the slot less 0.4 a side
ENGAGE = 5.0                                    # tooth bites the top 5 of the bolt's free 10
PIVOT_UP = 6.0                                  # sear pin above the wood surface
SEAR_TILT = 15.0                                # pin ahead of the tooth: deg from vertical
Z_CATCH = 21.0                                  # tooth catch face at rest (slot end at 0)
TOOTH_W = 10.0                                  # tooth, along z
TOOTH_ROOT = 4.0                                # straight tooth above the bolt top, then the tongue widens
TONGUE_W = 18.0                                 # tongue at the wood surface, along z
BOSS_R = 9.0
PIN_D = 4.0                                     # Ø4 steel rod
REAR_ARM_DEG = 30.0                             # spring arm, up-back from the pin
Q_R = 14.0                                      # spring hole on the arm
TAIL_L = 50.0                                   # pin -> tail tip end, along z
TAIL_Y = (2.0, 9.0)                             # tail tip above the wood surface
S_N = 16.0                                      # spring centre: sear forward 16 deg (tail above the nose)
A_R = 36.0                                      # spring anchor from the pin, on the S_N line
EXT_L0, EXT_K, EXT_T0 = 18.0, 0.15, 0.5         # extension spring Ø4 x 18: N/mm, initial tension N

# trigger
X_A = 14.0                                      # trigger axle, right of the slot centre
NOSE_OVERLAP = 2.5                              # nose over the tail tip, along z
TRIG_T = 5.0
TRIG_W = 14.0
TRIG_BOSS_R = 6.5
SLEEVE_R = 4.5                                  # axle sleeve down to the wood (the trigger rides on it)
BLADE_GAP = 6.0                                 # blade inner face off the stock flank
BLADE_W = 6.0
BLADE_LOW = 34.0                                # blade bottom below the wood surface (3 o'clock on Ø80)
T_MAX = 18.0                                    # trigger pull stop, deg
ROOF = 4.0
TSPRING_DX = 12.0                               # trigger spring from the axle, behind the arm
TSPRING_L, TSPRING_K, TSPRING_PRE = 12.0, 0.4, 4.0   # Ø6 x 16 compression spring, installed 12

# saddle
SADDLE_X = (-27.5, 31.0)
Z_REAR = -18.0
SCREW_D, SCREW_HEAD_D, SCREW_SEAT, SCREW_LEN = 3.5, 7.5, 5.0, 16.0   # ST3.5 x 16 pan head
AXLE_LEN = 40.0                                 # M4 x 40 trigger axle into the wood

BED = 256.0
NAME = "jezzail_trigger_sear"
OUT_DIR = os.path.join(REPO, "exports", NAME)

# ---------------------------------------------------------------- derived
Y_S = STOCK_D / 2                       # wood surface over the slot
y_bt = Y_S - BOLT_DEPTH                 # bolt top
y_pl = y_bt - BOLT_STICK                # plunger surface under the bolt
y_B = y_bt - ENGAGE                     # tooth bottom, rear corner
y_P = Y_S + PIVOT_UP
z_t = Z_CATCH
z_P = z_t + (y_P - y_B) * math.tan(math.radians(SEAR_TILT))
R_B = (y_P - y_B) / math.cos(math.radians(SEAR_TILT))   # tooth bottom: arc about the pin
z_te = z_P + TAIL_L                     # tail tip end
y_tl, y_tt = Y_S + TAIL_Y[0], Y_S + TAIL_Y[1]
R_BOLT = BOLT_D / 2
z_c = z_t - R_BOLT - 0.02               # cocked: bolt rests on the catch face
TRIG_Y0 = y_tt + 0.02
TRIG_Y1 = TRIG_Y0 + TRIG_T
TOP = TRIG_Y1 + CLR + ROOF
z_a = z_te - NOSE_OVERLAP + TRIG_W / 2  # trigger axle z (the arm is centred on it)
z_n0 = z_te - NOSE_OVERLAP              # nose rear edge
BLADE_X0 = Y_S + BLADE_GAP
X_RIGHT_END = BLADE_X0 + BLADE_W


def yz(y, z, x=0.0):
    return V(x, y, z)


def face_yz(pts, x):
    return Part.Face(Part.makePolygon([yz(y, z, x) for y, z in pts] + [yz(pts[0][0], pts[0][1], x)]))


def arc_pt(phi_deg, r):
    """Point at angle phi from straight down (+ forward) about the sear pin."""
    p = math.radians(phi_deg)
    return (y_P - r * math.cos(p), z_P + r * math.sin(p))


def fuse_faces(faces):
    """2D union of coplanar faces: fast 2D fuse, else extrude, fuse, keep the face back on the plane."""
    f2 = faces[0].fuse(faces[1:]).removeSplitter()
    if len(f2.Faces) == 1:
        return f2.Faces[0]
    n = faces[0].normalAt(0, 0)
    p0 = faces[0].Vertexes[0].Point
    solid = faces[0].extrude(n).fuse([f.extrude(n) for f in faces[1:]]).removeSplitter()
    on = [f for f in solid.Faces if abs((f.CenterOfMass - p0).dot(n)) < 1e-6
          and abs(abs(f.normalAt(0, 0).dot(n)) - 1) < 1e-9]
    if len(on) != 1:
        raise RuntimeError("2D union gave %d faces" % len(on))
    return on[0]


# ---------------------------------------------------------------- sear profile (y-z), plane x = x0
def sear_face(x0):
    phi_B = -SEAR_TILT
    zF = z_t + TOOTH_W
    phi_F = math.degrees(math.asin((zF - z_P) / R_B))
    B, F0 = arc_pt(phi_B, R_B), arc_pt(phi_F, R_B)
    M = arc_pt((phi_B + phi_F) / 2, R_B)
    y_tr = y_bt + TOOTH_ROOT
    tan_t = math.tan(math.radians(SEAR_TILT))
    poly = [B, (y_tr, z_t), (y_P, z_t + (y_P - y_tr) * tan_t), (y_P, z_P + 6.0),
            (Y_S, z_t + TONGUE_W), (y_tr, zF), F0]
    edges = [Part.LineSegment(yz(*a, x0), yz(*b, x0)).toShape() for a, b in zip(poly, poly[1:])]
    edges.append(Part.Arc(yz(*F0, x0), yz(*M, x0), yz(*B, x0)).toShape())
    tongue = Part.Face(Part.Wire(edges))
    boss = Part.Face(Part.Wire(Part.makeCircle(BOSS_R, yz(y_P, z_P, x0), V(1, 0, 0))))
    a = math.radians(REAR_ARM_DEG)
    u = (math.sin(a), -math.cos(a))                      # (dy, dz) up-back
    n = (math.cos(a), math.sin(a))
    L = Q_R + 5.0
    arm = face_yz([(y_P + 5 * n[0], z_P + 5 * n[1]), (y_P + 5 * n[0] + L * u[0], z_P + 5 * n[1] + L * u[1]),
                   (y_P - 5 * n[0] + L * u[0], z_P - 5 * n[1] + L * u[1]), (y_P - 5 * n[0], z_P - 5 * n[1])], x0)
    tail = face_yz([(y_P - 9, z_P), (y_tl, z_te - 8), (y_tl, z_te), (y_tt, z_te), (y_tt, z_te - 8),
                    (y_P + 9, z_P + 10), (y_P + 9, z_P)], x0)
    return fuse_faces([tongue, boss, arm, tail])


a_arm = math.radians(REAR_ARM_DEG)
Q0 = (y_P + Q_R * math.sin(a_arm), z_P - Q_R * math.cos(a_arm))


def rot_yz(p, s):
    """Rotate a (y, z) point about the pin by sear angle s (deg, + = forward / release)."""
    a = math.radians(-s)
    dy, dz = p[0] - y_P, p[1] - z_P
    return (y_P + dy * math.cos(a) - dz * math.sin(a), z_P + dy * math.sin(a) + dz * math.cos(a))


qn = rot_yz(Q0, S_N)
un = ((qn[0] - y_P) / Q_R, (qn[1] - z_P) / Q_R)
A_PT = (y_P + A_R * un[0], z_P + A_R * un[1])           # spring anchor pin

sear_prof = sear_face(-SEAR_T / 2)
sear = sear_prof.extrude(V(SEAR_T, 0, 0))
sear = sear.cut(Part.makeCylinder(PIN_D / 2 + 0.15, 40, V(-20, y_P, z_P), V(1, 0, 0)))
sear = sear.cut(Part.makeCylinder(1.5, 40, V(-20, Q0[0], Q0[1]), V(1, 0, 0)))
sear = sear.removeSplitter()


def sear_at(s):
    c = sear.copy()
    c.rotate(V(0, y_P, z_P), V(1, 0, 0), -s)
    return c


_tick('trigger')
# ---------------------------------------------------------------- trigger
def trig_face(y0, c=0.0):
    r = Part.Face(Part.makePolygon([V(-4.0, y0, z_n0), V(X_RIGHT_END, y0, z_n0), V(X_RIGHT_END, y0, z_n0 + TRIG_W),
                                    V(-4.0, y0, z_n0 + TRIG_W), V(-4.0, y0, z_n0)]))
    b = Part.Face(Part.Wire(Part.makeCircle(TRIG_BOSS_R, V(X_A, y0, z_a), V(0, 1, 0))))
    f = fuse_faces([r, b])
    return f.makeOffset2D(c) if c > 0 else f


y_sleeve0 = math.sqrt((Y_S) ** 2 - (X_A - SLEEVE_R) ** 2) + 0.5    # just above the wood under the sleeve
trigger = trig_face(TRIG_Y0).extrude(V(0, TRIG_T, 0))
trigger = trigger.fuse([
    Part.makeBox(BLADE_W, TRIG_Y0 - (Y_S - BLADE_LOW), TRIG_W, V(BLADE_X0, Y_S - BLADE_LOW, z_n0)),
    Part.makeCylinder(SLEEVE_R, TRIG_Y0 - y_sleeve0 + 0.1, V(X_A, y_sleeve0, z_a), V(0, 1, 0))])
cham = face_yz([(TRIG_Y0 + 1.0, z_n0 - 0.01), (TRIG_Y1 + 0.01, z_n0 - 0.01),
                (TRIG_Y1 + 0.01, z_n0 + TRIG_T - 1.0)], -5.0).extrude(V(SLEEVE_R + 5.0 + 0.5, 0, 0))
trigger = trigger.cut(cham)
trigger = trigger.cut(Part.makeCylinder(2.2, 100, V(X_A, 0, z_a), V(0, 1, 0))).removeSplitter()


def trig_at(t):
    c = trigger.copy()
    c.rotate(V(X_A, 0, z_a), V(0, 1, 0), t)
    return c


_tick('sweeps')
# ---------------------------------------------------------------- sweeps
S_FIRE = None   # set after the release angle is known


def sear_sweep_faces(c, s0, s1, step=1.5):
    base = sear_prof.makeOffset2D(c) if c > 0 else sear_prof
    out, s = [], s0
    while True:
        f = base.copy()
        f.rotate(V(0, y_P, z_P), V(1, 0, 0), -s)
        out.append(f)
        if s >= s1:
            break
        s = min(s + step, s1)
    return fuse_faces(out)


def trig_sweep(c, t0, t1, y0, h, step=1.0):
    base = trig_face(y0, c)
    out, t = [], t0
    while True:
        f = base.copy()
        f.rotate(V(X_A, 0, z_a), V(0, 1, 0), t)
        out.append(f)
        if t >= t1:
            break
        t = min(t + step, t1)
    return fuse_faces(out).extrude(V(0, h, 0))


# tooth clears the bolt top going forward (rear corner on the arc) and going back (front corner)
s_clear_est = SEAR_TILT + math.degrees(math.acos((y_P - y_bt - CLR) / R_B))
phi_F0 = math.degrees(math.asin((z_t + TOOTH_W - z_P) / R_B))
s_cock_est = -(phi_F0 + math.degrees(math.acos((y_P - y_bt - CLR) / R_B)))
S_FIRE = s_clear_est + 6.0
S_MIN = s_cock_est - 4.0

# ---------------------------------------------------------------- reference: stock, tube, plunger, bolt
z_ref0, z_ref1 = -80.0, SLOT_LEN + 60.0
slot_box = Part.makeBox(SLOT_W, Y_S + 2 - (TUBE_ID / 2 - 6), SLOT_LEN, V(-SLOT_W / 2, TUBE_ID / 2 - 6, 0))
stock = Part.makeCylinder(Y_S, z_ref1 - z_ref0, V(0, 0, z_ref0), V(0, 0, 1)).cut(
    Part.makeCylinder(TUBE_OD / 2, z_ref1 - z_ref0 + 2, V(0, 0, z_ref0 - 1), V(0, 0, 1))).cut(slot_box)
tube = Part.makeCylinder(TUBE_OD / 2, z_ref1 - z_ref0, V(0, 0, z_ref0), V(0, 0, 1)).cut(
    Part.makeCylinder(TUBE_ID / 2, z_ref1 - z_ref0 + 2, V(0, 0, z_ref0 - 1), V(0, 0, 1))).cut(slot_box)
plunger_slab = Part.makeBox(2 * PLUNGER_R, 15.0, z_ref1 - z_ref0, V(-PLUNGER_R, y_pl - 15.0, z_ref0))


def bolt_at(z, x=0.0):
    return Part.makeCylinder(R_BOLT, y_bt - y_pl + 5, V(x, y_pl - 5, z), V(0, 1, 0))


def bolt_sweep(z0, z1, x=0.0):
    h = y_bt - y_pl + 5
    return Part.makeBox(BOLT_D, h, z1 - z0, V(x - R_BOLT, y_pl - 5, z0)).fuse(
        [bolt_at(z0, x), bolt_at(z1, x)])

_tick('saddle')
# ---------------------------------------------------------------- saddle
saddle = Part.makeBox(SADDLE_X[1] - SADDLE_X[0], TOP, z_P + 14 - Z_REAR, V(SADDLE_X[0], 0, Z_REAR)).fuse(
    Part.makeBox(SADDLE_X[1] - SLOT_W / 2, TOP, z_a + 20 - (z_P + 13), V(SLOT_W / 2, 0, z_P + 13)))
saddle = saddle.cut(Part.makeCylinder(Y_S, z_ref1 - z_ref0, V(0, 0, z_ref0), V(0, 0, 1)))
sear_cut = sear_sweep_faces(CLR, S_MIN, S_FIRE)
sear_cut.translate(V(-(SLOT_W - SEAR_T) / 2, 0, 0))
sear_cut = sear_cut.extrude(V(SLOT_W, 0, 0))
trig_pocket = trig_sweep(CLR, 0.0, T_MAX, 0.0, TRIG_Y1 + CLR)


def spring_line_faces():
    out = []
    s = S_MIN
    while s <= S_FIRE + 1e-6:
        q = rot_yz(Q0, s)
        dy, dz = A_PT[0] - q[0], A_PT[1] - q[1]
        L = math.hypot(dy, dz)
        ny, nz = -dz / L * 3.0, dy / L * 3.0
        out.append(face_yz([(q[0] + ny, q[1] + nz), (A_PT[0] + ny, A_PT[1] + nz),
                            (A_PT[0] - ny, A_PT[1] - nz), (q[0] - ny, q[1] - nz)], -3.0))
        out.append(Part.Face(Part.Wire(Part.makeCircle(3.0, yz(A_PT[0], A_PT[1], -3.0), V(1, 0, 0)))))
        s += 5.0
    return fuse_faces(out).extrude(V(6.0, 0, 0))


def teardrop(r, length, base, axis):
    """Round hole plus a point toward model -y (flanks 52 deg): the hole's ceiling when the saddle prints roof down."""
    c = Part.makeCylinder(r, length, base, axis)
    k, tip = r / math.sqrt(2), 1.6 * r
    if axis.x:            # along x: profile in y-z
        tri = face_yz([(base.y - k, base.z - k), (base.y - tip, base.z), (base.y - k, base.z + k)], base.x)
    else:                 # along z: profile in x-y
        tri = Part.Face(Part.makePolygon([V(base.x - k, base.y - k, base.z), V(base.x, base.y - tip, base.z),
                                          V(base.x + k, base.y - k, base.z), V(base.x - k, base.y - k, base.z)]))
    return c.fuse(tri.extrude(axis * length))


x_ts = X_A + TSPRING_DX
y_ts = (TRIG_Y0 + TRIG_Y1) / 2
saddle = saddle.cut([sear_cut, trig_pocket, spring_line_faces(),
                     teardrop(PIN_D / 2, 120, V(-60, y_P, z_P), V(1, 0, 0)),
                     teardrop(1.5, 120, V(-60, A_PT[0], A_PT[1]), V(1, 0, 0)),
                     teardrop(3.4, TSPRING_L + 1.0, V(x_ts, y_ts, z_n0 - TSPRING_L), V(0, 0, 1)),
                     Part.makeCylinder(1.7, TOP + 2, V(X_A, -1, z_a), V(0, 1, 0))])

SCREWS = [(120.0, -10.0), (120.0, z_P + 6.0), (60.0, -10.0), (60.0, z_P + 6.0), (60.0, z_a + 13.0)]
screw_refs, rings, holes = [], [], []
for ang, zs in SCREWS:
    d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
    p0 = V(0, 0, zs)
    holes.append(Part.makeCylinder(SCREW_D / 2 + 0.15, SCREW_SEAT + 0.1, p0 + d * (Y_S - 0.05), d))
    holes.append(Part.makeCylinder(SCREW_HEAD_D / 2, 60, p0 + d * (Y_S + SCREW_SEAT), d))
    r_tip = Y_S + SCREW_SEAT - SCREW_LEN
    screw_refs.append((r_tip, Part.makeCylinder(SCREW_D / 2, SCREW_LEN, p0 + d * r_tip, d)))
    rings.append(Part.makeCylinder(SCREW_HEAD_D / 2 + 1.5, SCREW_SEAT - 0.6, p0 + d * (Y_S + 0.3), d).cut(
        Part.makeCylinder(SCREW_D / 2 + 0.2, SCREW_SEAT, p0 + d * (Y_S + 0.2), d)))
saddle = saddle.cut(holes).removeSplitter()

axle = Part.makeCylinder(2.0, AXLE_LEN, V(X_A, TOP - AXLE_LEN, z_a), V(0, 1, 0))
axle_tip_r = math.hypot(X_A, TOP - AXLE_LEN)
pin = Part.makeCylinder(PIN_D / 2, SADDLE_X[1] - SADDLE_X[0] - 2, V(SADDLE_X[0] + 1, y_P, z_P), V(1, 0, 0))
a_pin = Part.makeCylinder(1.5, 2 * 5.0 + 4, V(-7.0, A_PT[0], A_PT[1]), V(1, 0, 0))


_tick('checks')
# ---------------------------------------------------------------- checks
def clash(a, b, eps=EPS):
    return a.common(b).Volume > eps


def bis(f, a, b, n=13):
    """f(a) True, f(b) False: return the narrowed (a, b)."""
    for _ in range(n):
        m = (a + b) / 2
        if f(m):
            a = m
        else:
            b = m
    return a, b


checks = {}
notes = []
s0, t0 = sear_at(0.0), trig_at(0.0)

# parts
checks["saddle, sear, trigger: one solid each"] = all(len(p.Solids) == 1 for p in (saddle, sear, trigger))

# cocked state
for nm, a, b in (("sear / saddle", s0, saddle), ("trigger / saddle", t0, saddle), ("sear / trigger", s0, t0),
                 ("sear / stock", s0, stock), ("sear / tube", s0, tube), ("sear / plunger", s0, plunger_slab),
                 ("trigger / stock", t0, stock), ("saddle / stock", saddle, stock),
                 ("sear pin / sear", pin, s0), ("axle / trigger", axle, t0), ("spring anchor pin / sear", a_pin, s0)):
    checks["cocked: no clash " + nm] = not clash(a, b)
for xb in (-1.0, 0.0, 1.0):
    checks["cocked: bolt (x %+.0f) rests on the tooth, no clash" % xb] = not clash(bolt_at(z_c, xb), s0)
    checks["cocked: bolt (x %+.0f) 1 mm forward clashes the tooth (held)" % xb] = clash(bolt_at(z_c + 1, xb), s0, 1.0)
checks["cocked: sear 1 deg forward clashes the trigger nose (blocked)"] = clash(sear_at(1.0), t0, 0.5)

_tick('trigger stops')
# trigger stops
t_rest = bis(lambda t: not clash(trig_at(t), saddle), 0.0, -6.0)[1] if clash(trig_at(-6.0), saddle) else -6.0
t_stop = bis(lambda t: not clash(trig_at(t), saddle), 0.0, T_MAX + 6.0)[1] if clash(trig_at(T_MAX + 6), saddle) else T_MAX + 6
checks["trigger rest stop within 3 deg of the model (spring side)"] = -3.0 < t_rest <= 0.0
checks["trigger pull stop exists (<= T_MAX + 3)"] = t_stop <= T_MAX + 3.0

_tick('release: tooth')
# release: tooth clears the bolt path, trigger lets the sear go
fwd = [bolt_sweep(z_c, z_c + 80.0, xb) for xb in (-1.0, 0.0, 1.0)]
fwd_all = fwd[0].fuse(fwd[1:])
s_clear = bis(lambda s: clash(sear_at(s), fwd_all), 0.0, S_FIRE)[1] if not clash(sear_at(S_FIRE), fwd_all) else None
checks["fire: sear forward to S_FIRE clears the bolt path (x -1..+1, 80 mm)"] = s_clear is not None
if s_clear is None:
    s_clear = S_FIRE
s_list = [1.0 + 2.0 * i for i in range(int((S_FIRE - 1.0) / 2.0) + 1)] + [S_FIRE]


def trig_blocks(t):
    tt = trig_at(t)
    return any(clash(sear_at(s), tt) for s in s_list)


t_rel = bis(trig_blocks, 0.0, t_stop)[1] if not trig_blocks(t_stop - 0.2) else None
checks["fire: trigger short of its stop lets the sear swing free to S_FIRE"] = t_rel is not None
if t_rel is None:
    t_rel = t_stop
checks["fire: release at least 1 deg before the pull stop"] = t_rel <= t_stop - 1.0


def sweep_solid(s0_, s1_):
    return sear_sweep_faces(0.0, s0_, s1_, 1.5).extrude(V(SEAR_T, 0, 0))


_tick('cocking (ramrod')
# cocking (ramrod pushes the bolt back)
z_start = z_P + R_B + R_BOLT + 2.0
contact, z_latch, s_min_c, jam, trig_ok, pts = False, None, S_N, False, True, []
z = z_start
while z >= R_BOLT + 0.5:
    b = bolt_at(z)
    if not contact:
        contact = clash(b, sear_at(S_N))
    if contact:
        if clash(b, sear_at(S_MIN)):
            jam = True
            break
        sz = bis(lambda s: clash(b, sear_at(s)), S_N, S_MIN)[1] if clash(b, sear_at(S_N)) else S_N
        if z + R_BOLT < z_t and not any(clash(b, sear_at(s_min_c * (1 - k / 6.0))) for k in range(7)):
            z_latch = z                     # bolt behind the catch face: the spring swings the tooth down to 0
            break
        s_min_c = min(s_min_c, sz)
        pts.append((z, sz))
    z -= 1.0
checks["cocking: bolt pushes the tooth up and back, never jams (sear >= S_MIN)"] = contact and not jam
checks["cocking: tooth drops in front of the bolt (latches) before the slot end"] = z_latch is not None
if z_latch is None:
    z_latch = R_BOLT + 0.5
gap = z_t - (z_latch + R_BOLT)
checks["cocking: overtravel gap catch face - bolt >= 0.5"] = gap >= 0.5
checks["cocking: bolt rear clear of the slot end at the latch point"] = not clash(bolt_at(z_latch), stock)
s_pass = [S_N - 2.0 * i for i in range(int((S_N - s_min_c) / 2.0) + 1)] + [s_min_c]
for s in s_pass:
    ss = sear_at(s)
    if not any(not clash(ss, trig_at(t)) for t in [0.0] + [2.0 * k for k in range(1, int(t_stop / 2) + 1)]):
        trig_ok = False
checks["cocking: tail passes the nose at every sear angle (trigger yields within its stop)"] = trig_ok
s_first = None
s = S_N
while s >= s_min_c:
    cm = sear_at(s).common(t0)
    if cm.Volume > EPS:
        s_first, com = s, cm.Solids[0].CenterOfMass if cm.Solids else cm.BoundBox.Center
        break
    s -= 0.5
checks["cocking: tail meets the nose on its chamfer (cams the trigger forward)"] = (
    s_first is not None and com.y > TRIG_Y0 + 0.3 and com.z < z_n0 + TRIG_T - 1.0)

_tick('whole swing')
# whole swing: sear never touches wood, tube, plunger, saddle; trigger stays off the stock
sw = sweep_solid(min(s_min_c, 0.0) - 0.5, S_FIRE)
sw.translate(V(0, 0, 0))
for nm, o in (("saddle", saddle), ("stock (slot end)", stock), ("tube", tube), ("plunger (10 under the bolt top)", plunger_slab)):
    checks["sear swing %.0f..%.0f deg: no clash %s" % (min(s_min_c, 0.0) - 0.5, S_FIRE, nm)] = not clash(sw, o)
tsw = trig_sweep(0.0, 0.0, t_stop - 0.3, TRIG_Y0, TRIG_T)
checks["trigger swing 0..stop: no clash saddle"] = not clash(tsw, saddle)
checks["trigger at its stop: blade clear of the stock"] = not clash(trig_at(t_stop - 0.1), stock)
checks["sear at S_N (after a shot): tooth back in the bolt path"] = clash(bolt_sweep(z_c, z_c + 40.0), sear_at(S_N), 1.0)
checks["sear at S_N: tail clear of the trigger at rest"] = not clash(sear_at(S_N), t0)
checks["bolt full stroke clear of saddle and trigger"] = not clash(bolt_sweep(z_latch, SLOT_LEN - R_BOLT), saddle.fuse(t0))


_tick('sear spring (extension')
# sear spring (extension, Q on the sear arm -> pin A on the saddle)
def spring_torque(s):
    q = rot_yz(Q0, s)
    dy, dz = A_PT[0] - q[0], A_PT[1] - q[1]
    L = math.hypot(dy, dz)
    T = EXT_T0 + EXT_K * max(L - EXT_L0, 0.0)
    tx = (q[0] - y_P) * (T * dz / L) - (q[1] - z_P) * (T * dy / L)
    return -tx, L, T                            # + pushes the sear forward (+s)


tq = {s: spring_torque(s) for s in (s_min_c, 0.0, S_N, S_FIRE)}
checks["sear spring: lifts the tail onto the nose at rest (+ torque at 0)"] = tq[0.0][0] > 0
checks["sear spring: drops the tooth after cocking (+ torque at the cocking extreme)"] = tq[s_min_c][0] > 0
checks["sear spring: brings the sear back after a shot (- torque at S_FIRE)"] = tq[S_FIRE][0] < 0
checks["sear spring stays stretched over the whole swing"] = all(v[1] >= EXT_L0 for v in tq.values())

# screws and axles
for (r_tip, scr), ring, (ang, zs) in zip(screw_refs, rings, SCREWS):
    tag = "screw %.0f deg z %.0f" % (ang, zs)
    checks[tag + ": tip >= 1 mm off the tube"] = r_tip >= TUBE_OD / 2 + 1.0
    checks[tag + ": solid plastic round the seat"] = saddle.common(ring).Volume >= 0.97 * ring.Volume
    checks[tag + ": not in the slot"] = not clash(scr, slot_box)
checks["trigger axle M4 x %.0f: tip >= 1 mm off the tube" % AXLE_LEN] = axle_tip_r >= TUBE_OD / 2 + 1.0
checks["ramrod Ø%.0f passes the plug lip Ø36 and the tube ID" % 25.0] = 25.0 + 4.0 <= min(36.0, TUBE_ID)

_tick('print orientation')
# ---------------------------------------------------------------- print orientation
def to_print(shp, axis, ang):
    c = shp.copy()
    c.rotate(V(0, 0, 0), axis, ang)
    bb = c.optimalBoundingBox()           # BoundBox is loose on curved faces: the STL would float
    c.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    return c


saddle_p = to_print(saddle, V(1, 0, 0), -90)    # roof down
trigger_p = to_print(trigger, V(1, 0, 0), -90)  # top face down
sear_p = to_print(sear, V(0, 1, 0), -90)        # flat on its side
for nm, p in (("saddle", saddle_p), ("sear", sear_p), ("trigger", trigger_p)):
    checks["%s STL fits the bed, lowest point z = 0" % nm] = (
        max(p.BoundBox.XLength, p.BoundBox.YLength) <= BED - 10 and abs(p.optimalBoundingBox().ZMin) < 1e-3)

# ---------------------------------------------------------------- numbers
y_ct = (y_B + y_bt) / 2
T_s = SPRING_F * (y_P - y_ct)
l_t = (z_n0 + z_te) / 2 - z_P
N_nose = T_s / l_t
r_n = math.hypot(X_A - 0.0, z_a - (z_n0 + z_te) / 2)
R_f = BLADE_X0 + BLADE_W / 2 - X_A
T_tsp = TSPRING_K * TSPRING_PRE * TSPRING_DX
F_finger = (MU * N_nose * r_n + T_tsp) / R_f
travel = R_f * math.sin(math.radians(t_rel))
travel_stop = R_f * math.sin(math.radians(t_stop))


def W(b, h):
    return b * h * h / 6.0


sig_tongue = SPRING_F * (Y_S - y_ct) / W(SEAR_T, TONGUE_W)
sig_tooth = SPRING_F * (y_bt + TOOTH_ROOT - y_ct) / W(SEAR_T, TOOTH_W)
sig_tail = T_s / W(SEAR_T, 18.0)
sig_nose = N_nose * (X_A - TRIG_BOSS_R - 0.0) / W(TRIG_W, TRIG_T)
mass = (saddle.Volume + sear.Volume + trigger.Volume) / 1000 * 1.24

report = [
    NAME + "  (recessed bolt: top %.0f under the wood, %.0f out of the plunger)" % (BOLT_DEPTH, BOLT_STICK),
    "  stock Ø%.0f (GUESS, round), slot %.0f x %.0f (length GUESS), tube %.0f/%.0f coaxial"
    % (STOCK_D, SLOT_W, SLOT_LEN, TUBE_OD, TUBE_ID),
    "  bolt Ø%.0f: top y %.1f (r %.1f from the axis%s), plunger surface y %.1f"
    % (BOLT_D, y_bt, y_bt, ", INSIDE the tube bore: the tube must be slotted too" if y_bt < TUBE_ID / 2 else "", y_pl),
    "  sear: plate %.1f thick in the slot; pin Ø%.0f at %.0f over the wood, z %.1f; tooth %.0f wide bites the top %.0f of the bolt"
    % (SEAR_T, PIN_D, PIVOT_UP, z_P, TOOTH_W, ENGAGE),
    "         tooth bottom: arc R %.1f about the pin, lowest y %.2f = %.2f above the plunger"
    % (R_B, y_P - R_B, y_P - R_B - y_pl),
    "         catch face z %.1f -> cocked bolt centre z %.2f (slot end z 0); latch at bolt z %.1f (overtravel %.1f, gap %.1f)"
    % (z_t, z_c, z_latch, z_c - z_latch, gap),
    "         usable stroke ~ %.0f of the %.0f slot" % (SLOT_LEN - R_BOLT - z_c, SLOT_LEN),
    "         swing: cocking down to %.1f deg, release clears the bolt at %.1f deg, cut swept to %.1f"
    % (s_min_c, s_clear, S_FIRE),
    "  trigger: axle M4 x %.0f at x %.0f z %.1f; nose over the tail %.1f; blade at x %.0f..%.0f down to y %.0f"
    % (AXLE_LEN, X_A, z_a, NOSE_OVERLAP, BLADE_X0, X_RIGHT_END, Y_S - BLADE_LOW),
    "           stops: rest %.1f deg, pull %.1f deg; release at %.1f deg = %.1f mm blade travel (stop %.1f mm)"
    % (t_rest, t_stop, t_rel, travel, travel_stop),
    "  trigger pull (spring %.0f N GUESS, mu %.1f):" % (SPRING_F, MU),
    "     sear torque  T = F (y_pin - y_contact) = %.0f x %.1f = %.0f N mm" % (SPRING_F, y_P - y_ct, T_s),
    "     on the nose  N = T / l_tail = %.0f / %.1f = %.0f N" % (T_s, l_t, N_nose),
    "     finger       F = (mu N r_nose + k x r_spring) / r_blade = (%.1f x %.0f x %.1f + %.0f) / %.1f = %.1f N"
    % (MU, N_nose, r_n, T_tsp, R_f, F_finger),
    "  stress (F %.0f N): tongue at the wood %.1f MPa, tooth root %.1f, sear at the pin %.1f, trigger nose %.1f"
    % (SPRING_F, sig_tongue, sig_tooth, sig_tail, sig_nose),
    "  sear spring Q->A: extension Ø4 x %.0f, %.2f N/mm, %.1f N initial; torque N mm / length / pull:" % (EXT_L0, EXT_K, EXT_T0),
]
for s, (t_, L_, T_) in tq.items():
    report.append("     s %6.1f deg: %+6.1f N mm, %.1f mm, %.2f N" % (s, t_, L_, T_))
report += [
    "  bought: Ø4 x %.0f steel rod (sear pin), Ø3 x 14 pin (spring anchor), M4 x %.0f screw + washer (trigger axle),"
    % (SADDLE_X[1] - SADDLE_X[0] - 2, AXLE_LEN),
    "          %d x ST3.5 x %.0f pan head, extension spring Ø4 x %.0f, compression spring Ø6 x 16 (trigger), ramrod Ø25 x 450 dowel"
    % (len(SCREWS), SCREW_LEN, EXT_L0),
    "  volume: saddle %.1f, sear %.1f, trigger %.1f cm3 (~%.0f g PLA solid)"
    % (saddle.Volume / 1000, sear.Volume / 1000, trigger.Volume / 1000, mass),
    "  print: saddle %.0f x %.0f x %.0f roof down; sear %.0f x %.0f x %.1f flat; trigger %.0f x %.0f x %.0f top down"
    % (saddle_p.BoundBox.XLength, saddle_p.BoundBox.YLength, saddle_p.BoundBox.ZLength,
       sear_p.BoundBox.XLength, sear_p.BoundBox.YLength, sear_p.BoundBox.ZLength,
       trigger_p.BoundBox.XLength, trigger_p.BoundBox.YLength, trigger_p.BoundBox.ZLength),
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
g_ref = doc.addObject("App::DocumentObjectGroup", "Reference")
objs = {}
for nm, shp in (("Saddle", saddle), ("Sear", s0), ("Trigger", t0)):
    o = doc.addObject("Part::Feature", nm)
    o.Shape = shp
    g_print.addObject(o)
    objs[nm] = o
refs = []
for nm, shp in (("Ref_stock", stock), ("Ref_tube", tube), ("Ref_bolt", bolt_at(z_c)),
                ("Ref_plunger_top", Part.makeBox(2 * PLUNGER_R, 10.0, 80.0, V(-PLUNGER_R, y_pl - 10.0, z_c - 20.0))),
                ("Ref_sear_pin", pin), ("Ref_trigger_axle", axle), ("Ref_anchor_pin", a_pin)) + tuple(
        ("Ref_screw_%d" % i, s_) for i, (_, s_) in enumerate(screw_refs)):
    o = doc.addObject("Part::Feature", nm)
    o.Shape = shp
    g_ref.addObject(o)
    refs.append(o)
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    objs["Saddle"].ViewObject.ShapeColor = (0.45, 0.42, 0.38)
    objs["Sear"].ViewObject.ShapeColor = (0.85, 0.45, 0.15)
    objs["Trigger"].ViewObject.ShapeColor = (0.20, 0.45, 0.75)
    for o in refs:
        o.ViewObject.Transparency = 60
    refs[0].ViewObject.ShapeColor = (0.55, 0.38, 0.22)
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
Part.export([objs["Saddle"], objs["Sear"], objs["Trigger"]], os.path.join(OUT_DIR, NAME + ".step"))
import MeshPart
for shp, fn in ((saddle_p, "jezzail_trigger_saddle.stl"), (sear_p, "jezzail_sear.stl"),
                (trigger_p, "jezzail_trigger.stl")):
    MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.02, AngularDeflection=0.1).write(os.path.join(OUT_DIR, fn))
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("written to", OUT_DIR)
