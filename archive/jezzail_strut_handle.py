# -*- coding: utf-8 -*-
"""
Jezzail cocking handle that is also the trigger, for the recessed bolt: a strut
lever on a cross pin (v1, 2026-12-06).

The spring pushes a plunger forward in the tube; a bolt through the plunger
stands in the slot of the wooden stock. Its top is 32 mm BELOW the wood surface
and it sticks 10..20 mm out of the plunger (owner, 2026-12-06), so a handle has
to reach down a 10 mm slot to grab it. The owner's friend pulls it by a rod, and
the rod flies forward on the shot. This handle is one printed part:

  plate .... 8 mm thick, runs in the slot. Its lower end is a strut at 45 deg
             whose end face bears on the bolt's top front edge: pulling the
             handle back drags the bolt back (and a little down);
  L-slot ... cut in the plate. A steel pin Ø5 goes across the slot through the
             stock, 20 mm under the surface (above the bolt, so the bolt runs
             under it). At the end of the pull the pin slides into the L-slot's
             long leg; let go, and the bolt pushes the strut forward and up
             until the pin sits in the foot of the L. The strut now props the
             bolt against the pin: its push runs along the strut, 1 mm past the
             pin on the side that turns the handle back, onto the wood;
  arm ...... on the wood surface, beside the slot: the stop for that turn;
  grip ..... upright, one piece with the plate.

Cocking = pull the grip back. Shot = push the grip forward: the handle turns on
the pin, the strut end slides up off the bolt edge, and the bolt runs forward
under the strut and the pin. The handle stays on the pin. Lift it a little and
slide it forward to hook the bolt again.

Model axes: z forward (muzzle), y up, y = 0 the wood surface over the slot, x
across. The pin axis is y = PIN_Y, z = 0. The handle is modelled in the cocked
frame (pin in the foot, not yet turned onto the stop).

Owner's numbers: slot 10, bolt top 32 below the wood, 10..20 of bolt above the
plunger (10 taken). GUESSES: stock Ø80, bolt Ø8 with a sharp top edge, spring
150 N, the pin depth.

Print: on its side, the -x face down (plate, arm and the grip's flat on the
bed); the L-slot, the strut face and the pin seat are vertical walls. No supports.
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
STOCK_D = _ovr("JEZZAIL_STOCK_D", 80.0)    # GUESS
SLOT_W = 10.0                  # owner
PIN_D = 8.0                    # GUESS: M8
PIN_TOP = -32.0                # owner: bolt top under the wood surface
PIN_ABOVE_PLUNGER = 10.0       # owner: 10..20, worst case
STROKE = _ovr("JEZZAIL_STROKE", 200.0)     # GUESS
SPRING_N = _ovr("JEZZAIL_SPRING_N", 150.0)  # GUESS
MU = 0.3

CROSS_D = 5.0                  # steel pin across the slot (M5 bolt or rod)
PIN_Y = -20.0                  # its axis under the wood surface
SEAT_CLR = 0.15

PLATE_T = 8.0                  # in the 10 mm slot
STRUT_DEG = 45.0               # strut from horizontal
BIAS = 1.0                     # push line past the pin axis, turning the handle back
ENGAGE = 4.0                   # strut face ahead of the bolt edge, along the face
STRUT_UP = 5.0                 # strut face behind (above) the bolt edge
DROP = 3.0                     # the L-slot's foot is this far under its long leg
STEM = (-6.0, 8.0)             # plate in front of / round the pin, z
STEM_BOT = -28.0

FLOAT = 0.3                    # arm over the wood while pulling
ARM_T = 10.0
ARM_X = 20.0                   # arm from the plate's -x face to x = ARM_X
ARM_BACK = 55.0                # arm behind the pin
ARM_FRONT = 6.0

GRIP_D = 26.0
GRIP_H = 85.0
GRIP_X = 8.0                   # grip axis; its -x side is cut flat with the plate
GRIP_Z = 0.0

BED = 256.0
NAME = "jezzail_strut_handle"
OUT_DIR = os.path.join(REPO, "exports", NAME)

V = App.Vector
O = V(0, 0, 0)
VX, VY, VZ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ---------------------------------------------------------------- derived
R = STOCK_D / 2
pr = PIN_D / 2
x0 = -PLATE_T / 2
rc = CROSS_D / 2 + SEAT_CLR
a = math.radians(STRUT_DEG)
uz, uy = math.cos(a), math.sin(a)              # along the strut, towards the pin
nz, ny = -math.sin(a), math.cos(a)             # across it, back and up
L = (PIN_Y - BIAS * ny - PIN_TOP) / uy         # bolt edge -> foot of the perpendicular from the pin
zc = -BIAS * nz - L * uz                       # bolt top front edge
yc = PIN_Y - BIAS * ny - L * uy
zb = zc - pr                                   # bolt centre, cocked
y_plunger = PIN_TOP - PIN_ABOVE_PLUNGER
y_arm = FLOAT + DROP                           # arm underside, cocked frame
PIVOT = V(0, PIN_Y, 0)


def box(x0_, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0_, y1 - y0, z1 - z0, V(x0_, y0, z0))


def yz_prism(pts, x0_, t):
    """Closed (z, y) polygon at x = x0_, extruded t along +x."""
    w = Part.makePolygon([V(x0_, y, z) for z, y in pts] + [V(x0_, pts[0][1], pts[0][0])])
    return Part.Face(w).extrude(V(t, 0, 0))


def xcyl(r, y, z, x0_=-60.0, x1=60.0):
    return Part.makeCylinder(r, x1 - x0_, V(x0_, y, z), VX)


def stock_solid(grow=0.0, z0=-200.0, z1=500.0):
    return Part.makeCylinder(R + grow, z1 - z0, V(0, -R, z0), VZ)


# ---------------------------------------------------------------- handle (cocked frame)
def P(s, t):
    return (zc + s * uz + t * nz, yc + s * uy + t * ny)


S = L + 9.0
plate = yz_prism([P(0, -ENGAGE), P(0, STRUT_UP), P(S, STRUT_UP), P(S, -ENGAGE)], x0, PLATE_T)
plate = plate.fuse(box(x0, -x0, STEM_BOT, y_arm + 1, STEM[0], STEM[1]))
# L-slot = the cross pin's path relative to the handle: in along the leg, then up into the foot
plate = plate.cut(box(-20, 20, PIN_Y + DROP - rc, PIN_Y + DROP + rc, -300, 0))
plate = plate.cut(xcyl(rc, PIN_Y + DROP, 0))
plate = plate.cut(box(-20, 20, PIN_Y, PIN_Y + DROP, -rc, rc))
plate = plate.cut(xcyl(rc, PIN_Y, 0))
arm = box(x0, x0 + ARM_X + PLATE_T / 2, y_arm, y_arm + ARM_T, -ARM_BACK, ARM_FRONT)
arm = arm.cut(stock_solid(FLOAT + DROP))
lever = plate.fuse(arm)
gr = GRIP_D / 2
grip = Part.makeCylinder(gr, GRIP_H - gr, V(GRIP_X, y_arm + ARM_T - 1, GRIP_Z), VY)
grip = grip.fuse(Part.makeSphere(gr, V(GRIP_X, y_arm + ARM_T - 1 + GRIP_H - gr, GRIP_Z)))
grip = grip.cut(box(-100, x0, -100, 300, -100, 100))
lever = lever.fuse(grip).removeSplitter()
if len(lever.Solids) > 1:                      # slivers cut off by the L-slot
    lever = max(lever.Solids, key=lambda s: s.Volume)

# ---------------------------------------------------------------- references (world)
z_rest = zb + STROKE
slot = box(-SLOT_W / 2, SLOT_W / 2, y_plunger - 8, 1, zb - pr - 1, z_rest + 60)
wood = stock_solid(0, -150, z_rest + 100).cut(slot)
wood = wood.cut(xcyl(CROSS_D / 2, PIN_Y, 0))
cross = xcyl(CROSS_D / 2, PIN_Y, 0, -30, 30)


def bolt_at(z):
    return Part.makeCylinder(pr, PIN_TOP - y_plunger + 8, V(0, y_plunger - 8, z), VY)


def plunger_at(z):
    return box(-14, 14, y_plunger - 14, y_plunger, z - 30, z + 30).fuse(bolt_at(z))


def place(shape, dz=0.0, dy=0.0):
    s = shape.copy()
    s.translate(V(0, dy, dz))
    return s


def turn(shape, deg):
    """About the cross pin; + = grip top forward (the shot)."""
    s = shape.copy()
    s.rotate(PIVOT, VX, deg)
    return s


def clash(a_, b):
    return a_.common(b).Volume


EPS = 1e-3
bolt = bolt_at(zb - 0.05)
# the bolt's push turns the handle back until the arm's rear end is on the wood
phi_lock = 0.0
for k in range(1, 80):
    if clash(turn(lever, -0.25 * k), wood) > EPS:
        phi_lock = -0.25 * (k - 1)
        break
Lk = turn(lever, phi_lock)
phi_free = None
for k in range(1, 41):
    run = bolt_at(zb).fuse(box(-pr, pr, y_plunger, PIN_TOP, zb, zb + 60))
    if clash(turn(Lk, k), run) < EPS:
        phi_free = k
        break
F_strut = SPRING_N / math.cos(a)
h_grip = y_arm + ARM_T + GRIP_H / 2 - PIN_Y
trigger_n = F_strut * (MU * L + BIAS) / h_grip
pull = [dz for dz in range(1, 140, 3)]
checks = {
    "handle: one solid": len(lever.Solids) == 1,
    "cocked: handle clear of the bolt, pin, wood, plunger":
        max(clash(Lk, bolt), clash(Lk, cross), clash(Lk, wood), clash(Lk, plunger_at(zb))) < EPS,
    "cocked: strut holds the bolt (bolt +1 mm clashes)": clash(Lk, bolt_at(zb + 1.0)) > 0.5,
    "cocked: pin holds the handle (handle +0.5 mm forward clashes)": clash(place(Lk, 0.5), cross) > 0.05,
    "cocked: turned back %.2f deg onto the wood, no further" % phi_lock:
        phi_lock < 0 and clash(turn(lever, phi_lock - 1.0), wood) > EPS,
    "shot: bolt runs free at %s deg (<= 25)" % phi_free: phi_free is not None and phi_free <= 25,
    "shot: turning that far clears the pin and the wood":
        phi_free is not None and all(max(clash(turn(Lk, t), cross), clash(turn(Lk, t), wood)) < EPS
                                     for t in range(1, phi_free + 1, 2)),
    "pull: pin runs along the L-slot's leg (arm on the wood)":
        all(clash(place(lever, dz, -DROP), cross) < EPS for dz in pull),
    "pull: the leg's front end is the rear stop": clash(place(lever, -1.0, -DROP), cross) > 0.05,
    "let go: handle rises %.0f mm onto the pin freely" % DROP:
        all(clash(place(lever, 0, -h), cross) < EPS for h in (0.5, 1.5, 2.5)),
    "strut clear of the plunger by >= 2 mm": Lk.BoundBox.YMin >= y_plunger + 2.0,
    "plate fits the 10 mm slot": PLATE_T <= SLOT_W - 1.5,
    "pin above the bolt top by >= 4 mm": PIN_Y - CROSS_D / 2 - PIN_TOP >= 4.0,
    "STL fits the bed": max(lever.BoundBox.YLength, lever.BoundBox.ZLength) < BED - 10,
}

report = [
    NAME,
    "  slot / bolt             : slot %.0f, bolt Ø%.0f (GUESS) top %.0f under the wood, %.0f above the plunger"
    % (SLOT_W, PIN_D, -PIN_TOP, PIN_ABOVE_PLUNGER),
    "  cross pin               : Ø%.0f across the slot at %.0f under the wood, %.1f ahead of the cocked bolt"
    % (CROSS_D, -PIN_Y, -zb),
    "  strut                   : %.0f deg, %.1f from the bolt edge to the pin, push line %.1f past it; "
    "face %.0f ahead of the edge" % (STRUT_DEG, L, BIAS, ENGAGE),
    "  handle                  : plate %.0f, arm %.0f x %.0f on the wood, grip Ø%.0f x %.0f; %.0f deep"
    % (PLATE_T, ARM_BACK + ARM_FRONT, ARM_X + PLATE_T / 2, GRIP_D, GRIP_H, -lever.BoundBox.YMin),
    "  cocked                  : turned %.2f deg back onto the wood" % phi_lock,
    "  shot                    : push the grip forward, bolt free at %s deg" % phi_free,
    "  loads                   : strut %.0f N, pin %.0f N; trigger ~ F_s (mu L + bias) / h = %.0f N (F GUESS)"
    % (F_strut, F_strut, trigger_n),
    "  stroke                  : %.0f (GUESS)" % STROKE,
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


p_h = add("Strut_handle", Lk, g_print, (0.85, 0.45, 0.15))
add("Ref_cross_pin", cross, g_ref, (0.3, 0.3, 0.35))
add("Ref_stock", wood, g_ref, (0.85, 0.72, 0.50), 55)
add("Ref_bolt_plunger_cocked", plunger_at(zb), g_ref, (0.45, 0.45, 0.48))
add("Ref_handle_shot", turn(Lk, phi_free or 15), g_ref, (0.85, 0.45, 0.15), 75)
add("Ref_handle_pulling", place(lever, 30, -DROP), g_ref, (0.85, 0.45, 0.15), 85)
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewRight()
    Gui.SendMsgToActiveView("ViewFit")


def to_print(s):
    s = s.copy()
    s.rotate(O, VY, -90)                       # -x face down
    s.translate(V(0, 0, -s.BoundBox.ZMin))
    return s


doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
Part.export([p_h], os.path.join(OUT_DIR, NAME + ".step"))
import MeshPart
MeshPart.meshFromShape(Shape=to_print(lever), LinearDeflection=0.02, AngularDeflection=0.1).write(
    os.path.join(OUT_DIR, NAME + ".stl"))
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("written to", OUT_DIR)
