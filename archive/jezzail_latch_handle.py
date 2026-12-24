# -*- coding: utf-8 -*-
"""
Jezzail cocking handle that is also the trigger: a latch lever (v1.1, 2026-12-06).

The spring pushes a plunger forward in the tube; a bolt through the plunger
sticks out of the slot on top of the wooden stock. The owner's friend pulls
that bolt by a tube grip on a rod, and the grip flies forward with it on the
shot. This handle is not fixed to the bolt. It is one printed lever with an
upright grip the size of the friend's tube:

  bar ...... hangs down in front of the bolt and drags it back;
  cheek .... on one side of the bolt: the stop the lever closes against;
  keyhole .. in the underside behind the bolt. At the rear end of the stroke it
             drops over the head of a countersunk screw driven into the stock
             behind the slot end, and the spring pulls it forward under the
             head. The screw now holds the spring; the hand can let go;
  grip ..... Ø26 x 85 upright, one piece with the lever, 45 mm behind the screw;
  skids .... the flat bottom rides on the wood either side of a channel the
             screw head runs in; a 45 deg ramp lifts the hook over the head.

The shot is a push of the grip sideways. The lever turns on the screw: the bar
tip slides across the bolt front, and once it passes the bolt's centre line
the bolt itself shoves the bar aside (over-centre, like a crossbow nut) and
runs forward. The lever stays on the screw. Lift it off, hook the bolt again.

Model axes: z forward (muzzle), y up, y = 0 the top of the wood over the slot,
x across (+x the cheek side: the shot pushes the grip towards -x). The screw
axis is x = z = 0.

Owner's numbers (2026-12-06): bolt 10 mm above the wood, 32 mm from the wood
surface to the axis (stock Ø64 at the slot). GUESSES: slot width, bolt Ø8,
stroke 200, the wood behind the slot end, spring force 150 N.

The weak point is the pull: the hand pulls the grip ~54 mm above where the
bolt pushes the bar, on a 10 mm stub of bolt. The bar and the tail clamp the
bolt front and back, so the lever can't simply tip off it, but the contact
loads are high (8 N m at 150 N); the owner chose this over a washer cap on the
bolt (2026-12-06). Pull low on the grip.

Print: bottom down, as modelled: skids, bar and cheek on the bed; the channel,
the keyhole and the bolt gap under the bridge are short bridges, the ramp and
the undercut under the screw head 45 deg. No supports.

v1 (kept for history): the friend's tube lying along the stock on the lever
(separate part, 2 x M4), lever printed top down, a 6 mm screw.

Overrides before exec: JEZZAIL_STOCK_D, JEZZAIL_PIN_H, JEZZAIL_STROKE,
JEZZAIL_SPRING_N.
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
STOCK_D = _ovr("JEZZAIL_STOCK_D", 64.0)   # owner: 32 from the wood to the axis
TUBE_OD = 40.0
TUBE_ID = 36.0                 # guess
SLOT_W = 10.0                  # GUESS
PIN_D = 8.0                    # GUESS: M8 bolt
PIN_H = _ovr("JEZZAIL_PIN_H", 10.0)       # owner: bolt above the wood
STROKE = _ovr("JEZZAIL_STROKE", 200.0)    # GUESS
SPRING_N = _ovr("JEZZAIL_SPRING_N", 150.0)  # GUESS: spring force at full cock
MU = 0.3                       # PLA on steel, dry

# screw: countersunk wood screw 5 mm, head Ø10 x 2.5, 90 deg, driven so 1.5 mm of shank shows
SCREW_D = 5.0
HEAD_D = 10.0
HEAD_CONE_H = 2.5              # (HEAD_D - SCREW_D) / 2 at 90 deg
HEAD_FLAT = 0.3
SHANK_SHOW = 1.5
SCREW_TO_BOLT = 20.0           # cocked: bolt centre ahead of the screw axis

FLOAT = 0.3                    # lever underside over the wood
TOP = 16.0                     # lever top
BRIDGE_CLR = 1.0               # over the bolt top
BAR_T = 6.0
BAR_OVER = 2.5                 # bar tip past the bolt centre line, open side
CHEEK_CLR = 0.5
CHEEK_T = 4.5
SHANK_CLR = 0.15               # keyhole on the shank: this takes the spring force
HEAD_CLR = 0.5                 # under the head: lift allowance before it holds
HOOK_T = 4.0                   # lever behind the keyhole at the bottom
RAMP_DEG = 45.0                # 45: prints bottom down without support
CHAN_CLR = 0.8                 # channel roof over the screw head
CHAN_SIDE = 1.5                # channel side over the head, per side
ARM_L = 85.0                   # screw axis -> rear end of the skids
ARM_HW = 13.0
FRONT_HW = 9.0

GRIP_D = 26.0                  # the friend's tube size
GRIP_H = 85.0                  # above the lever top
GRIP_Z = -45.0                 # behind the screw: the arm of the sideways push
GRIP_FILLET = 4.0

BED = 256.0
NAME = "jezzail_latch_handle"
OUT_DIR = os.path.join(REPO, "exports", NAME)

V = App.Vector
O = V(0, 0, 0)
VY = V(0, 1, 0)

# ---------------------------------------------------------------- derived
r_s = STOCK_D / 2
pr = PIN_D / 2
y_shank = SHANK_SHOW
y_head_top = SHANK_SHOW + HEAD_CONE_H + HEAD_FLAT
r_head = HEAD_D / 2
r_key = SCREW_D / 2 + SHANK_CLR
r_wide = r_head + HEAD_CLR
y_chan = y_head_top + CHAN_CLR
TRAVEL = r_wide - r_key + 0.5                  # keyhole: wide part ahead of the axis
z_key_front = TRAVEL + r_wide
z_hook = -r_wide - HOOK_T                      # rear end of the hook's flat bottom
z_ramp = z_hook - (y_chan - FLOAT) / math.tan(math.radians(RAMP_DEG))
zb = SCREW_TO_BOLT                             # bolt centre in the lever frame
z_bar0 = zb + pr
z_bar1 = z_bar0 + BAR_T
z_tail1 = zb - pr - 0.5
x_cheek0 = pr + CHEEK_CLR
x_cheek1 = x_cheek0 + CHEEK_T
y_bridge = PIN_H + BRIDGE_CLR
S_C = SHANK_CLR - 0.01                         # cocked: lever forward onto the shank


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def stock_solid(grow=0.0, z0=-200.0, z1=400.0):
    return Part.makeCylinder(r_s + grow, z1 - z0, V(0, -r_s, z0), V(0, 0, 1))


def revolve_y(pts):
    """Closed (r, y) profile revolved about the y axis."""
    poly = Part.makePolygon([V(r, y, 0) for r, y in pts] + [V(pts[0][0], pts[0][1], 0)])
    return Part.Face(poly).revolve(O, VY, 360)


# ---------------------------------------------------------------- lever (lever frame)
# arm: flat bottom on the wood (skids either side of a channel the screw head runs in)
lever = box(-ARM_HW, ARM_HW, FLOAT, TOP, -ARM_L, 0)
# tail, inside a circle round the screw: turning on the screw never pushes it into the bolt
r_tail = zb - pr - 0.6
lever = lever.fuse(box(-FRONT_HW, FRONT_HW, FLOAT, TOP, -1, z_tail1).common(
    Part.makeCylinder(r_tail, 40, V(0, -20, 0), VY)))
lever = lever.fuse(box(-FRONT_HW, FRONT_HW, y_bridge, TOP, 0, z_bar1))     # bridge over the bolt top
lever = lever.fuse(box(-BAR_OVER, x_cheek1, FLOAT, TOP, z_bar0, z_bar1))   # bar
lever = lever.fuse(box(x_cheek0, x_cheek1, FLOAT, TOP, z_tail1, z_bar0))   # cheek
# channel for the screw head under the arm, ramp down to the hook
x_ch = r_head + CHAN_SIDE
lever = lever.cut(box(-x_ch, x_ch, -1, y_chan, -ARM_L - 1, z_ramp))
wedge = Part.Face(Part.makePolygon([V(0, -1, z_ramp - 0.01), V(0, -1, z_hook), V(0, FLOAT, z_hook),
                                    V(0, y_chan, z_ramp - 0.01), V(0, -1, z_ramp - 0.01)]))
w = wedge.extrude(V(2 * x_ch, 0, 0))
w.translate(V(-x_ch, 0, 0))
lever = lever.cut(w)
# keyhole: revolved seat round the shank with the undercut under the head, wide part ahead
seat = revolve_y([(0, -25), (r_key, -25), (r_key, y_shank - HEAD_CLR + SHANK_CLR),
                  (r_wide, y_shank - HEAD_CLR + SHANK_CLR + (r_wide - r_key)),
                  (r_wide, y_chan), (0, y_chan)])
lever = lever.cut(seat)
lever = lever.cut(box(-r_wide, r_wide, -25, y_chan, 0, TRAVEL))
lever = lever.cut(Part.makeCylinder(r_wide, 25 + y_chan, V(0, -25, TRAVEL), VY))
# grip: upright, one piece with the lever
gr = GRIP_D / 2
lever = lever.fuse(Part.makeCylinder(gr, GRIP_H - gr, V(0, TOP - 1, GRIP_Z), VY))
lever = lever.fuse(Part.makeSphere(gr, V(0, TOP - 1 + GRIP_H - gr, GRIP_Z)))
lever = lever.fuse(Part.makeCone(gr + GRIP_FILLET, gr, GRIP_FILLET, V(0, TOP, GRIP_Z), VY))
lever = lever.removeSplitter()

# ---------------------------------------------------------------- references (world)
z_pin_cock = zb + S_C - 0.01
z_pin_rest = z_pin_cock + STROKE
z_slot0 = z_pin_cock - pr - 1.0
z_slot1 = z_pin_rest + pr + 1.0
slot = box(-SLOT_W / 2, SLOT_W / 2, -r_s + TUBE_OD / 2 - 3, 1, z_slot0, z_slot1)
stock = stock_solid(0, -120, z_pin_rest + 120)
stock = stock.cut(Part.makeCylinder(TUBE_OD / 2, 1000, V(0, -r_s, -200), V(0, 0, 1))).cut(slot)
tube = Part.makeCylinder(TUBE_OD / 2, z_pin_rest + 400, V(0, -r_s, -100), V(0, 0, 1))
tube = tube.cut(Part.makeCylinder(TUBE_ID / 2, 1000, V(0, -r_s, -200), V(0, 0, 1))).cut(slot)
screw = revolve_y([(0, -25), (SCREW_D / 2, -25), (SCREW_D / 2, y_shank), (r_head, y_shank + HEAD_CONE_H),
                   (r_head, y_head_top), (0, y_head_top)])


def bolt_at(z):
    return Part.makeCylinder(pr, r_s + PIN_H, V(0, -r_s, z), VY)


def plunger_at(z):
    return Part.makeCylinder(17.0, 60, V(0, -r_s, z - 30), V(0, 0, 1)).fuse(bolt_at(z))


def place(shape, dz=0.0, dy=0.0, yaw=0.0):
    s = shape.copy()
    if yaw:
        s.rotate(O, VY, yaw)
    s.translate(V(0, dy, dz))
    return s


def pitch(shape, pivot, deg):
    s = shape.copy()
    s.rotate(pivot, V(1, 0, 0), deg)
    return s


def clash(a, b):
    return a.common(b).Volume


EPS = 1e-3
L = place(lever, S_C)
bolt = bolt_at(z_pin_cock)
wood = stock_solid(0, -120, z_slot0)            # solid wood behind the slot end
wood = wood.fuse(stock_solid(0, z_slot0, z_pin_rest + 100).cut(slot))

phi_trip = math.degrees(math.atan2(BAR_OVER, z_bar0 + S_C))
phi_open = None
for k in range(1, 46):
    run = Part.makeCylinder(pr, r_s + PIN_H, V(0, -r_s, z_pin_cock), VY).fuse(
        box(-pr, pr, -r_s, PIN_H, z_pin_cock, z_pin_cock + 60))
    if clash(place(L, yaw=k), run) < EPS:
        phi_open = k
        break
# riding over the head on the hook, worst case: the lever pivots on the rear end of its skids
rise = y_head_top - FLOAT + 0.2
pivot = V(0, FLOAT, -ARM_L + S_C)
lift_deg = math.degrees(math.atan2(rise, z_hook + ARM_L))
L_lift = pitch(L, pivot, -lift_deg)
bar_left = PIN_H - FLOAT - (z_bar0 + ARM_L) * math.tan(math.radians(lift_deg))
grip_r = -GRIP_Z
trigger_n = MU * SPRING_N * (z_bar0 + S_C) / grip_r
h_hand = TOP + GRIP_H / 2                      # pull at mid grip
pull_moment = SPRING_N * (h_hand - PIN_H / 2) / 1000

passes = [dz for dz in range(int(-z_ramp + r_head + 1), int(ARM_L - r_head), 8)]
checks = {
    "lever: one solid": len(lever.Solids) == 1,
    "cocked: lever clear of the bolt, screw, wood":
        max(clash(L, bolt), clash(L, screw), clash(L, wood)) < EPS,
    "cocked: bar holds the bolt (bolt +1 mm clashes)": clash(L, bolt_at(z_pin_cock + 1.0)) > 1.0,
    "cocked: shank holds the lever (lever +1 mm clashes)": clash(place(L, 1.0), screw) > 1.0,
    "cocked: head holds the lever down (lever +1 mm up clashes)": clash(place(L, 0, 1.0), screw) > 0.1,
    "keyhole: at the rear stop the lever lifts off the head":
        all(clash(place(L, -TRAVEL + 0.2 - S_C, h), screw) < EPS for h in (0.5, 2, 4, 6, 8)),
    "keyhole: rear stop is the keyhole front wall": clash(place(L, -TRAVEL - 1.0, 0.0), screw) > 0.1,
    "cheek: closing 3 deg runs into the bolt": clash(place(L, yaw=-3), bolt) > 0.1,
    "shot: bar tip crosses the bolt centre at %.1f deg" % phi_trip: phi_trip < 10,
    "shot: bolt runs free at %s deg (<= 30)" % phi_open: phi_open is not None and phi_open <= 30,
    "shot: turning to that angle clears the screw":
        phi_open is not None and all(clash(place(L, yaw=a), screw) < EPS for a in range(0, phi_open + 1, 3)),
    "pull: arm passes over the screw head (no lift)": all(clash(place(L, dz), screw) < EPS for dz in passes),
    "pull: riding over the head (pivot on the skid ends), bar still holds the bolt (%.1f mm left)" % bar_left:
        bar_left >= 3.0 and clash(L_lift, bolt_at(z_pin_cock + 1.0)) > 1.0,
    "pull: nose-up 2 deg about the skid ends runs the bar into the bolt (it can't lift off freely)":
        clash(pitch(L, pivot, -2.0), bolt) > 0.1,
    "slot ends ahead of the screw head": z_slot0 - r_head >= 4.0,
    "STL fits the bed": max(lever.BoundBox.XLength, lever.BoundBox.ZLength) < BED - 10,
}

report = [
    NAME,
    "  stock / slot / bolt     : Ø%.0f, slot %.0f (GUESS), bolt Ø%.0f (GUESS) %.0f above the wood"
    % (STOCK_D, SLOT_W, PIN_D, PIN_H),
    "  screw                   : countersunk %.0f mm, head Ø%.0f, %.1f mm of shank showing, head top %.1f; "
    "%.0f behind the cocked bolt, %.1f behind the slot end" % (SCREW_D, HEAD_D, SHANK_SHOW, y_head_top, SCREW_TO_BOLT,
                                                            z_slot0),
    "  lever                   : %.0f long, %.0f wide (arm), %.0f tall; keyhole Ø%.1f -> shank Ø%.1f, travel %.1f"
    % (z_bar1 + ARM_L, 2 * ARM_HW, TOP - FLOAT, 2 * r_wide, 2 * r_key, TRAVEL),
    "  bar / cheek             : bar %.0f thick, tip %.1f past the bolt centre; cheek %.1f from the bolt"
    % (BAR_T, BAR_OVER, CHEEK_CLR),
    "  grip                    : Ø%.0f x %.0f upright, one piece, %.0f behind the screw" % (GRIP_D, GRIP_H, grip_r),
    "  shot                    : over centre at %.1f deg, bolt free at %s deg; grip moves %.0f mm sideways"
    % (phi_trip, phi_open, grip_r * math.sin(math.radians(phi_trip))),
    "  trigger push            : ~ mu F d / R = %.1f x %.0f N x %.0f / %.0f = %.0f N (F GUESS)"
    % (MU, SPRING_N, z_bar0, grip_r, trigger_n),
    "  pull, pitch             : hand at mid grip %.0f above the bolt's push: %.1f N m nose-up on a %.0f mm stub"
    % (h_hand - PIN_H / 2, pull_moment, PIN_H),
    "  stroke                  : %.0f (GUESS): bolt %.1f cocked -> %.1f rest" % (STROKE, z_pin_cock, z_pin_rest),
    "  volume                  : %.1f cm3 (~%.0f g PLA solid)" % (lever.Volume / 1000, lever.Volume / 1000 * 1.24),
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


def add(name, shape, group, color, transp=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    group.addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    return o


p_lever = add("Latch_lever", L, g_print, (0.85, 0.45, 0.15))
add("Ref_screw", screw, g_ref, (0.6, 0.6, 0.65))
add("Ref_stock", stock, g_ref, (0.85, 0.72, 0.50), 50)
add("Ref_tube", tube, g_ref, (0.95, 0.95, 0.95), 60)
add("Ref_bolt_cocked", plunger_at(z_pin_cock), g_ref, (0.45, 0.45, 0.48))
add("Ref_bolt_rest", plunger_at(z_pin_rest), g_ref, (0.45, 0.45, 0.48), 60)
add("Ref_lever_shot", place(L, yaw=phi_open or 20), g_ref, (0.85, 0.45, 0.15), 75)
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")


def to_print(s, up):
    """up: the model direction that faces up on the bed."""
    s = s.copy()
    if up == "-y":
        s.rotate(O, V(0, 0, 1), 180)
    s.rotate(O, V(1, 0, 0), 90)                     # +y -> +z
    s.translate(V(0, 0, -s.BoundBox.ZMin))
    return s


doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
Part.export([p_lever], os.path.join(OUT_DIR, NAME + ".step"))
import MeshPart
for shp, fn in ((to_print(lever, "+y"), "jezzail_latch_handle.stl"),):
    MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.02, AngularDeflection=0.1).write(
        os.path.join(OUT_DIR, fn))
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("written to", OUT_DIR)
