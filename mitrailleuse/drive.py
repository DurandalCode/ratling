# -*- coding: utf-8 -*-
"""
Mitrailleuse drive on its own: crank, slip clutch, stop, one volley a pull. 16 and 19 barrels (FreeCAD 1.0).

Everything between the crank's knob and the seat the valve head's face cam will bolt to, on a bench base, with a
drag drum in the cam's place. No valve is needed: this is what can be tried before they are measured. Taken out of
bench C (rotor_bench.py), whose core block and nipple rotor are dropped; this file does not run it. Frame: z up
along the rotor's axis towards the barrels, z = 0 the base's top; stator angles from +x, the rotor turns by +psi.

    crank -> 1:1 bevels -> layshaft -> slip clutch -> 15 : 75 -> rotor stack (stop disc, gear, cam seat)

    stop ......... a steel pin Ø4 in the stop lever drops into the stop disc's N notches. Trigger pulled: the pin is
                   out and the rotor turns. Let go: the pin rides the rim into the next notch, the crank slips.
    one volley ... the trigger arm drives the stop lever through a sprung coupling pin. Once a turn the trip cam under
                   the gear pushes it down, the lever's own spring drops the stop pin into home's notch: the rotor
                   stands at home with the trigger still held. Let go and pull again for the next volley. Pulled
                   again after a stop half-way, it finishes that volley and stops at home, never past it.

What differs from bench C, and why:

    rotor stack .. three M3 x 30 through stop disc, gear and seat carry the torque. Bench C sent it through a Ø8
                   shaft's 0.8 mm flat in printed D bores: 80-145 MPa on the plastic at the slip torque. The shaft
                   is a plain Ø8 rod now, it only centres. The bolts are not evenly spaced: one way to assemble.
    axial ........ shaft collars (bought, 8 x 16 x 8) at both ends. Bench C had nothing on top: the trip pushes the
                   gear up at its rim, and only the pushers held the stack down.
    16 and 19 .... the gear and the trip cam are the same part for both; the stop disc alone changes. Both trip the
                   same 10.2 deg before home, so both discs put home at the same place on the gear.
    trip cam ..... leading ramp 40 deg, trailing 60, dwell 1.5 mm; it trips 3.5 deg before it must have let go of the
                   push pin at home. At 30 / 45 and 2 mm, tripping mid-way between notches, the cam was already on a
                   released push pin on the step before home (19: 1.4 mm down, 0.6 of its 2 mm grip on the lever
                   left). Now that step is 2.4 deg (19) and 5.9 deg (16) off it. The trip costs 0.44 N m (was 0.30).
    bevel box .... prints on its side, +y up; its bearing seats and bores are teardrops (roofs 40 deg off the
                   vertical), the box 38 mm wide so the roofs stay 1.7 mm inside its face.
    M8 studs ..... layshaft and crank shaft are M8 studs, bevels and crank arm sit on them over a nut in a hex
                   pocket. Bench C held them by an M3 grub screw in plastic.
    slip clutch .. the spring's steel end slips before the upper rubber washer does, so only the lower washer counts
                   in full: a stronger spring (Ø16 on the M8 stud, 19 mm long when set).
    pivot ........ M4 x 45 through the base into a lock nut, the boss on a rib along the pin's load.
    trigger arm .. 80 mm to the finger, prints flat.

The button's force is not measured. The loads are worked out for valve_rotor.py's 15 / 25 / 40 N on its hold cam; the
clutch's nut covers that range, the parts are sized for 40 N.

Use: docs/test-plan.md, "Mitrailleuse drive, bench E".
    freecadcmd -c "REPO='$PWD'; exec(open('mitrailleuse/drive.py').read())"
DRIVE_LIBRARY = True before exec: build the parts, no report, no export.
Prints a report with [OK ] / [FAIL] checks and writes exports/mitrailleuse_drive/ (STEP, STL, FCStd).
"""

import importlib
import math
import os
import sys

import FreeCAD as App
import Part

try:
    REPO
except NameError:
    try:
        REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        REPO = os.path.expanduser("~/ratling")
try:
    DRIVE_LIBRARY
except NameError:
    DRIVE_LIBRARY = False
if REPO not in sys.path:
    sys.path.insert(0, REPO)
import ratling.geom as G
import ratling.fcview as FV
import ratling.gears as GR
import ratling.params as P
for _m in (G, FV, GR, P):
    importlib.reload(_m)
VR = {"__name__": "valve_rotor"}
exec(open(os.path.join(REPO, "mitrailleuse", "valve_rotor.py"), encoding="utf-8").read(), VR)

NAME = "mitrailleuse_drive"
OUT_DIR = os.path.join(REPO, "exports", NAME)
V = App.Vector
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
O = V(0, 0, 0)
cyl = G.cyl

# ---------------------------------------------------------------- parameters
BARRELS = (16, 19)
REF = 16                             # the trip cam sits on the gear for this one; the other's notches turn instead
BASE_T = 10.0                        # as the gun's head plate
BRG = (22.0, 8.0, 7.0)               # 608: OD, bore, width
SHAFT_D = 8.0
COLLAR = (16.0, 8.0)                 # bought shaft collar for Ø8: OD, width
HOUSING = (32.0, 60.0, 4.0, 34.0)    # shaft housing: tube Ø, flange Ø, flange thickness, height
HOUSING_BOLT = (24.0, (90.0, 210.0, 330.0))
SHIM = 1.0                           # 8 x 12 shim on a 608's inner race
STACK_BOLT = (12.0, (20.0, 140.0, 250.0))   # M3 x 30 through the stack: R, angles on the gear (uneven: one way)
STACK_L = 30.0
HUB_D = 32.0                         # stop disc's and gear's hubs, the cam seat
SEAT_T = 6.0                         # what bolts to the seat is this thick at the bolts
STOP = (30.0, 25.0, 6.0)             # stop disc: rim R, notch floor R, thickness
NOTCH_W = 4.8                        # mm at the pin's radius
PIN = (4.0, 27.0, 33.0)              # stop pin Ø, centre R in a notch, centre R on the rim side
PIN_ANG = 270.0
LEVER = (30.0, 80.0, 8.0, 6.0)       # pivot to pin, pivot to trigger, width, thickness
ARM_T = 6.0
COUPLE = 22.0                        # pivot to the coupling pin
TAB_AT = 28.0                        # pivot to the stop lever's tab that the arm rests on
PLUNGER = (3.0, 5.5, 10.0, 2.0)      # coupling pin, an M3 x 10 screw head down: Ø, head Ø, shank, up into the lever
PUSH_L = 13.0                        # push pin Ø3 over it
PL_BOSS = (10.0, 2.0, 6.8)           # the arm's boss under it: Ø, bottom z, bore (M8 grub at its end)
TRIP_D = 2.5                         # the trip cam pushes the push pin down this far
CAM_R = (45.0, 62.0)
CAM_RAMP = (40.0, 60.0)              # leading, trailing, deg. At 30 / 45 the released push pin met the ramp on the step before home
CAM_DWELL = 1.5
TRIP_MARGIN = 3.5                    # deg the cam lets go of the push pin before home
CAM_BOLT_R = 48.0                    # 2 x M3 x 12 countersunk from below, nuts sunk in the gear's top
PIVOT_WASHERS = 1.6                  # two M4 washers under the pivot bolt's head
PIVOT_L = 45.0
SPRING_LEVER = (0.5, 6.0, 20.0, 10)  # stop lever's spring: wire, OD, free length, active coils
SPRING_PL = (0.5, 6.0, 12.0, 6)      # coupling pin's
GEAR_M, GEAR_Z = 1.75, (15, 75)
GEAR_FACE = 8.0
Z_BOSS = 9.0                         # layshaft's lower 608: its top
SLIP = 1.3                           # slip torque over the most the rotor needs
SLIP_WASHER = (9.0, 22.0, 1.5)       # rubber: ID, OD, thickness
SLIP_SPRING = (16.0, 19.0)           # OD, set length
M8_NUT = (13.0, 6.5)
M8_THIN = 4.0                        # DIN 439
CRANK_R = VR["CRANK_R"]
BOX_W = 38.0                          # 32 let the bearing seats' roofs break out of its top side
DRUM = (40.0, 62.0)                  # cord drum R, index disc R
MU = 0.3                             # printed on steel, dry
MU_PIN = 0.2                         # greased steel pin on printed notch
MU_RUBBER = 0.4
MU_STEEL = 0.15                      # the slip spring's end
F_TRIG_MAX = 10.0                    # N on the finger
PRINT_G = 1.0e-3                     # g/mm3, printed at 60 %
STEEL_G = 7.85e-3

