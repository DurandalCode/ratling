# -*- coding: utf-8 -*-
"""
Jezzail cocking and firing key for the J-slot (v1, 2026-12-06).

The jezzail already has its sear: the slot in the wooden stock (12 mm) ends in a
J. Pull the plunger's bolt back to the end, over to the right, and the spring
pushes it forward into the J's pocket (Ø16, ~10 mm ahead of the cross channel).
To fire: back out of the pocket, left into the slot, and the spring throws the
plunger. The bolt's top is 32 mm under the wood surface and 10..20 mm of it
stands above the tube (owner, 2026-12-06). The friend did all this with a rod
screwed into the plunger, so the rod and its grip flew forward on the shot.

This key is not fixed to anything:

  rod ...... a metal rod Ø11 that fits the 12 mm slot, the channel and the pocket.
             Its lower end is drilled Ø8.4 x 8.5 over the bolt top and half of
             the wall is sawn off: a half-pipe. Facing forward (the closed side
             ahead of the bolt) it pulls the bolt back and pushes it left and
             right: it walks the bolt through the J both ways;
  grip ..... printed T-handle on the rod's top end, an arrow on top showing the
             open side, an M4 set screw.

Cocking: key on the bolt, back to the end, right, let go forward into the pocket.
The wood now holds the spring; lift the key off. Firing: key on the bolt, back
out of the pocket, left into the slot (now the half-pipe holds the spring),
then turn the grip half a turn: the open side comes round to the front and the
bolt leaves the key forward. The key stays in the hand.

The half-pipe has to be metal (aluminium or steel): its wall at the bottom of
the 12 mm slot is 1.3 mm; PLA there would split on the first pull.

Model axes: z forward (muzzle), y up, y = 0 the wood surface over the slot, x
across (+x = the J's side). z = 0 is the slot's rear end (bolt centre there).

GUESSES: bolt M8 (Ø8), the J's sideways reach J_X, spring 150 N, the wood
outside the J (drawn as a local block).

Print: grip upside down, its flat top on the bed (the arrow is engraved there);
hub and bore grow up. No supports.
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
HOLE_D = 16.0                  # owner: the J's round end
CURL = 10.0                    # owner (~1 cm): pocket centre ahead of the cross channel
J_X = 20.0                     # GUESS: pocket centre right of the slot centre line
BOLT_D = _ovr("JEZZAIL_BOLT_D", 8.0)        # GUESS: M8
BOLT_TOP = -32.0               # owner: under the wood surface
BOLT_SHOW = _ovr("JEZZAIL_BOLT_SHOW", 10.0)  # owner: 10..20 above the tube, worst case
SPRING_N = _ovr("JEZZAIL_SPRING_N", 150.0)  # GUESS
MU = 0.3
STROKE = 200.0                 # GUESS

ROD_D = 11.0                   # metal rod, 0.5 per side in the 12 mm slot
BORE_D = BOLT_D + 0.4
BORE_H = BOLT_SHOW - 1.5       # stays 1.5 above the tube
TUBE_CLR = 1.5
ROD_OVER_WOOD = 15.0           # rod bottom of the hub above the wood
HUB_D, HUB_H = 24.0, 30.0
BAR_D, BAR_L = 18.0, 100.0     # T-bar, flat on top
BAR_FLAT = 3.0
ARROW_DEPTH = 0.6
SETSCREW_D = 3.3               # M4 pilot
AL_YIELD = 150.0               # MPa, 6060-T6 order

BED = 256.0
NAME = "jezzail_twist_key"
OUT_DIR = os.path.join(REPO, "exports", NAME)

V = App.Vector
O = V(0, 0, 0)
VX, VY, VZ = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ---------------------------------------------------------------- derived
br = BOLT_D / 2
rr = ROD_D / 2
y_tube = BOLT_TOP - BOLT_SHOW
y_rod0 = BOLT_TOP - BORE_H                      # rod end
y_hub0 = ROD_OVER_WOOD
y_bar = y_hub0 + HUB_H                          # bar axis
rod_len = (y_hub0 + HUB_H - 4) - y_rod0
hole_r = HOLE_D / 2
z_pocket = CURL + hole_r - br                   # bolt pressed to the pocket's front
J_POS = {"slot end": (0.0, 0.0), "channel end": (J_X, 0.0), "pocket": (J_X, z_pocket)}


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def ycyl(r, x, z, y0, y1):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), VY)


# ---------------------------------------------------------------- key (frame: bolt axis x = z = 0)
rod = ycyl(rr, 0, 0, y_rod0, y_hub0 + HUB_H - 4)
rod = rod.cut(ycyl(BORE_D / 2, 0, 0, y_rod0 - 1, BOLT_TOP))
rod = rod.cut(box(-rr - 1, rr + 1, y_rod0 - 1, BOLT_TOP, -rr - 1, 0))   # open side: back (-z)
rod = rod.removeSplitter()

hub = ycyl(HUB_D / 2, 0, 0, y_hub0, y_bar)
bar = Part.makeCylinder(BAR_D / 2, BAR_L, V(-BAR_L / 2, y_bar, 0), VX)
bar = bar.fuse(Part.makeSphere(BAR_D / 2, V(-BAR_L / 2, y_bar, 0)))
bar = bar.fuse(Part.makeSphere(BAR_D / 2, V(BAR_L / 2, y_bar, 0)))
grip = hub.fuse(bar)
y_top = y_bar + BAR_D / 2 - BAR_FLAT
grip = grip.cut(box(-100, 100, y_top, y_top + 50, -50, 50))
grip = grip.cut(ycyl(rr + 0.15, 0, 0, y_hub0 - 1, y_hub0 + HUB_H - 4))   # rod bore, 4 mm floor
grip = grip.cut(Part.makeCylinder(SETSCREW_D / 2, HUB_D, V(0, y_hub0 + 8, 0), VX))
# arrow on the flat top, pointing at the open side (back, -z)
arrow = Part.Face(Part.makePolygon([V(-1.5, y_top - ARROW_DEPTH, 8), V(1.5, y_top - ARROW_DEPTH, 8),
                                    V(1.5, y_top - ARROW_DEPTH, -2), V(4, y_top - ARROW_DEPTH, -2),
                                    V(0, y_top - ARROW_DEPTH, -8), V(-4, y_top - ARROW_DEPTH, -2),
                                    V(-1.5, y_top - ARROW_DEPTH, -2), V(-1.5, y_top - ARROW_DEPTH, 8)]))
grip = grip.cut(arrow.extrude(V(0, ARROW_DEPTH + 1, 0))).removeSplitter()

# ---------------------------------------------------------------- references (world)
wood = box(-30, 40, y_tube, 0, -40, STROKE + 40)
j_cut = box(-SLOT_W / 2, SLOT_W / 2, y_tube - 1, 1, 0, STROKE + 50)
j_cut = j_cut.fuse(ycyl(SLOT_W / 2, 0, 0, y_tube - 1, 1))
j_cut = j_cut.fuse(box(0, J_X, y_tube - 1, 1, -SLOT_W / 2, SLOT_W / 2))
j_cut = j_cut.fuse(ycyl(SLOT_W / 2, J_X, 0, y_tube - 1, 1))
j_cut = j_cut.fuse(box(J_X - SLOT_W / 2, J_X + SLOT_W / 2, y_tube - 1, 1, 0, CURL))   # smooth bend, as carved
j_cut = j_cut.fuse(ycyl(hole_r, J_X, CURL, y_tube - 1, 1))
wood = wood.cut(j_cut)
plunger = box(-17, 17, y_tube - 20, y_tube, -40, STROKE + 40)


def bolt_at(x, z):
    return ycyl(br, x, z, y_tube - 6, BOLT_TOP)


def place(shape, x=0.0, z=0.0, turn=0.0):
    s = shape.copy()
    if turn:
        s.rotate(O, VY, turn)
    s.translate(V(x, 0, z))
    return s


def clash(a, b):
    return a.common(b).Volume


EPS = 1e-3
key = rod.fuse(grip)
# key walks the bolt through the J: rod clear of the wood at every point of the path
# (with the key on, the rod stops on the pocket's front before the bolt does: lift the key, the bolt drops in)
z_pocket_key = CURL + hole_r - rr - 0.05
path = [(0.0, z) for z in (60, 30, 0)] + [(x, 0.0) for x in (5, 10, 15, J_X)] + \
       [(J_X, z) for z in (4, 8, z_pocket_key)]
# shot: the half-pipe must leave the strip ahead of the bolt
run = bolt_at(0, 0).fuse(box(-br, br, y_tube - 6, BOLT_TOP, 0, 60))
turn_free = None
for t in range(90, 200, 3):
    if clash(place(rod, 0, -0.05, t), run) < EPS:
        turn_free = t
        break
# loads
lever = y_hub0 - (BOLT_TOP - BORE_H / 2)
M_rod = SPRING_N * lever
s_rod = M_rod / (math.pi * ROD_D ** 3 / 32)
t_w = (ROD_D - BORE_D) / 2
rm = (ROD_D + BORE_D) / 4
I_half = rm ** 3 * t_w * (math.pi / 2 - 4 / math.pi)
c_half = rm * (1 - 2 / math.pi) + t_w / 2
s_half = SPRING_N * BORE_H / 2 / (I_half / c_half)
twist = MU * SPRING_N * BORE_D / 2 / 1000

checks = {
    "rod / grip: one solid each": len(rod.Solids) == 1 and len(grip.Solids) == 1,
    "rod fits the slot, channel and pocket (clear of the wood along the J; in the pocket the bolt is %.1f short)"
    % (z_pocket - z_pocket_key):
        all(clash(place(rod, x, z), wood) < EPS for x, z in path),
    "rod end clear of the tube by >= %.1f" % TUBE_CLR: y_rod0 - y_tube >= TUBE_CLR - 1e-6,
    "grip clear of the wood": y_hub0 > 0,
    "half-pipe ahead: pulls the bolt back (bolt +1 forward clashes)": clash(rod, bolt_at(0, 1.0)) > 0.5,
    "half-pipe pushes left and right (bolt +/-1 sideways clashes)":
        clash(rod, bolt_at(1.0, 0)) > 0.2 and clash(rod, bolt_at(-1.0, 0)) > 0.2,
    "bolt sits in the bore (no clash at the centre)": clash(rod, bolt_at(0, 0)) < EPS,
    "shot: bolt leaves forward after %s deg of turn (<= 180)" % turn_free:
        turn_free is not None and turn_free <= 180,
    "pocket holds the bolt: straight left from the pocket runs into the wood":
        clash(bolt_at(J_X - 8.0, z_pocket), wood) > 0.5,
    "rod bending at the grip %.0f MPa <= yield / 2" % s_rod: s_rod <= AL_YIELD / 2,
    "half-pipe wall %.0f MPa <= yield / 2" % s_half: s_half <= AL_YIELD / 2,
    "grip fits the bed": BAR_L + BAR_D < BED - 10,
}
report = [
    NAME,
    "  J                       : slot %.0f, pocket Ø%.0f %.0f ahead of the channel, %.0f right (GUESS)"
    % (SLOT_W, HOLE_D, CURL, J_X),
    "  bolt                    : Ø%.0f (GUESS), top %.0f under the wood, %.0f above the tube" % (BOLT_D, -BOLT_TOP, BOLT_SHOW),
    "  rod                     : metal Ø%.0f x %.0f; end bored Ø%.1f x %.1f, back half of the wall sawn off"
    % (ROD_D, rod_len, BORE_D, BORE_H),
    "  grip                    : T %.0f x Ø%.0f, hub Ø%.0f x %.0f, %.0f over the wood; M4 set screw, arrow"
    % (BAR_L, BAR_D, HUB_D, HUB_H, ROD_OVER_WOOD),
    "  shot                    : turn the grip %s deg (either way), twist ~ mu F r = %.2f N m"
    % (turn_free, twist),
    "  loads at %.0f N         : rod %.0f MPa, half-pipe wall (%.1f) %.0f MPa, both metal"
    % (SPRING_N, s_rod, t_w, s_half),
    "  grip volume             : %.1f cm3 (~%.0f g PLA)" % (grip.Volume / 1000, grip.Volume / 1000 * 1.24),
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
g_buy = doc.addObject("App::DocumentObjectGroup", "Metal")
g_ref = doc.addObject("App::DocumentObjectGroup", "Reference")


def add(name, shape, group, color, transp=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    group.addObject(o)
    if App.GuiUp:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    return o


p_grip = add("Key_grip", grip, g_print, (0.85, 0.45, 0.15))
add("Key_rod", rod, g_buy, (0.75, 0.75, 0.78))
add("Ref_stock_J", wood, g_ref, (0.85, 0.72, 0.50), 55)
add("Ref_plunger", plunger, g_ref, (0.95, 0.95, 0.95), 70)
add("Ref_bolt_firing", bolt_at(0, 0), g_ref, (0.35, 0.35, 0.4))
add("Ref_bolt_pocket", bolt_at(J_X, z_pocket), g_ref, (0.35, 0.35, 0.4), 50)
add("Ref_key_shot", place(key, 0, 0, turn_free or 180), g_ref, (0.85, 0.45, 0.15), 75)
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")


def to_print(s):
    s = s.copy()
    s.rotate(O, VX, 90)                    # +y -> +z
    s.rotate(O, VX, 180)                   # flat top down
    s.translate(V(0, 0, -s.BoundBox.ZMin))
    return s


doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
Part.export([p_grip], os.path.join(OUT_DIR, NAME + ".step"))
import MeshPart
MeshPart.meshFromShape(Shape=to_print(grip), LinearDeflection=0.02, AngularDeflection=0.1).write(
    os.path.join(OUT_DIR, "jezzail_key_grip.stl"))
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("written to", OUT_DIR)
