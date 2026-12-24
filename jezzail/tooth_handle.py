# -*- coding: utf-8 -*-
"""
Jezzail cocking handle with a retractable tooth and a trigger block, on the bare
Ø40 tube (v1, 2026-12-06). The wooden stock is set aside for now (owner).

The spring pushes a plunger forward in the tube; a bolt through the plunger
stands in the slot on top and sticks out above the tube. The owner wants a
handle that cocks and is not thrown forward on the shot, a laconic retractable
tooth, a proper trigger.

  handle ... rides on top of the tube, its body clipped round it (C, 220 deg,
             open below) ahead of a housing that straddles the slot. Knob on top.
             A flexible latch arm with a hook drops behind a lip on the trigger
             block's ring at the end of the pull: the handle then holds the spring.
  tooth .... a fork lever on two stub screws in the housing (pivot ahead), a 623
             bearing at its rear end. The bearing sits on the bolt's top front
             edge, its centre 0.5 above the bolt top, so the push runs along the
             lever and 0.5 past the pivot on the closing side: the tooth stays down
             on its stop while pulling and while cocked, and a light lift starts
             the release, after which the bolt pushes it clear. Pushing the
             handle forward against the bolt, the bolt's top edge meets the bearing
             below its centre and lifts the tooth over itself: no ramps needed.
             A spring in the housing presses the tooth down. An ear reaches out
             left over the trigger rod.
  block .... ring clamped on the tube behind the slot (2 x M4 set screws), the
             latch lip on top, a column on the left guiding the rod, a beam below
             carrying the trigger.
  rod ...... slides up the column; its top stands 1 mm under the tooth's ear
             when the handle is latched.
  trigger .. lever on an M3 pin under the tube; pull the blade back, its arm lifts
             the rod, the rod lifts the ear, the bearing rolls up off the bolt edge
             and the bolt runs forward under the tooth. The handle stays latched.

Cycle: (after a shot) press the latch tab, push the handle forward until the
tooth hops over the bolt, pull back until the latch clicks, let go, trigger.

Model axes: z forward (muzzle), y up, tube axis x = y = 0; z = 0 is the bolt
centre when cocked. Modelled latched and cocked.

GUESSES: bolt Ø8 sticking PIN_SHOW = 10 above the tube, slot 10, stroke 200,
spring 150 N. Print orientation of the STLs is not settled yet (they come out as
modelled, lowest point z = 0).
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
TUBE_R, TUBE_RI = 20.0, 18.0
SLOT_W = 10.0                  # GUESS
PIN_D = 8.0                    # GUESS
PIN_SHOW = _ovr("JEZZAIL_PIN_SHOW", 10.0)   # owner: 10..20 above the plunger; taken above the tube
STROKE = 200.0                 # GUESS
SPRING_N = _ovr("JEZZAIL_SPRING_N", 150.0)  # GUESS
TOOTH_SPRING_N = 4.0
MU_PIN = 0.2

BRG_R, BRG_W, BRG_BORE = 5.0, 4.0, 1.5      # 623
OVER_TOP = 0.5                 # bearing centre above the bolt top
LEVER = 24.0                   # bearing centre -> pivot, along the push line
BIAS = 0.5                     # push line below the pivot (closing side)
PLATE_X = (4.6, 7.6)           # fork plates, |x|
PLATE_H = 3.5                  # half height round the push line

WALL_X = (8.0, 11.0)           # housing walls, |x|
HOUSING_Z = (-1.0, 42.0)
ROOF_Y = (47.0, 50.0)
CLR = 0.3
BODY_Z = (42.0, 82.0)
CHEEK_DEG = 125.0              # clip reaches this far down each side from the top
CHEEK_T = 4.2
CHANNEL_HW = 5.2               # over the slot line, the bolt passes under the body
KNOB = (10.0, 28.0, 62.0)      # radius, height, z

LATCH_T, LATCH_W = 2.4, 8.0
LATCH_ROOT_Z = 8.0
LIP_Z = (-19.5, -15.5)
LIP_TOP = 32.5
HOOK_BOT = 30.5

RING_Z = (-70.0, -13.0)
RING_RO = 28.0
COL_X = (-30.0, -20.4)
COL_Z = (-13.0, 17.0)
COL_Y = (-15.0, 29.0)
ROD = (-26.0, -22.0, 10.0, 14.0)            # x0, x1, z0, z1
EAR_Z = (9.5, 14.5)
EAR_Y = (36.0, 39.0)
BEAM = (6.0, -38.0, -26.0, 54.0)            # half width, y0, y1, z1
TRIG_PIV = (-31.0, 48.0)                    # y, z
TRIG_BLADE = 44.0

BED = 256.0
NAME = "jezzail_tooth_handle"
OUT_DIR = os.path.join(REPO, "exports", NAME)

V = App.Vector
O = V(0, 0, 0)
VX, VY, VZ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ---------------------------------------------------------------- derived
pr = PIN_D / 2
y_top = TUBE_R + PIN_SHOW
edge_z, edge_y = pr, y_top                       # bolt's top front edge, cocked
Rz = edge_z + math.sqrt(BRG_R ** 2 - OVER_TOP ** 2)
Ry = y_top + OVER_TOP
uz, uy = (Rz - edge_z) / BRG_R, (Ry - edge_y) / BRG_R     # push direction on the bearing
nz, ny = -uy, uz                                          # across, up-back
Pz = edge_z + (BRG_R + LEVER) * uz + BIAS * nz
Py = edge_y + (BRG_R + LEVER) * uy + BIAS * ny
PIV = V(0, Py, Pz)
TPIV = V(0, TRIG_PIV[0], TRIG_PIV[1])


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def xcyl(r, y, z, x0, x1):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), VX)


def ycyl(r, x, z, y0, y1):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), VY)


def zcyl(r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(0, 0, z0), VZ)


def yz_prism(pts, x0, x1):
    w = Part.makePolygon([V(x0, y, z) for z, y in pts] + [V(x0, pts[0][1], pts[0][0])])
    return Part.Face(w).extrude(V(x1 - x0, 0, 0))


def rot(shape, piv, deg):
    s = shape.copy()
    s.rotate(piv, VX, deg)
    return s


def move(shape, dz=0.0, dy=0.0):
    s = shape.copy()
    s.translate(V(0, dy, dz))
    return s


def clash(p, q):
    return p.common(q).Volume


# ---------------------------------------------------------------- tooth lever
def LP(s, t):
    return (Rz + s * uz + t * nz, Ry + s * uy + t * ny)


band = [LP(0, -PLATE_H), LP(LEVER + 0.5, -PLATE_H), LP(LEVER + 0.5, PLATE_H), LP(0, PLATE_H)]
lever = None
for sx in (-1, 1):
    x0, x1 = (PLATE_X[0], PLATE_X[1]) if sx > 0 else (-PLATE_X[1], -PLATE_X[0])
    p = yz_prism(band, x0, x1).fuse(xcyl(BRG_R + 1.0, Ry, Rz, x0, x1)).fuse(xcyl(3.6, Py, Pz, x0, x1))
    lever = p if lever is None else lever.fuse(p)
lever = lever.fuse(box(-PLATE_X[1], PLATE_X[1], EAR_Y[0], EAR_Y[1], Rz - 1.0, Rz + 11.0))   # bridge over the bearing
lever = lever.fuse(box(-PLATE_X[1], -PLATE_X[0] + 0.01, Ry, EAR_Y[1], Rz - 1.0, Rz + 11.0))
lever = lever.fuse(box(PLATE_X[0] - 0.01, PLATE_X[1], Ry, EAR_Y[1], Rz - 1.0, Rz + 11.0))
lever = lever.fuse(box(-28.0, -PLATE_X[1] + 0.01, EAR_Y[0], EAR_Y[1], EAR_Z[0], EAR_Z[1]))   # ear
lever = lever.cut(xcyl(BRG_R + 0.5, Ry, Rz, -BRG_W / 2 - 0.3, BRG_W / 2 + 0.3))             # bearing gap
lever = lever.cut(xcyl(1.6, Ry, Rz, -20, 20)).cut(xcyl(1.6, Py, Pz, -20, 20))
lever = lever.removeSplitter()
bearing = xcyl(BRG_R, Ry, Rz, -BRG_W / 2, BRG_W / 2).cut(xcyl(BRG_BORE, Ry, Rz, -5, 5))
moving = lever.fuse(bearing)

# ---------------------------------------------------------------- handle
tube_cl = zcyl(TUBE_R + CLR, -200, 400)
hz0, hz1 = HOUSING_Z
handle = box(-WALL_X[1], -WALL_X[0], 10.0, ROOF_Y[1], hz0, hz1).fuse(
    box(WALL_X[0], WALL_X[1], 10.0, ROOF_Y[1], hz0, hz1))
handle = handle.fuse(box(-WALL_X[1], WALL_X[1], ROOF_Y[0], ROOF_Y[1], hz0, hz1))
# stop under the plates, near the bearing
z_stop = Rz + 9.0
y_line = Ry + (z_stop - Rz) * uy / uz
for sx in (-1, 1):
    handle = handle.fuse(box(min(sx * 4.8, sx * WALL_X[0]), max(sx * 4.8, sx * WALL_X[0]),
                             y_line - PLATE_H - 3.0, y_line - PLATE_H - CLR, z_stop - 2, z_stop + 2))
# body clipped round the tube, channel over the slot line
bz0, bz1 = BODY_Z
body = box(-13, 13, 14.0, ROOF_Y[1], bz0, bz1)
ring_o = zcyl(TUBE_R + CLR + CHEEK_T, bz0, bz1)
half = math.radians(CHEEK_DEG)
keep = Part.Face(Part.makePolygon([V(0, 0, bz0), V(60 * math.sin(half), 60 * math.cos(half), bz0),
                                   V(60, 60, bz0), V(-60, 60, bz0),
                                   V(-60 * math.sin(half), 60 * math.cos(half), bz0), V(0, 0, bz0)])).extrude(V(0, 0, bz1 - bz0))
body = body.fuse(ring_o.common(keep))
handle = handle.fuse(body)
handle = handle.cut(tube_cl)
handle = handle.cut(box(-CHANNEL_HW, CHANNEL_HW, 0, y_top + 1.5, hz0 - 1, bz1 + 1))
kr, kh, kz = KNOB
handle = handle.fuse(ycyl(kr, 0, kz, ROOF_Y[1] - 1, ROOF_Y[1] + kh - kr)).fuse(
    Part.makeSphere(kr, V(0, ROOF_Y[1] + kh - kr, kz)))
# slots and holes
handle = handle.cut(box(-WALL_X[1] - 1, -WALL_X[0] + 0.01, EAR_Y[0] - 1.0, ROOF_Y[0], EAR_Z[0] - 1.5, EAR_Z[1] + 2.5))
handle = handle.cut(xcyl(1.6, Py, Pz, -20, 20))
handle = handle.cut(ycyl(3.5, 0, Rz + 5.0, EAR_Y[1] + 0.5, ROOF_Y[1] + 0.01))          # tooth spring seat
# latch arm over the roof, hook leg down behind the lip
leg_z = (LIP_Z[0] - 4.0, LIP_Z[0] - 0.1)
handle = handle.fuse(box(-LATCH_W / 2, LATCH_W / 2, ROOF_Y[1], ROOF_Y[1] + LATCH_T, leg_z[0], LATCH_ROOT_Z + 6))
handle = handle.fuse(box(-LATCH_W / 2, LATCH_W / 2, HOOK_BOT, ROOF_Y[1] + LATCH_T, leg_z[0], leg_z[1]))
handle = handle.fuse(box(-LATCH_W / 2, LATCH_W / 2, ROOF_Y[1], ROOF_Y[1] + LATCH_T + 3, leg_z[0] - 6, leg_z[0] + 0.01))  # tab
handle = handle.removeSplitter()
handle_free = handle.cut(box(-LATCH_W / 2 - 0.1, LATCH_W / 2 + 0.1, HOOK_BOT - 1, ROOF_Y[1] + 10, leg_z[0] - 7, hz0))

# ---------------------------------------------------------------- block
rz0, rz1 = RING_Z
block = zcyl(RING_RO, rz0, rz1).cut(tube_cl)
block = block.fuse(yz_prism([(LIP_Z[1], RING_RO - 1.0), (LIP_Z[1], HOOK_BOT - 0.5), (LIP_Z[1] - 2.0, LIP_TOP),
                             (LIP_Z[0], LIP_TOP), (LIP_Z[0], RING_RO - 1.0)], -LATCH_W / 2 - 1, LATCH_W / 2 + 1))
col = box(COL_X[0], COL_X[1], COL_Y[0], COL_Y[1], COL_Z[0], COL_Z[1]).cut(tube_cl)
block = block.fuse(col)
bw, by0, by1, bz1b = BEAM
block = block.fuse(box(-bw, bw, by0, by1, rz0, bz1b).cut(tube_cl))
x0r, x1r, z0r, z1r = ROD
block = block.cut(box(x0r - 0.2, x1r + 0.2, COL_Y[0] - 1, COL_Y[1] + 1, z0r - 0.2, z1r + 0.2))    # rod channel
block = block.cut(box(-3.3, 3.3, by0 - 1, by1 + 1, 4.0, bz1b + 1))                               # trigger slot
block = block.cut(box(-bw - 1, -3.0, by0 + 4.0, by1 + 1, z0r - 2.0, z1r + 2.0))                  # crossbar exit
block = block.cut(xcyl(1.6, TRIG_PIV[0], TRIG_PIV[1], -10, 10))
for a in (60, 120):                                                                              # M4 set screws
    d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
    block = block.cut(Part.makeCylinder(1.7, 12, d * (TUBE_R - 1) + V(0, 0, (rz0 + rz1) / 2), d))
block = block.removeSplitter()

# ---------------------------------------------------------------- rod and trigger
rod_top = EAR_Y[0] - 1.0
rod_bot = by1 - 1.0
rod = box(x0r, x1r, rod_bot, rod_top, z0r, z1r)
ty, tz = TRIG_PIV
trig = xcyl(5.0, ty, tz, -3.0, 3.0)
trig = trig.fuse(box(-3.0, 3.0, ty - 2.0, ty + 2.0, z0r, tz))
trig = trig.fuse(box(x0r - 1.0, 3.0, rod_bot - 3.5, rod_bot - 0.05, z0r, z1r))
trig = trig.fuse(box(-3.0, 3.0, ty - TRIG_BLADE, ty, tz - 2.0, tz + 4.0))
trig = trig.cut(xcyl(1.6, ty, tz, -10, 10)).removeSplitter()

# ---------------------------------------------------------------- references
slot = box(-SLOT_W / 2, SLOT_W / 2, 0, TUBE_R + 1, -9.0, STROKE + 14.0)
tube = zcyl(TUBE_R, -120, STROKE + 160).cut(zcyl(TUBE_RI, -130, STROKE + 170)).cut(slot)


def bolt_at(z):
    return ycyl(pr, 0, z, 0, y_top)


def plunger_at(z):
    return zcyl(17.0, z - 30, z + 30).fuse(bolt_at(z))


# wooden stock (set aside for now; drawn for reference): owner: slot 12, bolt top 32 under the wood,
# a J at the slot's rear end (right, then forward into a Ø16 pocket ~10 ahead). Width and depth below: GUESS.
STOCK_W = _ovr("JEZZAIL_STOCK_W", 60.0)
STOCK_ABOVE_BOLT = 32.0
STOCK_BELOW = 30.0
STOCK_SLOT = 12.0
y_wood = y_top + STOCK_ABOVE_BOLT
stock = box(-STOCK_W / 2, STOCK_W / 2, -TUBE_R - STOCK_BELOW, y_wood, -160.0, STROKE + 160.0)
for ex in (-1, 1):                                       # round the long edges a little
    for ey, yy in ((1, y_wood), (-1, -TUBE_R - STOCK_BELOW)):
        c = zcyl(12.0, -170, STROKE + 170)
        c.translate(V(ex * (STOCK_W / 2 - 12.0), yy - ey * 12.0, 0))
        corner = box(min(ex * STOCK_W / 2, ex * (STOCK_W / 2 - 12)), max(ex * STOCK_W / 2, ex * (STOCK_W / 2 - 12)),
                     min(yy, yy - ey * 12), max(yy, yy - ey * 12), -170, STROKE + 170)
        stock = stock.cut(corner.cut(c))
stock = stock.cut(zcyl(TUBE_R, -200, STROKE + 300))
stock = stock.cut(box(-STOCK_SLOT / 2, STOCK_SLOT / 2, 0, y_wood + 1, -9.0 + STOCK_SLOT / 2 - 6.0, STROKE + 14.0))
stock = stock.cut(ycyl(STOCK_SLOT / 2, 0, -9.0 + STOCK_SLOT / 2, 0, y_wood + 1))
stock = stock.cut(box(0, 20.0, 0, y_wood + 1, -9.0, -9.0 + STOCK_SLOT))                 # J: channel right
stock = stock.cut(box(20.0 - STOCK_SLOT / 2, 20.0 + STOCK_SLOT / 2, 0, y_wood + 1, -9.0 + STOCK_SLOT / 2, 1.0))
stock = stock.cut(ycyl(8.0, 20.0, 1.0, 0, y_wood + 1))                                    # J: pocket Ø16

pins = xcyl(1.5, Py, Pz, -WALL_X[1], -PLATE_X[0]).fuse(xcyl(1.5, Py, Pz, PLATE_X[0], WALL_X[1])).fuse(
    xcyl(1.5, Ry, Rz, -PLATE_X[1], PLATE_X[1]))

# ---------------------------------------------------------------- checks
EPS = 1e-3
bolt = bolt_at(-0.03)
# torques (N mm): bolt push on the bearing about the pivot; positive = bearing up
torque_hold = -BIAS * SPRING_N
r_front = (Rz - (Rz - 2 * (Rz - edge_z)), 0)
# re-hook: the bolt meets the bearing from ahead, contact mirrored: push back and up through the bearing centre
cz, cy = Rz + (Rz - edge_z), edge_y                      # bolt's rear top edge when it touches from ahead
fz, fy = -(Rz - cz) / BRG_R * -1, (Ry - cy) / BRG_R      # unit push on the bearing: back and up
fz = (Rz - cz) / BRG_R
rz_, ry_ = Rz - Pz, Ry - Py
torque_hook_per_N = ry_ * fz - rz_ * fy                  # torque_x = r_y F_z - r_z F_y (positive lifts the bearing)
# the shot: rod lifted until the bearing clears the bolt top
th_t = None
th_l = None
for k in range(1, 81):
    t = 0.25 * k
    if clash(rot(moving, PIV, t), bolt_at(0).fuse(box(-pr, pr, 0, y_top, 0, 70))) < EPS:
        th_l = t
        break
ear_lift = None
if th_l is not None:
    ear0 = lever.common(box(-30, -PLATE_X[1] - 0.5, 0, 100, -50, 100))
    ear_lift = rot(ear0, PIV, th_l).BoundBox.YMin - ear0.BoundBox.YMin
    rod_lift = ear_lift + 1.0 + 0.3
    th_t = math.degrees(rod_lift / (tz - (z0r + z1r) / 2))
trig_f = rot(trig, TPIV, th_t or 0)
rod_f = move(rod, 0, (rod_lift if th_l else 0))
lever_f = rot(moving, PIV, th_l or 0)
F_finger = (TOOTH_SPRING_N + SPRING_N * BIAS / LEVER) * (tz - (z0r + z1r) / 2) / TRIG_BLADE
strain = 3 * LATCH_T * (LIP_TOP + 0.3 - HOOK_BOT) / (2 * (LATCH_ROOT_Z - (leg_z[0] + leg_z[1]) / 2) ** 2)
travel = list(range(10, int(STROKE) + 1, 30))

checks = {
    "one solid each: handle, tooth, block, rod, trigger":
        all(len(p.Solids) == 1 for p in (handle, lever, block, rod, trig)),
    "cocked: nothing hits anything (tube, bolt, block, rod, trigger, handle, tooth)":
        max(clash(handle, tube), clash(handle, block), clash(handle, moving), clash(handle, rod), clash(moving, bolt),
            clash(moving, tube), clash(moving, block), clash(moving, rod), clash(block, tube), clash(block, rod),
            clash(block, trig), clash(rod, trig), clash(trig, tube), clash(handle, bolt)) < EPS,
    "bearing holds the bolt (bolt +1 forward clashes)": clash(bearing, bolt_at(1.0)) > 0.3,
    "push %.1f past the pivot keeps the tooth down (closing)" % BIAS: torque_hold < 0,
    "tooth rests on its stop (1 deg further down clashes the housing)": clash(rot(lever, PIV, -1.0), handle) > 0.05,
    "latch holds the handle (handle +1 forward clashes the lip)": clash(move(handle, 1.0), block) > 0.5,
    "clip holds the handle on the tube (1 mm up clashes)": clash(move(handle, 0, 1.0), tube) > 0.2,
    "re-hook: bolt from ahead lifts the tooth (%.1f N mm per N of push)" % torque_hook_per_N: torque_hook_per_N > 0,
    "shot: tooth turns %s deg, bearing clears the bolt, path ahead free" % th_l:
        th_l is not None and clash(lever_f, bolt_at(0).fuse(box(-pr, pr, 0, y_top, 0, 70))) < EPS
        and clash(handle, bolt_at(0).fuse(box(-pr, pr, 0, y_top, 0, 70))) < EPS,
    "shot: trigger %.1f deg lifts the rod %.1f, nothing else hit" % (th_t or 0, rod_lift if th_l else 0):
        th_l is not None and max(clash(trig_f, block), clash(trig_f, tube), clash(rod_f, block),
                                 clash(rod_f, handle), clash(lever_f, handle)) < EPS,
    "handle slides the stroke clear of the block, rod and tube":
        all(max(clash(move(handle_free, d), block), clash(move(handle_free, d), rod),
                clash(move(handle_free, d), tube)) < EPS for d in travel),
    "latch arm strain %.2f %% <= 1.5" % (100 * strain): strain <= 0.015,
    "parts fit the bed": all(max(p.BoundBox.XLength, p.BoundBox.YLength, p.BoundBox.ZLength) < BED - 10
                             for p in (handle, block, trig)),
}
# wood in the way of the mechanism (handle at three points of its stroke, block, rod, trigger, tooth)
in_way = stock.common(handle_free.fuse(move(handle_free, STROKE / 2)).fuse(move(handle_free, STROKE)).fuse(handle)
                      .fuse(block).fuse(rod).fuse(trig).fuse(moving))
report = [
    NAME,
    "  tube / slot / bolt      : Ø%.0f, slot %.0f (GUESS), bolt Ø%.0f %.0f above the tube (GUESS)" % (2 * TUBE_R, SLOT_W, PIN_D, PIN_SHOW),
    "  tooth                   : 623 bearing %.1f above the bolt top, %.0f to the pivot, push %.1f past it" % (OVER_TOP, LEVER, BIAS),
    "  shot                    : trigger %.1f deg, rod +%.1f, tooth %s deg; finger ~%.1f N (tooth spring %.0f N + bias)"
    % (th_t or 0, rod_lift if th_l else 0, th_l, F_finger, TOOTH_SPRING_N),
    "  re-hook                 : bolt lifts the tooth with %.1f N mm per N of push" % torque_hook_per_N,
    "  latch                   : lip %.1f high, arm strain %.2f %%" % (LIP_TOP - HOOK_BOT, 100 * strain),
    "  stock (reference)       : %.0f wide (GUESS), top %.0f above the tube axis; wood in the mechanism's way %.0f cm3"
    % (STOCK_W, y_wood, in_way.Volume / 1000),
    "  volume                  : handle %.0f, tooth %.1f, block %.0f, rod %.1f, trigger %.1f cm3 (~%.0f g PLA)"
    % (handle.Volume / 1000, lever.Volume / 1000, block.Volume / 1000, rod.Volume / 1000, trig.Volume / 1000,
       (handle.Volume + lever.Volume + block.Volume + rod.Volume + trig.Volume) / 1000 * 1.24),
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


printed = [add("Handle", handle, g_print, (0.85, 0.45, 0.15)), add("Tooth", lever, g_print, (0.75, 0.15, 0.15)),
           add("Trigger_block", block, g_print, (0.35, 0.50, 0.75)), add("Rod", rod, g_print, (0.55, 0.30, 0.65)),
           add("Trigger", trig, g_print, (0.20, 0.60, 0.30))]
add("Bearing_623", bearing, g_buy, (0.6, 0.6, 0.65))
add("Pins_M3", pins, g_buy, (0.4, 0.4, 0.45))
add("Ref_tube", tube, g_ref, (0.92, 0.94, 0.96), 55)
add("Ref_stock", stock, g_ref, (0.85, 0.72, 0.50), 65)
add("Ref_stock_in_the_way", in_way, g_ref, (0.85, 0.10, 0.10), 30)
add("Ref_bolt_plunger", plunger_at(0), g_ref, (0.3, 0.3, 0.35))
add("Ref_bolt_rest", plunger_at(STROKE), g_ref, (0.3, 0.3, 0.35), 70)
if th_l:
    add("Ref_tooth_shot", lever_f, g_ref, (0.75, 0.15, 0.15), 70)
    add("Ref_trigger_pulled", trig_f, g_ref, (0.20, 0.60, 0.30), 70)
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")

doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
Part.export(printed, os.path.join(OUT_DIR, NAME + ".step"))
import MeshPart
for o in printed:
    s = o.Shape.copy()
    s.translate(V(0, 0, 0))
    s.rotate(O, VX, -90)                       # y up -> z up
    s.translate(V(0, 0, -s.BoundBox.ZMin))
    MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.1).write(
        os.path.join(OUT_DIR, "jezzail_%s.stl" % o.Name.lower()))
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("written to", OUT_DIR)
