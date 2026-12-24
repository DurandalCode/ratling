# -*- coding: utf-8 -*-
"""
Jezzail cocking handle and trigger in one: a twist collar (v1, 2026-12-06).

The spring pushes a plunger forward in the tube; a bolt through the plunger
sticks out of a slot along the wooden stock. Pulling that bolt by hand worked,
but the hand went forward with it on the shot. Here a printed collar rides on
the stock and drags the bolt back through a one-way tooth, and a fixed ring at
the rear end of the stroke is the sear: it holds the collar, not the bolt. The
shot is a twist of the collar: the tooth slides off the bolt while the ring
still holds the collar, so the bolt flies forward through an open channel and
the collar stays in the hand.

Two printed parts:

  collar ... grip on the stock (bore over Ø STOCK_D). A hump on top carries an
             L-shaped cavity for the bolt head: channel A runs the full length,
             open at the front, closed at the rear wall; pocket B opens off it
             at the rear, and the solid in front of B is the tooth. Two lugs
             inside the rear counterbore.
  ring ..... screwed to the stock behind the slot end. On its outside, for each
             lug: entry leg, arm under a lip, safety notch in the lip, exit leg.

Cycle (pin angle c in the collar's frame, from the tooth edge, + = under the tooth):

  1 slide forward, pin in A (c = C_FIRE): the pin hits A's rear wall, the
    collar stops by itself in the right spot;
  2 twist to the stop (c = C_ENTRY, B's far wall): the pin is behind the tooth;
  3 pull back: the lugs ride down the entry legs to the arm (rear stop);
  4 ease off and twist: at c = C_LOCK the spring pushes the lugs into the
    notches; the collar holds the spring, the hand can let go (safe);
  5 shot: pull back NOTCH mm and twist to the stop (c = C_FIRE, A's far wall).
    The tooth leaves the pin at c = -half pin angle while the lugs are still
    under the lips; the pin runs forward through A and out of the collar front.
  6 twist back is not needed: at C_FIRE the lugs face the exit legs, slide on.

Model axis z forward (muzzle), the slot and the bolt on top (+y). z = 0 is the
ring's front face. Guesses until measured: SLOT_W, PIN_D, STROKE, the stock
being round over the collar's travel. From the owner (2026-12-06): the bolt
sticks out PIN_H = 10 above the wood, the slot is 32 deep to the axis (stock
Ø64).

Print: both parts front face down (the STLs are flipped): the tooth's load face
and the lips' load faces come out as top surfaces. The pocket's rear wall is a
bridge (~30 mm, supported on three sides), the lugs a 2.9 mm overhang. No supports.

Overrides before exec (prefixed, a FreeCAD session shares globals):
    JEZZAIL_STOCK_D = 64.0; JEZZAIL_PIN_H = 10.0; JEZZAIL_STROKE = 200.0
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
STOCK_D = _ovr("JEZZAIL_STOCK_D", 64.0)   # owner: 32 from the wood surface to the axis
TUBE_OD = 40.0
TUBE_ID = 36.0                 # guess, docs/human-todo.md
SLOT_W = 10.0                  # GUESS: slot in the wood and the tube
PIN_D = 8.0                    # GUESS: M8 bolt, plain shank where the tooth bears
PIN_H = _ovr("JEZZAIL_PIN_H", 10.0)       # owner: bolt above the wood surface
STROKE = _ovr("JEZZAIL_STROKE", 200.0)    # GUESS: cocked -> rest, bolt centre
PLUNGER_D = 34.0               # reference only

BORE_CLR = 0.6                 # collar bore over the wood, per side (wood is not a lathe part)
CAV_CLR_R = 1.5                # pin top vs the cavity roof
CAV_CLR_DEG = 0.4              # pin vs B's / A's far wall at the twist stops: sets lug-leg alignment
POCKET_CLR = 1.0               # pocket length = PIN_D + 2 x this
WALL = 4.0                     # collar wall over the stock
HUMP_WALL = 3.0                # roof and sides of the cavity
REAR_WALL = 4.0                # between the counterbore and the pocket
COLLAR_LEN = 120.0             # grip

RING_BORE_CLR = 0.2            # ring on the stock, screwed
RING_WALL = 6.0                # ring radial thickness
GROOVE = 3.0                   # leg / arm depth in the ring
LIP = 6.0                      # ring front -> arm
LUG_W = 6.0                    # lug width (arc) and axial length
LUG_L = 6.0
LUG_CLR = 0.5                  # per side, lug in the legs / arm / radially
NOTCH = 2.0                    # safety notch depth into the lip; 0 = no safe position
RIB = 3.5                      # lip between the entry leg and the notch, arc mm
RING_TAIL = 10.0               # behind the arm, carries the screws
SCREW_D = 3.5                  # ST3.5 wood screws, clearance
CB_CLR = 0.4                   # collar counterbore over the ring, per side
LOCK_MARGIN_DEG = 2.5          # pin past the tooth edge in the safe position
RELEASE_LUG_OVERLAP = 0.6      # lug share still under the lip when the tooth lets go

BED = 256.0
NAME = "jezzail_twist_collar"
OUT_DIR = os.path.join(REPO, "exports", NAME)

V = App.Vector
VZ = V(0, 0, 1)
O = V(0, 0, 0)

# ---------------------------------------------------------------- derived
r_s = STOCK_D / 2
r_bore = r_s + BORE_CLR
r_pin_top = r_s + PIN_H
r_cav = r_pin_top + CAV_CLR_R
r_hump = r_cav + HUMP_WALL
r_out = r_bore + WALL
r_ring_in = r_s + RING_BORE_CLR
r_ring = r_ring_in + RING_WALL
r_groove = r_ring - GROOVE
r_cb = r_ring + CB_CLR
r_cb_out = r_cb + 3.5
r_lug_in = r_groove + LUG_CLR
r_lug_mid = (r_lug_in + r_cb) / 2

hw = math.degrees(math.asin(PIN_D / 2 / r_bore))          # pin half angle at the bore edge
lug_deg = math.degrees(LUG_W / r_ring)
leg_deg = math.degrees((LUG_W + 2 * LUG_CLR) / r_ring)
rib_deg = math.degrees(RIB / r_ring)

C_LOCK = math.ceil(hw + LOCK_MARGIN_DEG)
C_ENTRY = math.ceil(C_LOCK + leg_deg + rib_deg)            # entry leg + rib + notch side by side
# release at c = -hw; the exit leg's near edge must leave RELEASE_LUG_OVERLAP of the lug under the lip
C_FIRE = -math.ceil(hw + leg_deg / 2 - lug_deg / 2 + RELEASE_LUG_OVERLAP * lug_deg)
A_LO = C_FIRE - hw - CAV_CLR_DEG                           # A's far wall: fire stop
B_HI = C_ENTRY + hw + CAV_CLR_DEG                          # B's far wall: entry stop
TH_E, TH_L, TH_F, TH_REL = -C_ENTRY, -C_LOCK, -C_FIRE, hw  # collar turn for each state (c = -theta)
hump_wall_deg = math.degrees(HUMP_WALL / r_bore)

# collar, local z from its rear face
CB_L = LIP + LUG_L + 2 * LUG_CLR + 1.0                    # counterbore: ring front clears the step
z_pocket0 = CB_L + REAR_WALL
z_pocket1 = z_pocket0 + PIN_D + 2 * POCKET_CLR            # tooth's load face
pin_local = z_pocket1 - PIN_D / 2                         # pin centre against the tooth

# ring, world z (front face 0, rear -RING_L)
z_arm1 = -LIP
z_arm0 = z_arm1 - LUG_L - 2 * LUG_CLR
RING_L = LIP + (z_arm1 - z_arm0) + RING_TAIL

# collar positions (rear face z)
z_c_cock = z_arm0                                          # lugs on the arm's rear wall
z_c_rel = z_arm1 - LUG_L                                   # lugs against the lip
z_c_lock = z_c_rel + NOTCH
z_pin_cock = z_c_cock + pin_local
z_pin_lock = z_c_lock + pin_local
z_pin_rest = z_pin_cock + STROKE
z_c_front = z_pin_rest - (z_pocket0 + PIN_D / 2)          # pin on A's rear wall
z_slot0 = z_pin_cock - PIN_D / 2 - 1.0
z_slot1 = z_pin_rest + PIN_D / 2 + 1.0


def sector(r_in, r_out_, z0, z1, a0, a1):
    s = Part.makeCylinder(r_out_, z1 - z0, V(0, 0, z0), VZ, a1 - a0)
    if r_in > 0:
        s = s.cut(Part.makeCylinder(r_in, z1 - z0 + 2, V(0, 0, z0 - 1), VZ))
    s.rotate(O, VZ, a0)
    return s


def at(shape, theta, z):
    s = shape.copy()
    s.rotate(O, VZ, theta)
    s.translate(V(0, 0, z))
    return s


# ---------------------------------------------------------------- collar (local)
body = Part.makeCylinder(r_out, COLLAR_LEN)
body = body.fuse(Part.makeCylinder(r_cb_out, CB_L))
body = body.fuse(Part.makeCone(r_cb_out, r_out, r_cb_out - r_out, V(0, 0, CB_L)))   # 45 deg in print
hump_a0 = 90 + A_LO - hump_wall_deg
hump_a1 = 90 + B_HI + hump_wall_deg
body = body.fuse(sector(r_bore + 1, r_hump, 0, COLLAR_LEN, hump_a0, hump_a1))
body = body.cut(Part.makeCylinder(r_bore, COLLAR_LEN + 2, V(0, 0, -1)))
body = body.cut(Part.makeCylinder(r_cb, CB_L + 1, V(0, 0, -1)))
body = body.cut(sector(r_bore - 1, r_cav, z_pocket0, COLLAR_LEN + 1, 90 + A_LO, 90))   # channel A
body = body.cut(sector(r_bore - 1, r_cav, z_pocket0, z_pocket1, 90, 90 + B_HI))        # pocket B
body = body.cut(Part.makeCone(r_bore + 1.0, r_bore, 1.0, V(0, 0, COLLAR_LEN - 1.0)))   # front lead-in
for a in (0, 180):
    body = body.fuse(sector(r_lug_in, r_cb + 0.3, 0, LUG_L, a - lug_deg / 2, a + lug_deg / 2))
collar = body.removeSplitter()

# ---------------------------------------------------------------- ring (world, fixed)
ring = Part.makeCylinder(r_ring, RING_L, V(0, 0, -RING_L))
ring = ring.cut(Part.makeCylinder(r_ring_in, RING_L + 2, V(0, 0, -RING_L - 1)))
for base in (0, 180):
    def g(z0, z1, a, w):
        return sector(r_groove, r_ring + 1, z0, z1, base + a - w / 2, base + a + w / 2)
    arm = sector(r_groove, r_ring + 1, z_arm0, z_arm1,
                 base + TH_E - leg_deg / 2, base + TH_F + leg_deg / 2)
    ring = ring.cut(arm)
    ring = ring.cut(g(z_arm0, 1, TH_E, leg_deg))                    # entry leg
    ring = ring.cut(g(z_arm0, 1, TH_F, leg_deg))                    # exit leg
    if NOTCH > 0:
        ring = ring.cut(g(z_arm0, z_arm1 + NOTCH, TH_L, leg_deg))   # safety notch
z_screw = -RING_L + RING_TAIL / 2
for a in (90, 210, 330):
    d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
    ring = ring.cut(Part.makeCylinder(SCREW_D / 2, RING_WALL + 4, d * (r_ring_in - 2) + V(0, 0, z_screw), d))
ring = ring.removeSplitter()

# ---------------------------------------------------------------- references
stock = Part.makeCylinder(r_s, z_pin_rest + 160 + 60, V(0, 0, -60))
slot = Part.makeBox(SLOT_W, r_s, z_slot1 - z_slot0, V(-SLOT_W / 2, TUBE_OD / 2 - 3, z_slot0))
stock = stock.cut(Part.makeCylinder(TUBE_OD / 2, z_pin_rest + 400, V(0, 0, -61))).cut(slot)
tube = Part.makeCylinder(TUBE_OD / 2, z_pin_rest + 340, V(0, 0, -60))
tube = tube.cut(Part.makeCylinder(TUBE_ID / 2, z_pin_rest + 342, V(0, 0, -61))).cut(slot)


def pin_at(z):
    p = Part.makeCylinder(PIN_D / 2, r_pin_top, V(0, 0, z), V(0, 1, 0))
    return p.fuse(Part.makeCylinder(PLUNGER_D / 2, 60, V(0, 0, z - 30)))


def pin_only(z):
    return Part.makeCylinder(PIN_D / 2, r_pin_top, V(0, 0, z), V(0, 1, 0))


def pin_run(z0, z1):
    """Pin swept forward from z0 to z1 (the shot)."""
    return Part.makeCylinder(PIN_D / 2, r_pin_top, V(0, 0, z0), V(0, 1, 0)).fuse(
        Part.makeBox(PIN_D, r_pin_top, z1 - z0, V(-PIN_D / 2, 0, z0))).fuse(
        Part.makeCylinder(PIN_D / 2, r_pin_top, V(0, 0, z1), V(0, 1, 0)))


def clash(a, b):
    return a.common(b).Volume


EPS = 1e-3
c_cock = at(collar, TH_E, z_c_cock)
c_lock = at(collar, TH_L, z_c_lock)
c_rel = at(collar, TH_REL + 0.5, z_c_rel)
c_fire = at(collar, TH_F, z_c_rel)
c_front_f = at(collar, TH_F, z_c_front)
c_front_e = at(collar, TH_E, z_c_front)
pin_cock = pin_only(z_pin_cock - 0.05)
pin_lock = pin_only(z_pin_lock - 0.05)
pin_rel = pin_only(z_c_rel + pin_local - 0.05)
shot = pin_run(z_c_rel + pin_local - 0.05, z_c_rel + COLLAR_LEN + PIN_D)
slide = pin_run(z_pin_rest, z_pin_rest + 0.01)


def tooth_holds(col, z_pin):
    """Pushing the pin 1 mm forward runs it into the tooth."""
    return clash(col, pin_only(z_pin + 1.0)) > 1.0


bb_c = collar.BoundBox
checks = {
    "collar: one solid": len(collar.Solids) == 1,
    "ring: one solid": len(ring.Solids) == 1,
    "cocked (lugs on the arm's rear wall): collar clear of the ring": clash(c_cock, ring) < EPS,
    "cocked: pin against the tooth, no overlap": clash(c_cock, pin_cock) < EPS and tooth_holds(c_cock, z_pin_cock - 0.05),
    "safe: lugs in the notches clear of the ring": clash(c_lock, ring) < EPS,
    "safe: tooth still holds the pin": clash(c_lock, pin_lock) < EPS and tooth_holds(c_lock, z_pin_lock - 0.05),
    "safe: lug can't slide forward out of the notch": clash(at(collar, TH_L, z_c_lock + 1.0), ring) > 1.0,
    "release (tooth edge + 0.5 deg): lugs still under the lips": clash(at(collar, TH_REL + 0.5, z_c_rel + 1.0), ring) > 1.0,
    "release: pin flies through A and out of the collar front": clash(c_rel, shot) < EPS,
    "fire stop: pin flies through A": clash(c_fire, shot) < EPS,
    "fire stop: lugs face the exit legs (collar slides off)": clash(at(collar, TH_F, z_c_rel + LIP + 2), ring) < EPS,
    "entry stop: lugs drop into the entry legs": clash(at(collar, TH_E, z_c_rel + LIP + 2), ring) < EPS,
    "front: pin enters A at the fire stop, stops on A's rear wall":
        clash(c_front_f, slide) < EPS and clash(at(collar, TH_F, z_c_front + 1.0), slide) > 1.0,
    "front: twist to the entry stop clears the pin": clash(c_front_e, slide) < EPS,
    "front, entry stop: tooth catches the pin on the pull": clash(at(collar, TH_E, z_c_front - 2.5), slide) > 1.0,
    "pocket rib between entry leg and notch >= %.1f mm" % RIB:
        math.radians(TH_L - leg_deg / 2 - (TH_E + leg_deg / 2)) * r_ring >= RIB - 0.05,
    "pin in the slot at the cocked end, slot ends in front of the ring": z_slot0 > 1.0,
    "collar bore clears the stock": r_bore > r_s,
    "STLs fit the bed": max(bb_c.XLength, bb_c.YLength, bb_c.ZLength) < BED - 10,
}

report = [
    NAME,
    "  stock / slot / bolt      : Ø%.0f, slot %.0f (GUESS), bolt Ø%.0f (GUESS) %.0f above the wood"
    % (STOCK_D, SLOT_W, PIN_D, PIN_H),
    "  stroke                   : %.0f (GUESS): bolt z %.1f cocked -> %.1f rest" % (STROKE, z_pin_cock, z_pin_rest),
    "  collar                   : bore Ø%.1f, body Ø%.1f, hump to R%.1f over %.0f deg, rear Ø%.1f; %.0f long"
    % (2 * r_bore, 2 * r_out, r_hump, hump_a1 - hump_a0, 2 * r_cb_out, COLLAR_LEN),
    "  cavity                   : channel A %.1f..0 deg, pocket B 0..%.1f deg x %.0f mm; pin half angle %.2f"
    % (A_LO, B_HI, z_pocket1 - z_pocket0, hw),
    "  twist (pin c in collar)  : entry %+d, safe %+d, tooth lets go %+.1f, fire stop %+d -> %d deg in all"
    % (C_ENTRY, C_LOCK, -hw, C_FIRE, C_ENTRY - C_FIRE),
    "  ring                     : Ø%.1f / Ø%.1f x %.0f; lip %.0f, arm %.0f, notch %.0f; 2 x (entry, notch, exit)"
    % (2 * r_ring, 2 * r_ring_in, RING_L, LIP, z_arm1 - z_arm0, NOTCH),
    "  lugs                     : 2 x %.0f x %.0f, %.1f deep in the groove" % (LUG_W, LUG_L, r_cb - r_lug_in),
    "  collar travel            : rear face z %.1f (cocked) .. %.1f (front)" % (z_c_cock, z_c_front),
    "  volume                   : collar %.1f cm3, ring %.1f cm3 (~%.0f g PLA solid)"
    % (collar.Volume / 1000, ring.Volume / 1000, (collar.Volume + ring.Volume) / 1000 * 1.24),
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


p_collar = add("Collar", c_lock, g_print, (0.85, 0.45, 0.15))
p_ring = add("Sear_ring", ring, g_print, (0.30, 0.45, 0.70))
add("Ref_stock", stock, g_ref, (0.85, 0.72, 0.50), 55)
add("Ref_tube", tube, g_ref, (0.95, 0.95, 0.95), 60)
add("Ref_bolt_safe", pin_at(z_pin_lock), g_ref, (0.55, 0.55, 0.55))
add("Ref_bolt_rest", pin_at(z_pin_rest), g_ref, (0.55, 0.55, 0.55), 60)
add("Ref_collar_front", c_front_e, g_ref, (0.85, 0.45, 0.15), 75)
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")


def flipped(s):
    s = s.copy()
    s.rotate(O, V(1, 0, 0), 180)                   # front face down
    s.translate(V(0, 0, -s.BoundBox.ZMin))
    return s


collar_print = flipped(collar)
ring_print = flipped(ring)
doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
Part.export([p_collar, p_ring], os.path.join(OUT_DIR, NAME + ".step"))
import MeshPart
for shp, fn in ((collar_print, "jezzail_collar.stl"), (ring_print, "jezzail_sear_ring.stl")):
    MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.02, AngularDeflection=0.1).write(
        os.path.join(OUT_DIR, fn))
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("written to", OUT_DIR)