# ---------------------------------------------------------------- levels
z_hs = HOUSING[3]
z_stop0 = z_hs + SHIM
z_gear0 = z_stop0 + 10.0
z_seat = z_gear0 + GEAR_FACE + 6.0                    # the face cam (or the drum) stands here
z_drum1 = z_seat + 16.0
c_gear = GEAR_M * sum(GEAR_Z) / 2
LAY = (-c_gear, 0.0)
z_lev1, z_lev0 = z_hs, z_hs - LEVER[3]
z_arm1, z_arm0 = z_lev0, z_lev0 - ARM_T


def polar(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def rod(d, a, b):
    a, b = V(*a), V(*b)
    return Part.makeCylinder(d / 2, (b - a).Length, a, b - a)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def sector(r0, r1, z0, z1, a0, a1):
    s = Part.makeCylinder(r1, z1 - z0, V(0, 0, z0), Z, a1 - a0)
    if r0 > 0:
        s = s.cut(Part.makeCylinder(r0, z1 - z0 + 2, V(0, 0, z0 - 1), Z, a1 - a0))
    s.rotate(O, Z, a0)
    return s


def spur(z, z0):
    pts = GR.tooth_outline(z, GEAR_M, 1.0, 0.15)
    w = Part.makePolygon([V(x, y, 0) for x, y in pts] + [V(pts[0][0], pts[0][1], 0)])
    return Part.Face(w).extrude(V(0, 0, GEAR_FACE)).translated(V(0, 0, z0))


def ring(od, idia, a, b):
    return rod(od, a, b).cut(rod(idia, a, b))


def hex_x(af, x0, x1, z):
    """Hex pocket along x, its axis at (y 0, z)."""
    s = G.hex_prism(af, 0, x1 - x0)
    s.rotate(O, Y, 90)
    return s.translated(V(x0, 0, z))


def tear(d, a, b, up):
    """Bore from a to b with a pointed roof towards `up` (square to the bore), its faces 40 deg off the vertical:
    prints without supports that way (45 sits right on orient_check's limit)."""
    a, b, up = V(*a), V(*b), V(*up)
    ax = (b - a).normalize()
    up = (up - ax * up.dot(ax)).normalize()
    r, L, f = d / 2, (b - a).Length, math.radians(50.0)
    s = Part.makeCylinder(r, L).fuse(Part.Face(Part.makePolygon(
        [V(0, 0, 0), V(r * math.cos(f), r * math.sin(f), 0), V(r / math.cos(f), 0, 0), V(r * math.cos(f), -r * math.sin(f), 0),
         V(0, 0, 0)])).extrude(V(0, 0, L)))
    yy = ax.cross(up)
    m = App.Matrix(up.x, yy.x, ax.x, a.x, up.y, yy.y, ax.y, a.y, up.z, yy.z, ax.z, a.z, 0, 0, 0, 1)
    return _place(s, m)


def _place(s, m):
    s = s.copy()
    s.transformShape(m)
    return s


BOX_UP = (0, 1, 0)                   # the bevel box prints on its side, +y up


# ---------------------------------------------------------------- shaft housing
housing = cyl(HOUSING[0], 0, z_hs).fuse(cyl(HOUSING[1], 0, HOUSING[2]))
housing = housing.cut(cyl(BRG[0] + 0.2, -1, BRG[2])).cut(cyl(BRG[0] + 0.2, z_hs - BRG[2], z_hs + 1)).cut(cyl(14.0, -1, z_hs + 1))
hb_xy = [polar(HOUSING_BOLT[0], a) for a in HOUSING_BOLT[1]]
for p in hb_xy:
    housing = housing.cut(cyl(4.5, -1, HOUSING[2] + 1, *p))
housing = housing.removeSplitter()

# ---------------------------------------------------------------- stop lever, trigger arm, coupling pin
pin_xy = polar(PIN[1], PIN_ANG)
pivot = (pin_xy[0] + LEVER[0], pin_xy[1])
couple_xy = (pivot[0] + COUPLE, pivot[1])
trig_xy = (pivot[0] + LEVER[1], pivot[1])
phi_stop = math.degrees(math.asin((PIN[2] - PIN[1]) / LEVER[0]))
z_pl_top = z_lev0 + PLUNGER[3]
z_pp = z_pl_top + PUSH_L
z_pl_step = z_pl_top - PLUNGER[2]
ls_y0 = pin_xy[1] - math.sqrt(25.0 - 4.0)
LS_XY = (pin_xy[0] - 2.0, ls_y0 - SPRING_LEVER[2] + 4.0)


def about_pivot(s, a):
    return s.rotated(V(pivot[0], pivot[1], 0), Z, a)


def turn_pt(p, a, c=None):
    c = c or pivot
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (c[0] + ca * (p[0] - c[0]) - sa * (p[1] - c[1]), c[1] + sa * (p[0] - c[0]) + ca * (p[1] - c[1]))


def stop_lever_shape():
    py, w = pivot[1], LEVER[2]
    x_tab, y_tab = pivot[0] + TAB_AT, py - w / 2 - 0.3
    s = G.fuse_all([box(pin_xy[0] - 4, x_tab + 2, py - w / 2, py + w / 2, z_lev0, z_lev1),
                    cyl(12.0, z_lev0, z_lev1, *pivot), cyl(10.0, z_lev0, z_lev1, *pin_xy), cyl(9.0, z_lev0, z_lev1, *couple_xy),
                    box(x_tab - 2, x_tab + 2, y_tab - 4, py - w / 2, z_lev0, z_lev1),
                    box(x_tab - 2, x_tab + 2, y_tab - 4, y_tab, z_arm0 + 0.5, z_lev0)])
    s = s.cut(cyl(4.3, z_lev0 - 1, z_lev1 + 1, *pivot)).cut(cyl(PIN[0] - 0.1, z_lev0 - 1, z_lev1 + 1, *pin_xy))
    s = s.cut(cyl(PLUNGER[0] + 0.2, z_lev0 - 1, z_lev1 + 1, *couple_xy)).cut(
        Part.makeCone(PLUNGER[0] / 2 + 0.8, PLUNGER[0] / 2 + 0.1, 0.7, V(couple_xy[0], couple_xy[1], z_lev0)))
    return s.removeSplitter()


def trigger_arm_shape(x0, x1):
    """The arm along the lever's line; its boss holds the coupling pin's spring, its groove the push pin's end once
    the lever has gone back without it. The gun's arm is the same shape with another end."""
    py, w = pivot[1], LEVER[2]
    s = G.fuse_all([box(x0, x1, py - w / 2, py + w / 2, z_arm0, z_arm1), cyl(12.0, z_arm0, z_arm1, *pivot),
                    cyl(9.0, z_arm0, z_arm1, *couple_xy), cyl(PL_BOSS[0], PL_BOSS[1], z_arm0 + 0.01, *couple_xy)])
    s = s.cut(cyl(4.3, z_arm0 - 1, z_arm1 + 1, *pivot)).cut(cyl(PLUNGER[0] + 0.2, z_pl_step - 0.01, z_arm1 + 1, *couple_xy))
    s = s.cut(cyl(PL_BOSS[2], PL_BOSS[1] - 1, z_pl_step, *couple_xy))
    groove = [cyl(PLUNGER[0] + 0.6, z_arm1 - 1.0, z_arm1 + 1, *turn_pt(couple_xy, -a))
              for a in [k * (phi_stop + 2.0) / 12 for k in range(13)]]
    return s.cut(G.fuse_all(groove)).removeSplitter()


stop_lever = stop_lever_shape()
arm = trigger_arm_shape(pivot[0], trig_xy[0] + 5).fuse(                       # finger pad down: prints on its top face
    box(trig_xy[0] - 5, trig_xy[0] + 5, trig_xy[1] - LEVER[2] / 2 - 4, trig_xy[1] - LEVER[2] / 2, z_arm1 - 22, z_arm1)).removeSplitter()
stop_pin = cyl(PIN[0], z_lev0, z_stop0 + STOP[2], *pin_xy)
stop_lever_on, arm_on, stop_pin_on = (about_pivot(s, phi_stop) for s in (stop_lever, arm, stop_pin))


def coupler(a_arm=0.0, a_lev=0.0, down=0.0):
    """Coupling pin (arm at a_arm) and push pin (lever at a_lev), pushed down by `down`."""
    cp, cl = turn_pt(couple_xy, a_arm), turn_pt(couple_xy, a_lev)
    pl = cyl(PLUNGER[0], z_pl_step - down, z_pl_top - down, *cp).fuse(cyl(PLUNGER[1], z_pl_step - 3.0 - down, z_pl_step - down, *cp))
    return pl, cyl(PLUNGER[0], z_pl_top - down, z_pp - down, *cl)


plunger, push_pin = coupler()
pl_spring = G.spring(0, PL_BOSS[1] + 6.0, z_pl_step - 3.0, SPRING_PL[1], SPRING_PL[0], 5).translated(V(couple_xy[0], couple_xy[1], 0))
lever_spring = G.spring(0, 0, ls_y0 - LS_XY[1], SPRING_LEVER[1], SPRING_LEVER[0], 6)
lever_spring.rotate(O, X, 90)
lever_spring.translate(V(LS_XY[0], ls_y0, (z_lev0 + z_lev1) / 2))

# ---------------------------------------------------------------- phases: trip cam (common), notches (per N)
d_pin = math.degrees((PIN[0] / 2) / PIN[1])                    # the stop pin's half width, deg
w_notch = math.degrees(NOTCH_W / PIN[1])
play = w_notch - 2 * d_pin
cp_on = turn_pt(couple_xy, phi_stop)
R_pp, th_pp = math.hypot(*cp_on), math.degrees(math.atan2(cp_on[1], cp_on[0])) % 360
fp = math.degrees((PLUNGER[0] / 2) / R_pp)
z_dwell, z_cam_end = z_pp - TRIP_D, z_pp + 0.5
L_lead = (z_cam_end - z_dwell) / math.tan(math.radians(CAM_RAMP[0]))
L_trail = (z_cam_end - z_dwell) / math.tan(math.radians(CAM_RAMP[1]))
s_out = (TRIP_D - PLUNGER[3] - 0.2) / math.tan(math.radians(CAM_RAMP[0]))
home_req = 2 * fp + math.degrees((s_out + CAM_DWELL + L_trail) / R_pp)      # the cam past the pin after the trip
step = lambda n: 360.0 / n
trip_before = lambda n: home_req + TRIP_MARGIN                # deg before home: as late as the cam can let go in time,
                                                               # so the step before home is as far from the ramp as it gets
psi_trip = -trip_before(REF)                                   # the gear's angle at the trip, any N
HOME = {n: psi_trip + trip_before(n) for n in BARRELS}         # the gear's angle at home (0 for REF)
th_dw1 = th_pp - fp - psi_trip - math.degrees(s_out / R_pp)


def cam_z(g):
    s = math.radians(((g - th_dw1 + 180) % 360) - 180) * R_pp
    if 0 <= s <= L_lead:
        return z_dwell + s * math.tan(math.radians(CAM_RAMP[0]))
    if -CAM_DWELL <= s < 0:
        return z_dwell
    if -CAM_DWELL - L_trail <= s < -CAM_DWELL:
        return z_dwell + (-CAM_DWELL - s) * math.tan(math.radians(CAM_RAMP[1]))
    return None


def depression(psi, a_lev=phi_stop):
    """How far the cam holds the push pin down, gear at psi, lever at a_lev."""
    c = turn_pt(couple_xy, a_lev)
    th, h = math.degrees(math.atan2(c[1], c[0])), math.degrees((PLUNGER[0] / 2) / math.hypot(*c))
    zs = [z for z in (cam_z(th + h * k / 10.0 - psi) for k in range(-10, 11)) if z is not None]
    return max(0.0, z_pp - min(zs)) if zs else 0.0


def trip_cam_shape():
    g0 = th_dw1 - math.degrees((CAM_DWELL + L_trail) / R_pp)
    g1 = th_dw1 + math.degrees(L_lead / R_pp)
    wires, n = [], 40
    for i in range(n + 1):
        g = g0 + (g1 - g0) * i / n
        z = cam_z(g) if cam_z(g) is not None else z_cam_end
        c, s_ = math.cos(math.radians(g)), math.sin(math.radians(g))
        pts = [V(r * c, r * s_, zz) for r, zz in ((CAM_R[0], z), (CAM_R[1], z), (CAM_R[1], z_gear0), (CAM_R[0], z_gear0))]
        wires.append(Part.makePolygon(pts + [pts[0]]))
    cam = Part.makeLoft(wires, True, True)
    bolts = [polar(CAM_BOLT_R, (g0 + g1) / 2 + k * (g1 - g0) * 0.3) for k in (-1, 1)]
    for b in bolts:
        cam = cam.cut(cyl(3.4, z_dwell - 1, z_gear0 + 1, *b)).cut(Part.makeCone(3.3, 1.7, 1.6, V(b[0], b[1], z_dwell - 0.01)))
    return cam.removeSplitter(), bolts


trip_cam, cam_bolts = trip_cam_shape()

# ---------------------------------------------------------------- rotor stack
stack_xy = [polar(STACK_BOLT[0], a) for a in STACK_BOLT[1]]
z_head = z_stop0 + 3.4                                          # the bolts' heads sunk in the stop disc


def stack_holes(s, z0, z1):
    s = s.cut(cyl(P.SHAFT_BORE_D, z0 - 1, z1 + 1))
    for p in stack_xy:
        s = s.cut(cyl(3.3, z0 - 1, z1 + 1, *p))
    return s


def stop_disc_shape(n):
    s = cyl(2 * STOP[0], z_stop0, z_stop0 + STOP[2]).fuse(cyl(HUB_D, z_stop0, z_gear0))
    for i in range(n):
        lo = PIN_ANG - d_pin - HOME[n] + i * step(n)            # the trailing (low) face catches the pin
        s = s.cut(sector(STOP[1], STOP[0] + 1, z_stop0 - 1, z_stop0 + STOP[2] + 1, lo, lo + w_notch))
    s = stack_holes(s, z_stop0, z_gear0)
    for p in stack_xy:
        s = s.cut(cyl(6.2, z_stop0 - 1, z_head, *p))
    k = 1 if n == REF else 2                                    # which disc is it: one or two dimples on its hub's top
    for i in range(k):
        s = s.cut(cyl(2.0, z_gear0 - 0.8, z_gear0 + 1, *polar(12.0, 75.0 + 25.0 * i)))
    return s.removeSplitter()


stop_disc = {n: stop_disc_shape(n) for n in BARRELS}
gear = stack_holes(spur(GEAR_Z[1], z_gear0).fuse(cyl(HUB_D, z_gear0, z_seat)), z_gear0, z_seat)
for b in cam_bolts:
    gear = gear.cut(cyl(3.4, z_gear0 - 1, z_gear0 + GEAR_FACE + 1, *b)).cut(
        G.hex_prism(5.8, z_gear0 + GEAR_FACE - 3.0, z_gear0 + GEAR_FACE + 1, *b))
gear = gear.removeSplitter()
pinion = spur(GEAR_Z[0], z_gear0).cut(cyl(8.4, z_gear0 - 1, z_gear0 + GEAR_FACE + 1)).translated(V(LAY[0], LAY[1], 0))

# drag drum with the step scales, in the face cam's place; a mark comes to the pointer at each stop
PTR = 90.0
drum = G.fuse_all([cyl(2 * DRUM[1], z_seat, z_seat + 3.0), cyl(HUB_D + 8.0, z_seat, z_seat + SEAT_T), cyl(2 * DRUM[0], z_seat, z_drum1),
                   Part.makeCone(DRUM[0], DRUM[0] + 3.0, 3.0, V(0, 0, z_drum1 - 4.0)), cyl(2 * DRUM[0] + 6.0, z_drum1 - 1.0, z_drum1)])
drum = drum.cut(cyl(2 * DRUM[0] - 8.0, z_seat + SEAT_T, z_drum1 + 1))
drum = stack_holes(drum, z_seat, z_drum1)
SCALE_R = {16: (45.0, 52.0), 19: (54.0, 63.0)}
for n in BARRELS:
    for k in range(n):
        w = 3.0 if k == 0 else 1.0                              # home is the wide one
        m = box(SCALE_R[n][0], SCALE_R[n][1], -w / 2, w / 2, z_seat + 2.0, z_seat + 4.0)
        drum = drum.cut(m.rotated(O, Z, PTR - HOME[n] - k * step(n)))
drum = drum.cut(rod(6.0, (0, 0, z_seat + SEAT_T + COLLAR[1] / 2), (DRUM[0] + 5, 0, z_seat + SEAT_T + COLLAR[1] / 2))).removeSplitter()   # collar's grub

shaft_z = (-1.0 - COLLAR[1], z_seat + SEAT_T + COLLAR[1] + 1.0)
shaft = cyl(SHAFT_D, *shaft_z)
collars = G.fuse_all([cyl(COLLAR[0], -SHIM - COLLAR[1], -SHIM), cyl(COLLAR[0], z_seat + SEAT_T, z_seat + SEAT_T + COLLAR[1])]).cut(cyl(8.0, -50, 200))
stack_bolts = G.fuse_all([cyl(3.0, z_head, z_head + STACK_L, *p).fuse(cyl(5.5, z_head - 3.0, z_head, *p)).fuse(
    G.hex_prism(5.5, z_seat + SEAT_T, z_seat + SEAT_T + 2.4, *p)) for p in stack_xy])

# ---------------------------------------------------------------- layshaft, slip clutch
z_p1 = z_gear0 + GEAR_FACE
t_r = SLIP_WASHER[2]
z_ln = (z_gear0 - t_r - 5.0, z_gear0 - t_r)                     # nut under the pinion, on the spacer
z_ss = (z_p1 + t_r + 1.0, z_p1 + t_r + 1.0 + SLIP_SPRING[1])
z_nut1 = z_ss[1] + 1.0 + M8_NUT[1]                              # top of the nut that sets it
spacer_lay = cyl(12.0, Z_BOSS, z_ln[0], *LAY).cut(cyl(8.3, Z_BOSS - 1, z_ln[0] + 1, *LAY))
slip = G.fuse_all([cyl(13.0, z_ln[0], z_ln[1], *LAY), cyl(SLIP_WASHER[1], z_ln[1], z_gear0, *LAY),
                   cyl(SLIP_WASHER[1], z_p1, z_p1 + t_r, *LAY), cyl(16.0, z_p1 + t_r, z_ss[0], *LAY),
                   cyl(SLIP_SPRING[0], *z_ss, *LAY).cut(cyl(SLIP_SPRING[0] - 6, z_ss[0] - 1, z_ss[1] + 1, *LAY)),
                   cyl(16.0, z_ss[1], z_ss[1] + 1.0, *LAY), G.hex_prism(M8_NUT[0], z_ss[1] + 1.0, z_nut1, *LAY)])
z_lb = z_nut1 + 5.0
z_floor = (z_lb - 2.0, z_lb + BRG[2])


# ---------------------------------------------------------------- bevel pair, crank
def bevel(phase=0.0):
    """The selector's bevel gear (ratling.params), apex at the origin, hub towards +Z, an M8 nut in the hub."""
    g, info = GR.bevel_gear(P.BEVEL_MODULE, P.BEVEL_TEETH, P.BEVEL_FACE, P.BEVEL_HUB_D, P.BEVEL_HUB_L, 8.3,
                            P.BEVEL_BACKLASH, phase_deg=phase)
    return g.cut(G.hex_prism(M8_NUT[0] + 0.3, info["mount"] - M8_NUT[1] - 0.2, info["mount"] + 1)).removeSplitter(), info


bevel_print, BI = bevel()
z_apex = z_floor[1] + 0.5 + BI["mount"]
bev_lay = bevel_print.copy()
bev_lay.rotate(O, X, 180)
bev_lay.translate(V(LAY[0], LAY[1], z_apex))
bev_crank = bevel(180.0 / P.BEVEL_TEETH)[0]
bev_crank.rotate(O, Y, -90)
bev_crank.translate(V(LAY[0], LAY[1], z_apex))
x_hub = LAY[0] - BI["mount"]
x_b1 = (x_hub - 0.5 - BRG[2], x_hub - 0.5)
x_w1 = (x_b1[0] - 5.0, x_b1[1])
x_w2 = (x_w1[0] - 22.0, x_w1[0] - 11.0)
x_b2 = (x_w2[0], x_w2[0] + BRG[2])
x_arm = (x_w2[0] - 0.5 - 10.0, x_w2[0] - 0.5)
spacer_crank = ring(12.0, 8.3, (x_b2[1], 0, z_apex), (x_b1[0], 0, z_apex))
z_knob = z_apex - CRANK_R
crank = G.fuse_all([box(x_arm[0], x_arm[1], -10, 10, z_knob, z_apex), rod(24.0, (x_arm[0], 0, z_apex), (x_arm[1], 0, z_apex)),
                    rod(20.0, (x_arm[0], 0, z_knob), (x_arm[1], 0, z_knob)),
                    rod(16.0, (x_arm[0] - 45.0, 0, z_knob), (x_arm[1] - 1.0, 0, z_knob))])
crank = crank.cut(rod(8.3, (x_arm[0] - 1, 0, z_apex), (x_arm[1] + 1, 0, z_apex))).cut(
    hex_x(M8_NUT[0] + 0.3, x_arm[0] - 1, x_arm[0] + M8_NUT[1], z_apex)).removeSplitter()
lay_z = (Z_BOSS - BRG[2], z_apex - BI["small_end_z"] + M8_THIN + 0.5)
layshaft = cyl(8.0, *lay_z, *LAY)
crank_x = (x_arm[0], LAY[0] - BI["small_end_z"] + M8_THIN + 0.5)
crank_shaft = rod(8.0, (crank_x[0], 0, z_apex), (crank_x[1], 0, z_apex))
nuts_lay = G.fuse_all([G.hex_prism(M8_NUT[0], z_floor[1] + 0.5, z_floor[1] + 0.5 + M8_NUT[1], *LAY),
                       G.hex_prism(M8_NUT[0], z_apex - BI["small_end_z"], z_apex - BI["small_end_z"] + M8_THIN, *LAY)])
nuts_crank = G.fuse_all([hex_x(M8_NUT[0], x_hub, x_hub + M8_NUT[1], z_apex), hex_x(M8_NUT[0], x_arm[0], x_arm[0] + M8_NUT[1], z_apex),
                         hex_x(M8_NUT[0], LAY[0] - BI["small_end_z"], LAY[0] - BI["small_end_z"] + M8_THIN, z_apex)])
drive_nuts = nuts_lay.fuse(nuts_crank)

y0b = -BOX_W / 2
bevel_box = G.fuse_all([box(x_w2[0], LAY[0] + 17.0, y0b, -y0b, *z_floor), box(x_w1[0], x_w1[1], y0b, -y0b, z_floor[0], z_apex + 18.0),
                        box(x_w2[0], x_w2[1], y0b, -y0b, z_floor[0], z_apex + 18.0)])
cols_x = ((x_w2[0] + 10.0, x_w2[0] + 22.0), (LAY[0] - 33.0, LAY[0] - 21.0))
for c0, c1 in cols_x:
    bevel_box = bevel_box.fuse(box(c0, c1, y0b, -y0b, 0, z_floor[0]))
bevel_box = bevel_box.cut(tear(BRG[0] + 0.2, (LAY[0], 0, z_lb), (LAY[0], 0, z_floor[1] + 1), BOX_UP)).cut(
    tear(16.0, (LAY[0], 0, z_floor[0] - 1), (LAY[0], 0, z_lb + 0.01), BOX_UP))
bevel_box = bevel_box.cut(tear(BRG[0] + 0.2, (x_b1[0], 0, z_apex), (x_b1[1] + 1, 0, z_apex), BOX_UP)).cut(
    tear(BRG[0] + 0.2, (x_b2[0] - 1, 0, z_apex), (x_b2[1], 0, z_apex), BOX_UP)).cut(tear(14.0, (x_w2[0] - 1, 0, z_apex), (x_w1[1] + 1, 0, z_apex), BOX_UP))
col_bolts = [((c0 + c1) / 2, y) for c0, c1 in cols_x for y in (-9.0, 9.0)]
for p in col_bolts:                                              # M4 x 25 from under the base, cut their own thread
    bevel_box = bevel_box.cut(tear(3.6, (p[0], p[1], -1), (p[0], p[1], 22.0), BOX_UP))
bevel_box = bevel_box.removeSplitter()

# ---------------------------------------------------------------- base
X0, X1, Y0, Y1 = x_w2[0] + 4.0, pivot[0] + 54.0, LS_XY[1] - 10.0, 84.0
z_piv = z_arm0 - 0.5
base = G.fuse_all([box(X0, X1, Y0, Y1, -BASE_T, 0), cyl(32.0, -1, Z_BOSS, *LAY), cyl(12.0, -1, z_piv, *pivot),
                   box(pivot[0] - 14, pivot[0] + 14, pivot[1] - 6, pivot[1] + 1.5, -1, z_piv),      # rib along the pin's load
                   box(LS_XY[0] - 5, LS_XY[0] + 5, LS_XY[1] - 6, LS_XY[1], -1, z_lev1),            # lever spring's seat
                   box(pivot[0] + 35, pivot[0] + 45, pivot[1] + LEVER[2] / 2 + 14, pivot[1] + LEVER[2] / 2 + 20, -1, z_arm1 + 4)])   # arm spring's
ptr = Part.Face(Part.makePolygon([V(0, 69.5, -1), V(5, 76, -1), V(5, 82, -1), V(-5, 82, -1), V(-5, 76, -1), V(0, 69.5, -1)]))
base = base.fuse(ptr.extrude(V(0, 0, z_seat + 4.0)))             # the pointer
base = base.cut(rod(SPRING_LEVER[1] + 0.4, (LS_XY[0], LS_XY[1] - 2, (z_lev0 + z_lev1) / 2), (LS_XY[0], LS_XY[1] + 1, (z_lev0 + z_lev1) / 2)))
base = base.cut(cyl(20.0, -BASE_T - 1, 1))                       # the lower collar
for p in hb_xy:                                                  # M4 x 12, nuts from below
    base = base.cut(cyl(4.5, -BASE_T - 1, 1, *p)).cut(G.hex_prism(7.2, -BASE_T - 1, -4.0, *p))
base = base.cut(cyl(BRG[0] + 0.2, Z_BOSS - BRG[2], Z_BOSS + 1, *LAY)).cut(cyl(12.0, -BASE_T - 1, Z_BOSS, *LAY))
base = base.cut(cyl(4.3, -BASE_T - 1, z_piv + 1, *pivot)).cut(G.hex_prism(7.2, -BASE_T - 1, -4.5, *pivot))
for p in col_bolts:
    base = base.cut(cyl(4.5, -BASE_T - 1, 1, *p)).cut(cyl(8.0, -BASE_T - 1, -BASE_T + 4.2, *p))
corner = [(x, y) for x in (X0 + 8, X1 - 8) for y in (Y0 + 8, Y1 - 8)]
for p in corner:                                                 # to a board
    base = base.cut(cyl(5.0, -BASE_T - 1, 1, *p))
base = base.removeSplitter()
z_pb = z_lev1 + PIVOT_WASHERS
pivot_bolt = G.fuse_all([cyl(4.0, z_pb - PIVOT_L, z_pb, *pivot), cyl(7.0, z_pb, z_pb + 4.0, *pivot), cyl(9.0, z_lev1, z_pb, *pivot),
                         G.hex_prism(7.0, -9.5, -4.5, *pivot)])
brgs = G.fuse_all([ring(BRG[0], BRG[1], a, b) for a, b in (
    ((0, 0, 0), (0, 0, BRG[2])), ((0, 0, z_hs - BRG[2]), (0, 0, z_hs)),
    ((LAY[0], 0, Z_BOSS - BRG[2]), (LAY[0], 0, Z_BOSS)), ((LAY[0], 0, z_lb), (LAY[0], 0, z_lb + BRG[2])),
    ((x_b1[0], 0, z_apex), (x_b1[1], 0, z_apex)), ((x_b2[0], 0, z_apex), (x_b2[1], 0, z_apex)))])

# ---------------------------------------------------------------- checks
checks = []
check = lambda ok, text: checks.append((text, bool(ok)))
over = lambda a, b: a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.0
gap = lambda a, b: a.distToShape(b)[0]

PRINTED = [("stop_disc%d" % n, stop_disc[n], None, 1) for n in BARRELS] + [
    ("gear75", gear, None, 1), ("pinion15", pinion, None, 1), ("trip_cam", trip_cam, (X, 180), 1), ("shaft_housing", housing, None, 1),
    ("stop_lever", stop_lever, (X, 180), 1), ("trigger_arm", arm, (X, 180), 1), ("bevel20", bevel_print, None, 2),
    ("crank", crank, (Y, 90), 1), ("spacer_layshaft", spacer_lay, None, 1), ("spacer_crank", spacer_crank, (Y, 90), 1),
    ("bench_drum", drum, None, 1), ("bench_base", base, None, 1), ("bench_bevel_box", bevel_box, (X, 90), 1)]


def run_checks():
    bad = [nm for nm, s, _, _ in PRINTED if not G.single_solid(s)]
    check(not bad, "every printed part one solid%s" % (" (not: " + ", ".join(bad) + ")" if bad else ""))
    bb = base.BoundBox
    check(max(bb.XLength, bb.YLength) <= 250, "base %.0f x %.0f mm fits the 256 bed" % (bb.XLength, bb.YLength))

    # nothing runs into anything. Turning parts by their swept discs, levers in both positions.
    gear_sweep = cyl(2 * (GEAR_M * GEAR_Z[1] / 2 + GEAR_M) + 0.4, z_gear0, z_p1)
    cam_sweep = cyl(2 * CAM_R[1] + 0.6, z_dwell - 0.3, z_gear0 - 0.01).cut(cyl(2 * CAM_R[0] - 0.6, z_dwell - 1, z_gear0 + 1))
    rim = cyl(2 * STOP[0], z_stop0, z_stop0 + STOP[2])
    hub = cyl(HUB_D, z_stop0, z_seat)
    drum_sweep = cyl(2 * DRUM[1], z_seat, z_seat + 3).fuse(cyl(2 * DRUM[0] + 6, z_seat, z_drum1))
    lay_sweep = cyl(M8_NUT[0] / math.cos(math.pi / 6), z_ln[0], z_ln[1], *LAY).fuse(slip).fuse(cyl(16.0, z_ss[1] + 1, z_nut1, *LAY))
    r_c = max(math.hypot(y, z - z_apex) for y in (crank.BoundBox.YMin, crank.BoundBox.YMax) for z in (crank.BoundBox.ZMin, z_apex))
    crank_sweep = Part.makeCylinder(r_c, crank.BoundBox.XLength, V(crank.BoundBox.XMin, 0, z_apex), X)
    fixed = {"base": base, "housing": housing, "bevel box": bevel_box, "pivot bolt": pivot_bolt}
    levers = {"stop lever": stop_lever, "stop lever on": stop_lever_on, "arm": arm, "arm on": arm_on}
    turning = {"gear": gear_sweep, "trip cam": cam_sweep, "stop disc": rim, "hub": hub, "drum": drum_sweep, "clutch": lay_sweep,
               "crank": crank_sweep, "shaft collars": collars}
    clash, near = [], (99.0, "")
    pairs = [(a, b) for a in turning for b in list(fixed) + list(levers)] + [(a, b) for a in levers for b in ("base", "housing", "bevel box")]
    pairs += [("gear", "drum"), ("clutch", "drum"), ("clutch", "stop disc"), ("clutch", "trip cam"), ("trip cam", "hub")]
    allb = dict(fixed, **levers, **turning)
    for a, b in pairs:
        d = gap(allb[a], allb[b])
        if over(allb[a], allb[b]) > 0.5 or d < 0.25:
            clash.append("%s/%s" % (a, b))
        elif d < near[0]:
            near = (d, "%s to %s" % (a, b))
    check(not clash, "nothing that turns or swings meets anything%s; the closest %.1f mm (%s)"
          % (" (" + ", ".join(clash) + ")" if clash else "", near[0], near[1]))
    v_m, v_b = over(gear, pinion), over(bev_lay, bev_crank)
    check(v_m < 1.0 and v_b < 1.0, "gears %d / %d m%.2f at %.2f mm and bevels %d / %d m%.0f mesh without overlap (%.2f, %.2f mm3)"
          % (GEAR_Z + (GEAR_M, c_gear, P.BEVEL_TEETH, P.BEVEL_TEETH, P.BEVEL_MODULE, v_m, v_b)))
    d_n = min(gap(nuts_lay, nuts_crank), gap(nuts_lay, crank_shaft), gap(nuts_crank, layshaft), gap(layshaft, crank_shaft))
    check(d_n >= 1.0 and over(nuts_lay, bev_crank) + over(nuts_crank, bev_lay) < 0.01,
          "the two shafts' nuts and ends at the apex %.1f mm clear of each other and of the other bevel" % d_n)
    d_sb = min(gap(stack_bolts, s) for s in (housing, collars))
    tip = z_head + STACK_L - (z_seat + SEAT_T + 2.4)
    check(d_sb >= 0.5 and 0 <= tip <= 3, "stack bolts M3 x %.0f: %.1f mm clear of the housing and collars, %.1f past the nut" % (STACK_L, d_sb, tip))
    tip_c = z_dwell + 12.0 - (z_p1 - 3.0 + 2.4)
    check(-0.1 <= tip_c <= 0.6, "trip cam's M3 x 12 end flush in the nuts sunk in the gear (%.1f mm)" % tip_c)
    check(z_pb - PIVOT_L >= -BASE_T and z_pb + 4.0 <= z_dwell - 0.3, "pivot M4 x %.0f stays inside the base, its head %.1f mm under the trip cam"
          % (PIVOT_L, z_dwell - z_pb - 4.0))

    # stop and one volley a pull, per barrel count
    for n in BARRELS:
        st, h = step(n), HOME[n]
        disc = stop_disc[n]
        v_in = max(over(disc.rotated(O, Z, h + k * st), stop_pin) for k in range(n))
        v_back = max(over(disc.rotated(O, Z, h + k * st - play + 0.05), stop_pin) for k in (0, n // 2, n - 1))
        v_fwd = min(over(disc.rotated(O, Z, h + k * st + 0.5), stop_pin) for k in (0, n // 2, n - 1))
        v_mid = min(over(disc.rotated(O, Z, h + (k + 0.5) * st), stop_pin) for k in range(n))
        v_on = over(disc.rotated(O, Z, h + 0.5 * st), stop_pin_on)
        check(v_in < 0.02 and v_back < 0.02 and v_fwd > 0.05 and v_mid > 10 and v_on < 1e-3,
              "%d: the pin drops into every one of the %d notches, stops the disc on its low face, %.1f deg of play back;"
              " pulled, it is clear of the rim" % (n, n, play))
        # the cam the head will carry: no button on a ramp anywhere in the play
        rg = VR["ring"](n, VR["TANGENTIAL"], VR["RADIAL"], VR["WALL"])
        park = VR["detent"](VR["lobe_hold"](rg["pitch"]), rg["pitch"], n)
        m_park = math.degrees(park["clear"] / rg["R"])
        check(m_park >= play + 1.0, "%d: parked, valve_rotor's hold cam is %.1f deg off a ramp, the stop's play is %.1f" % (n, m_park, play))

        def volley(k0, let_go=None, d=0.05):
            """Trigger pulled at step k0 (0 is home), held, or let go at let_go steps: where the pin stops the rotor."""
            coupled, i, i1 = True, 0, int((n + 2) * st / d)
            while i < i1:
                a = k0 * st + i * d
                if let_go is not None and a >= let_go * st:
                    coupled = False
                if coupled and depression(h + a) >= PLUNGER[3] + 0.2 - 1e-6:
                    coupled = False
                off = (a + st / 2) % st - st / 2                 # from the nearest notch's stop position
                if not coupled and i > 0 and -play <= off <= 1e-6:
                    return round(a / st)
                i += 1
            return None
        held = [volley(k) for k in range(n)]
        freed = [volley(0, k + f) for k in range(n) for f in (0.1, 0.5, 0.8)]
        want = [min(n, k + 1) for k in range(n) for f in (0.1, 0.5, 0.8)]
        check(held == [n] * n and freed == want, "%d: held from home it stops after %s steps, held from any other step also at home;"
              " let go anywhere it stops on the next step (%d cases)" % (n, held[0], len(held) + len(freed)))
        tb = trip_before(n)
        first = next(i * 0.05 for i in range(-int(st * 20), 1) if depression(h + i * 0.05) >= PLUNGER[3] + 0.2 - 1e-6)
        lev = (0.0, phi_stop / 2, phi_stop)
        rest = max(depression(h + x, a) for x in (0.0, -play) for a in lev)
        k = 0.0
        while k < st and max(depression(h - st + k, a) for a in lev) == 0:
            k += 0.05
        m_prior, m_home = st - tb, tb - home_req
        check(abs(first + tb) < 0.1 and min(m_prior, m_home) >= 3.0 and rest == 0 and k >= 1.5,
              "%d: the trip comes %.1f deg before home (%.2f steps), %.1f after the last notch, the cam lets go %.1f before home;"
              " at home the push pin is free, on the last step the cam is %.1f deg from it, whatever the lever (>= 1.5)"
              % (n, tb, tb / st, m_prior, m_home, k))
        cam_t, cam_h = trip_cam.rotated(O, Z, psi_trip), trip_cam.rotated(O, Z, h)
        dt = depression(psi_trip)
        ok = over(cam_t, coupler(phi_stop, phi_stop, dt)[1]) < 0.05 and over(cam_t, coupler(phi_stop, phi_stop, dt - 0.3)[1]) > 0.01
        ok &= max(over(cam_h, coupler(a, a)[1]) for a in (0.0, phi_stop)) < 1e-3
        check(ok, "%d: the same in the solids: the cam has the push pin %.1f mm down at the trip, off it at home" % (n, dt))
    swing = 2 * COUPLE * math.sin(math.radians(phi_stop / 2))
    v_g = max(over(arm_on, coupler(phi_stop, a, TRIP_D)[1]) for a in [k * phi_stop / 6 for k in range(7)])
    v_c = over(stop_lever, plunger) + over(stop_lever_on, coupler(phi_stop, phi_stop)[0]) + over(arm, plunger)
    check(swing >= PLUNGER[0] + 1.2 and v_g < 0.05 and v_c < 0.05, "uncoupled, the lever's hole swings %.1f mm off the coupling pin,"
          " the push pin slides back in the arm's groove; coupled, the pin is free in both" % swing)

    # loads. Rotor torque from valve_rotor.py for the button forces it sweeps
    k_sp = lambda sp: 79000.0 * sp[0] ** 4 / (8 * (sp[1] - sp[0]) ** 3 * sp[3])
    ls_arm, ls_rest = pivot[0] - LS_XY[0], ls_y0 - LS_XY[1]
    f_ls0 = k_sp(SPRING_LEVER) * (SPRING_LEVER[2] - ls_rest)
    f_ls = f_ls0 + k_sp(SPRING_LEVER) * (PIN[2] - PIN[1]) * ls_arm / LEVER[0]
    pl_rest = z_pl_step - 3.0 - (PL_BOSS[1] + 6.0)
    f_v = k_sp(SPRING_PL) * (SPRING_PL[2] - pl_rest + TRIP_D) + MU * f_ls * ls_arm / COUPLE
    ta = math.tan(math.radians(CAM_RAMP[0]))
    t_trip = f_v * (ta + MU) / (1 - MU * ta) * R_pp / 1000
    ratio = GEAR_Z[1] / GEAR_Z[0]
    grip = (MU_RUBBER * (SLIP_WASHER[0] + SLIP_WASHER[1]) / 4 + MU_STEEL * (8.0 + SLIP_SPRING[0]) / 4) / 1000   # m per N of spring
    rows, worst = [], {}
    for n in BARRELS:
        rg = VR["ring"](n, VR["TANGENTIAL"], VR["RADIAL"], VR["WALL"])
        lobe = VR["lobe_hold"](rg["pitch"])
        for f in VR["FORCES"]:
            t = VR["torque"](lobe, rg["pitch"], n, f)[0]
            ts = max(SLIP * t, t + SLIP * t_trip)                # it must also get over the trip
            f_pin = ts * 1000 / PIN[1]
            row = dict(n=n, f=f, t=t, ts=ts, spring=ts / ratio / grip, knob=t * 1000 / ratio / CRANK_R, slip=ts * 1000 / ratio / CRANK_R,
                       pin=f_pin, trig=(MU_PIN * f_pin * LEVER[0] + f_ls * ls_arm) / LEVER[1])
            rows.append(row)
            for k, v in row.items():
                worst[k] = max(worst.get(k, 0), v)
    lines = ["    %d barrels, button %2.0f N: rotor %.2f N m, slips at %.2f; knob %.1f N turning, %.1f slipping; clutch spring %.0f N; pin %.0f N; trigger %.1f N"
             % (r["n"], r["f"], r["t"], r["ts"], r["knob"], r["slip"], r["spring"], r["pin"], r["trig"]) for r in rows]
    check(worst["trig"] <= F_TRIG_MAX, "trigger at most %.1f N (<= %.0f), %.0f mm of travel" % (worst["trig"], F_TRIG_MAX, (PIN[2] - PIN[1]) * LEVER[1] / LEVER[0]))
    s_bolt = worst["ts"] * 1000 / STACK_BOLT[0] / 3 / (3.0 * (STOP[2] - 3.4))
    check(s_bolt <= 15.0, "stack bolts: %.0f N m-3 at the slip torque, %.0f MPa on the stop disc's plastic (<= 15)" % (worst["ts"] * 1000, s_bolt))
    b2 = SHAFT_D ** 2 / 4 - (7.2 - SHAFT_D / 2) ** 2
    ft = worst["ts"] * 1000 / ratio / (GEAR_M * GEAR_Z[0] / 2)
    s_t = ft / (GEAR_FACE * GEAR_M * 0.29)
    check(s_t <= 15.0, "pinion teeth: %.0f N, %.0f MPa at the root (<= 15)" % (ft, s_t))
    s_piv = worst["pin"] * ((z_lev0 + z_lev1) / 2 - z_piv) / (math.pi * 3.14 ** 3 / 32)
    s_rib = worst["pin"] * (z_lev0 + z_lev1) / 2 / (7.5 * 28.0 ** 2 / 6)
    check(s_piv <= 430 and s_rib <= 10, "pivot: M4 bends to %.0f MPa (8.8, <= 430), its rib to %.0f (<= 10, across the layers)" % (s_piv, s_rib))

    # the pin has to fall into the notch while its play goes past
    m_lev = (stop_lever.Volume * PRINT_G + stop_pin.Volume * STEEL_G + push_pin.Volume * STEEL_G) / 1000
    a_pin = f_ls0 * ls_arm / LEVER[0] / m_lev                    # all the mass at the pin: slower than it is
    t_fall = math.sqrt(2 * 1.0e-3 / a_pin)
    w_max = math.radians(play) / t_fall * ratio / (2 * math.pi)
    need = max(VR["scheme"]("h", rg_, VR["lobe_hold"](rg_["pitch"]))["crank_hz"] for rg_ in
               [VR["ring"](n, VR["TANGENTIAL"], VR["RADIAL"], VR["WALL"]) for n in BARRELS])
    check(w_max >= 2.0 * need, "the pin is 1 mm into a notch in %.0f ms: good to %.1f crank turns/s, the volley needs %.2f"
          % (t_fall * 1000, w_max, need))
    # once the cam has the coupling pin out of the lever, the lever has to get off it before the cam lets go;
    # within the hole's chamfer the pin would find its way back in and the volley would run on
    off = PLUNGER[0] / 2 + 0.8 + 0.3 - PLUNGER[0] / 2               # chamfer at the hole's mouth, plus a little
    s_lev = LEVER[0] * 2 * math.asin(off / (2 * COUPLE))
    t_lev = math.sqrt(2 * s_lev * 1.0e-3 / a_pin)
    held = [p * 0.05 for p in range(-int(40 / 0.05), int(40 / 0.05)) if depression(psi_trip + p * 0.05) >= PLUNGER[3] + 0.2 - 1e-6]
    w_rot = 2.0 * need * 360.0 / ratio                             # deg/s, the rotor at twice the volley's crank
    t_hold = (max(held) - min(held)) / w_rot
    check(t_hold >= 2.0 * t_lev, "uncoupled, the lever is %.1f mm off the coupling pin in %.1f ms; the cam holds it out %.1f ms"
          " at twice the volley's crank (>= 2 x)" % (off, t_lev * 1000, t_hold * 1000))
    d_flat = 3 * worst["ts"] * 1000 / (10.0 * b2)
    return lines, dict(t_trip=t_trip, worst=worst, d_flat=d_flat, f_v=f_v)


if not DRIVE_LIBRARY:
    load_lines, L = run_checks()
    report = ["Mitrailleuse drive: crank, slip clutch, stop, one volley a pull; 16 and 19 barrels (bench E)",
              "  common to both: everything but the stop disc (home sits %.2f deg apart on the gear)" % (HOME[16] - HOME[19]),
              "  cam seat z %.0f, Ø%.0f, 3 x M3 x %.0f on R%.0f at %s deg; what bolts there is %.0f mm thick at the bolts"
              % (z_seat, HUB_D, STACK_L, STACK_BOLT[0], " / ".join("%.0f" % a for a in STACK_BOLT[1]), SEAT_T),
              "  bought: rod Ø8 x %.0f; M8 stud %.0f (layshaft) and %.0f (crank); 6 x 608; 2 shaft collars Ø8; slip spring Ø%.0f, %.0f mm set"
              % (shaft_z[1] - shaft_z[0], lay_z[1] - lay_z[0], crank_x[1] - crank_x[0], *SLIP_SPRING),
              "  loads (the button's force is not measured; the trip takes %.2f N m more):" % L["t_trip"]] + load_lines + [
        "  for the record: the same torque through bench C's Ø8 D bore would be %.0f MPa on the plastic" % L["d_flat"],
        "  the trip lifts the gear's rim with ~%.0f N at R%.0f; the top collar holds the stack (not modelled)" % (L["f_v"], R_pp)]
    report += ["  [%s] %s" % ("OK " if ok else "FAIL", t) for t, ok in checks]
    print("\n".join(report), flush=True)

    os.makedirs(OUT_DIR, exist_ok=True)
    sc = FV.Scene(NAME)
    undo = FV.VIEW_ROT.inverse()

    def add(group, name, shape, style):
        s = shape.copy()
        s.Placement = undo.multiply(s.Placement)
        sc.add(group, name, s, style)

    for n_, s_, st_ in (("Gear", gear, "drive"), ("Pinion", pinion, "drive"), ("Trip_cam", trip_cam, "rotor"), ("Stop_disc16", stop_disc[16], "printed"),
                        ("Shaft_housing", housing, "stator"), ("Stop_lever", stop_lever, "rotor"), ("Bevel_gears", bev_lay.fuse(bev_crank), "drive"),
                        ("Crank", crank, "printed"), ("Spacers", spacer_lay.fuse(spacer_crank), "printed")):
        add("Drive", n_, s_, st_)
    for n_, s_, st_ in (("Base", base, "frame"), ("Bevel_box", bevel_box, "frame"), ("Trigger_arm", arm, "printed"), ("Drum", drum, "plate")):
        add("Bench", n_, s_, st_)
    for n_, s_, st_ in (("Shaft", shaft, "steel"), ("Collars", collars, "steel"), ("Stack_bolts", stack_bolts, "steel"), ("Layshaft", layshaft, "steel"),
                        ("Crank_shaft", crank_shaft, "steel"), ("Drive_nuts", drive_nuts, "steel"), ("Bearings", brgs, "steel"), ("Slip_clutch", slip, "oring"),
                        ("Pivot_bolt", pivot_bolt, "steel"), ("Stop_pin", stop_pin, "steel"), ("Coupling_pins", plunger.fuse(push_pin), "steel"),
                        ("Springs", pl_spring.fuse(lever_spring), "steel")):
        add("Bought", n_, s_, st_)
    add("Barrels19", "Stop_disc19", stop_disc[19], "printed")
    add("Pulled", "Levers_pulled", stop_lever_on.fuse(arm_on), "ghost")
    sc.finish(hidden_groups=("Pulled", "Barrels19"))
    sc.doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))

    import MeshPart
    for nm, s, rot, _ in PRINTED:
        s = s.copy()
        if rot:
            s.rotate(O, *rot)
        s.translate(V(-s.BoundBox.Center.x, -s.BoundBox.Center.y, -s.BoundBox.ZMin))
        s.exportStep(os.path.join(OUT_DIR, nm + ".step"))
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.03, AngularDeflection=0.15).write(os.path.join(OUT_DIR, nm + ".stl"))
    with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(report) + "\n")
    print("written to", OUT_DIR)
