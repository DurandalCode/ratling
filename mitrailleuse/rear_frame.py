# -*- coding: utf-8 -*-
"""
Mitrailleuse concept A, v2 (2026-12-24): everything behind the pack on the bought 3/2 valves. The valve head
(valve_head.py), the face cam on bench E's drive (drive.py) and the rear grip with the supply cock (FreeCAD 1.0).
Both 16 and 19; BENCH = True builds bench F, the head bench on four valves (docs/test-plan.md).

Frame as pack_frame.py: z along the barrels (+z to the muzzle), y up, x to the gunner's left. drive.py's frame is
this one shifted by Z0 (its base's top is the head plate's front face); valve_head.py's is this one turned over x
(y and z change sign) with its z = 0, the valve plate's front face, at ZV. Muzzle to breech:

    valve plate . valve_head.py's: the pack's rails end in its four bosses (M3 grubs, as the pack's plates); the
                  pedestal, the cage and the retainer carry the ring of valves, buttons back. Its front face is
                  ZV, set so the pilot hoses' layer (pilot_hoses.py) fits before the modules' collets.
    struts ...... four Al tubes 12 x 1 on M6 studs, in valve gaps at r 92, from the valve plate's back face to
                  the head plate. A straight A tube or a rail behind the valve plate cannot both be at 19: one
                  valve is always within 2.4 deg of a rail (valve_head.py).
    face cam .... valve_head.py's disc and hold lobe on a hub that bolts to bench E's cam seat with its three
                  M3 x 30 (their nuts in counterbores, as on the drum). The hub stands CAM_CLEAR off the
                  slip clutch's stud: the cam's disc reaches over the layshaft (r 78.75) at 16 and at 19. Turned
                  so that at home (the stop's notch) the lobe is at valve_rotor.py's parking phase: two buttons
                  down, none on a ramp. An upper shaft collar on its face holds the stack.
    drive ....... bench E's as it is, on the head plate instead of the bench base: housing, stop disc (one each
                  for 16 and 19), gear, trip cam, slip clutch, stop lever with its disconnector, the trigger arm
                  with another end. Its bevel box goes behind the plate (turned over x), the layshaft through the
                  plate into it, the crank out at the right, as v1.
    head plate .. printed, R 104: drive.py's base features (layshaft's boss and 608, pivot post with its rib, the
                  springs' seats, the housing's M4 with nuts behind), the four struts' holes, the bevel box's ear,
                  and the grip's tab underneath.
    stop rod .... steel wire from the trigger arm's end (on the pivot-pin line, past the pin) down to the grip's
                  lever horn under the tab, as v1.
    grip ........ a spade grip under the tab, a lever in front of it like a fire extinguisher's (the gatling's
                  two stages): 0..ALPHA[0] the lever presses the supply cock's button through a sprung
                  plunger (air on); ALPHA[0]..ALPHA[1] its horn takes up the rod's slack and pulls it down by the
                  stop's travel (the volley). Let go: the rod's spring and the cock's own spring bring everything
                  back; the rotor stops on a step or at home, the cock vents the header.
    supply cock . the 20th valve (the 16 keeps 4 spares, the 19 this one): P from the receiver's hose at the grip's
                  foot, A to the head's header, R to a Ø0.5 jet. Let go, the header and every pressed valve's pilot
                  bleed out through the jet slowly, so the charged chambers drain back without firing (the nipple
                  head's quiet dump, docs/rotor.md); to be tried on bench F.

BENCH = True: bench F, the 19 ring with VALVES four valves (one fired, the two parked down, one to come), the same
printed parts as the gun (valve plate, cage, retainer, cam, head plate, grip), the rails as four stubs into a
printed foot: it stands on its muzzle side, the crank on top. The modules lie beside it on their hoses.

HEAD_N = 19 before exec builds the 19's (exports/rear_frame19/), BENCH = True bench F (exports/valve_head_bench/).
Run inside FreeCAD (or freecadcmd):
    REPO = '/Users/<you>/ratling'
    exec(open(REPO + '/mitrailleuse/rear_frame.py').read())
Prints a report with [OK ] / [FAIL] checks and writes exports/rear_frame/ (STEP, STL in print orientation, FCStd).

v1 (2026-11, kept below for history; the code is in git): bench C's nipple head (rotor_bench.py) as it was, four
quarter blocks on twelve posts on a head plate R 98 that the rails ended in; its bevel box behind the plate, the
stop's pull rod down to a tab for a grip not drawn. The nipple head failed on bench B (2026-11-10).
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
try:
    HEAD_N                  # barrels: 16 or 19
except NameError:
    HEAD_N = 16
try:
    BENCH                   # bench F: four valves of the 19, rail stubs, a foot
except NameError:
    BENCH = False
if BENCH:
    HEAD_N = 19
# the frame's parameters and functions, without its build, checks and export
PACK_FRAME_LIBRARY = True
exec(open(os.path.join(REPO, "mitrailleuse", "pack_frame.py"), encoding="utf-8").read()
     .split("\n# ---------------------------------------------------------------- build")[0])
# bench E's drive (its frame: z up along the rotor's axis, z = 0 the base's top)
D = {"REPO": REPO, "DRIVE_LIBRARY": True}
exec(open(os.path.join(REPO, "mitrailleuse", "drive.py"), encoding="utf-8").read(), D)
# the valve head, without its checks and document (its frame: muzzle face z = 0, buttons toward +z)
H = {"REPO": REPO, "HEAD_N": HEAD_N, "__name__": "valve_head"}
exec(open(os.path.join(REPO, "mitrailleuse", "valve_head.py"), encoding="utf-8").read()
     .split("\n# ---------------------------------------------------------------- checks")[0], H)
VR = H["VR"]

NAME = "valve_head_bench" if BENCH else ("rear_frame" if HEAD_N == 16 else "rear_frame%d" % HEAD_N)
OUT_DIR = os.path.join(REPO, "exports", NAME)
Y = V(0, 1, 0)
O = V(0, 0, 0)

# ---------------------------------------------------------------- parameters
ZV = -108.0                 # valve plate's front face: the pilot hoses' layer fits before the collets at z -55
CAM_CLEAR = 2.0             # the cam's back face off the slip clutch's stud end
CAM_HUB = 40.0              # its hub, from the cam seat up
CB_D = 11.0                 # counterbores for the stack's nuts and a nut driver
HP_R, HP_T = 104.0, 10.0
TAB = (80.0, -134.0)        # grip tab underneath: width across x, lower edge
GRIP_BOLTS = ((26.0, -124.0), (-26.0, -124.0))     # M4 along z through the tab
EAR_W = 23.0                # half width of the bevel box's ear
M4, M4_NUT = 4.5, (7.2, 3.5)
M6_NUT = (10.0, 5.0)
LEVER_END = (-22.0, -27.0)  # the rod's top: past the pin, on the pivot-pin line (v1)
ROD_D = 2.5
SLACK = 1.0                 # the rod's hook moves this far before it pulls
PIVOT_G = (0.0, -144.0)     # the grip lever's pivot (y, and its z is Z0 - HORN + the rod's z), axis along x
HORN = 34.0                 # lever pivot to the rod's hook, toward the muzzle
CRAMP = 32.0                # lever pivot to the cock's button, down
FINGER = 60.0               # lever pivot to the middle finger, down
COCK_APPROACH = 1.0         # the lever's plunger off the free button
F_FINGER_MAX = 40.0         # N, squeezed by four fingers
F_GRIP = 150.0              # N on the grip, leaning on it or pulling it round
STRUT_SIGMA_MAX = 60.0      # MPa in the M6 studs (8.8: 640), a tenth: they carry it as a frame
TAB_STRESS_MAX = 15.0
CLEAR = 0.5
STEEL_G = 7.85e-3
VALVE_G = VR["MASS_G"]
ELBOW_G = 8.0               # an L push-in 1/8 x 4, catalogue

# ---------------------------------------------------------------- levels and frames
z_c0 = D["z_nut1"] + 1.0 + CAM_CLEAR                    # drive frame: the cam's back face
Z0 = ZV - (z_c0 + H["z_cam_back"])                      # the head plate's front face
DZ = D["z_floor"][0] - HP_T                             # bench drive -> behind the plate: turned over x, shifted
PT = H["PLATE_T"]
z_vp = (ZV - PT, ZV)                                     # valve plate
N = HEAD_N


def from_head(s):
    s = s.copy()
    s.rotate(O, X, 180)
    s.translate(V(0, 0, ZV))
    return s


def from_drive(s):
    return s.translated(V(0, 0, Z0))


def drive_back(s):
    """Bench drive parts (bevel box, bevels, crank) to behind the head plate: z -> -z, y -> -y."""
    s = s.copy()
    s.rotate(O, X, 180)
    s.translate(V(0, 0, DZ + Z0))
    return s


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rod(d, a, b):
    a, b = V(*a), V(*b)
    return Part.makeCylinder(d / 2, (b - a).Length, a, b - a)


gun_ang = lambda a_vh: (-math.degrees(a_vh)) % 360.0     # valve_head's angles to the gun's
rg = H["rg"]
pitch, R = rg["pitch"], rg["R"]
lobe = VR["lobe_hold"](pitch)
park = VR["detent"](lobe, pitch, N)

# valves present: all, or on the bench the parked two and one either side
down = [j for j in range(N) if 0.0 <= (park["phase"] + j * pitch) % (N * pitch) <= lobe["lp"]]
VALVES = sorted({(j + k) % N for j in down for k in (-1, 0, 1)}) if BENCH else list(range(N))

# ---------------------------------------------------------------- face cam
delta = math.degrees(park["phase"] / R)                   # valve_head's cam has valve 0 on its release edge
pad = from_head(H["pad"].rotated(O, Z, delta))
disc_cam = from_head(H["disc"])
# two prints: the hub (a spacer on the seat) and the disc with its lobe; the stack's three bolts, M3 x STACK_L_GUN,
# go through both, their nuts sunk in the disc's front face
z_cam_face = Z0 + z_c0 + H["CAM_T"]                     # its front face: the lobe stands on it toward the valves
cam_hub = cyl(CAM_HUB, Z0 + D["z_seat"], Z0 + z_c0).cut(cyl(D["P"].SHAFT_BORE_D, Z0 + D["z_seat"] - 1, Z0 + z_c0 + 1))
cam_disc = disc_cam.fuse(pad).cut(cyl(D["P"].SHAFT_BORE_D, Z0 + z_c0 - 1, z_cam_face + 1))
for p in D["stack_xy"]:
    cam_hub = cam_hub.cut(cyl(3.3, Z0 + D["z_seat"] - 1, Z0 + z_c0 + 1, *p))
    cam_disc = cam_disc.cut(cyl(3.3, Z0 + z_c0 - 1, z_cam_face + 1, *p)).cut(
        G.hex_prism(5.8, z_cam_face - 2.6, z_cam_face + 1, *p))
cam_hub, cam_disc = cam_hub.removeSplitter(), cam_disc.removeSplitter()
cam = cam_hub.fuse(cam_disc)
STACK_L_GUN = 60.0
stack_tip = Z0 + D["z_head"] + STACK_L_GUN - z_cam_face     # proud of the disc's face
collar_up = cyl(D["COLLAR"][0], z_cam_face, z_cam_face + D["COLLAR"][1]).cut(cyl(8.0, z_cam_face - 1, z_cam_face + 20))
collar_lo = cyl(D["COLLAR"][0], Z0 - D["SHIM"] - D["COLLAR"][1], Z0 - D["SHIM"]).cut(cyl(8.0, Z0 - 30, Z0))
shaft = cyl(D["SHAFT_D"], Z0 - D["SHIM"] - D["COLLAR"][1] - 1.0, z_cam_face + D["COLLAR"][1] + 1.0)

# ---------------------------------------------------------------- the head's parts
valves = [from_head(H["valves"][j]) for j in VALVES]
elbows = [from_head(H["elbows"][j]) for j in VALVES]
a_hoses = [from_head(H["a_hoses"][j]) for j in VALVES]
vents = [from_head(H["vents"][j]) for j in VALVES]
p_paths = [h for h in H["paths"] if h["j"] in VALVES]
p_hoses = [from_head(s) for h, s in zip(H["paths"], H["hoses"]) if h["j"] in VALVES]
vplate = from_head(H["plate"].fuse(H["ribs"]).removeSplitter())       # the cage's ribs print with the plate, on its pedestal
cage = from_head(H["ribs"])
retainer = from_head(H["hold"])
header = from_head(H["man_p"])
struts = [from_head(s) for s in H["strut_shapes"](ZV - Z0)]
strut_xy = [(s.BoundBox.Center.x, s.BoundBox.Center.y) for s in struts]
a_ends = [(x, -y) for x, y in H["a_ends"]]               # A hoses leave the valve plate's front face here, gun xy
z_a_end = ZV + H["A_TAIL"]

# ---------------------------------------------------------------- drive parts in the gun
lay_top = D["z_apex"] - D["BI"]["small_end_z"] + D["M8_THIN"] + 0.5
layshaft = cyl(8.0, Z0 + DZ - lay_top, Z0 + D["z_nut1"] + 1.0, *D["LAY"])
bevel_box_b = D["bevel_box"].common(box(-400, 0, -60, 60, D["z_floor"][0], 400))           # without the columns
xf = (D["bevel_box"].common(box(-400, 0, -60, 60, D["z_floor"][0], D["z_floor"][1])).BoundBox.XMin, D["LAY"][0] + 17.0)
BOX_BOLTS = ((xf[0] + 7.0, 13.0), (xf[0] + 7.0, -13.0), (D["LAY"][0] + 12.0, 13.0), (D["LAY"][0] + 12.0, -13.0))
for x, y in BOX_BOLTS:                                    # M4 x 25 through plate and floor, nuts in the floor's top
    bevel_box_b = bevel_box_b.cut(cyl(M4, D["z_floor"][0] - 1, D["z_floor"][1] + 1, x, y)).cut(
        G.hex_prism(M4_NUT[0], D["z_floor"][1] - M4_NUT[1], D["z_floor"][1] + 1, x, y))
bevel_box_b = bevel_box_b.removeSplitter()
ring = D["ring"]
BRG = D["BRG"]
x_b1, x_b2, z_apex, z_lb = D["x_b1"], D["x_b2"], D["z_apex"], D["z_lb"]
drive_rear = {"box": drive_back(bevel_box_b), "bevel_lay": drive_back(D["bev_lay"]), "bevel_crank": drive_back(D["bev_crank"]),
              "crank": drive_back(D["crank"]), "crank_shaft": drive_back(D["crank_shaft"]),
              "spacer_crank": drive_back(D["spacer_crank"]),
              "bearings": drive_back(G.fuse_all([ring(BRG[0], BRG[1], (D["LAY"][0], 0, z_lb), (D["LAY"][0], 0, z_lb + BRG[2])),
                                                 ring(BRG[0], BRG[1], (x_b1[0], 0, z_apex), (x_b1[1], 0, z_apex)),
                                                 ring(BRG[0], BRG[1], (x_b2[0], 0, z_apex), (x_b2[1], 0, z_apex))]))}
z_crank = Z0 + DZ - z_apex                                  # crank shaft's axis
drive_front = {k: from_drive(D[k]) for k in ("housing", "gear", "pinion", "slip", "spacer_lay", "trip_cam", "stop_lever",
                                             "stop_lever_on", "stop_pin", "stop_pin_on", "plunger", "push_pin", "stack_bolts")}
drive_front["stop_disc"] = from_drive(D["stop_disc"][N])
head_brgs = from_drive(G.fuse_all([ring(BRG[0], BRG[1], (0, 0, 0), (0, 0, BRG[2])),
                                   ring(BRG[0], BRG[1], (0, 0, D["z_hs"] - BRG[2]), (0, 0, D["z_hs"])),
                                   ring(BRG[0], BRG[1], (D["LAY"][0], 0, D["Z_BOSS"] - BRG[2]), (D["LAY"][0], 0, D["Z_BOSS"]))]))
pivot, pin_xy, LAY = D["pivot"], D["pin_xy"], D["LAY"]
z_lev0, z_lev1, z_arm0, z_arm1 = D["z_lev0"], D["z_lev1"], D["z_arm0"], D["z_arm1"]


# ---------------------------------------------------------------- head plate (drive frame: front face z = 0)
def head_plate():
    z0, z1 = -HP_T, 0.0
    s = G.fuse_all([cyl(2 * HP_R, z0, z1), box(-TAB[0] / 2, TAB[0] / 2, TAB[1], 0, z0, z1),
                    box(xf[0] + 1.0, -60.0, -EAR_W, EAR_W, z0, z1)])
    LS, SL = D["LS_XY"], D["SPRING_LEVER"]
    s = s.fuse(G.fuse_all([cyl(32.0, -1, D["Z_BOSS"], *LAY), cyl(12.0, -1, D["z_piv"], *pivot),
                           box(pivot[0] - 14, pivot[0] + 14, pivot[1] - 6, pivot[1] + 1.5, -1, D["z_piv"]),
                           box(LS[0] - 5, LS[0] + 5, LS[1] - 6, LS[1], -1, z_lev1),
                           box(pivot[0] + 35, pivot[0] + 45, pivot[1] + D["LEVER"][2] / 2 + 14, pivot[1] + D["LEVER"][2] / 2 + 20,
                               -1, z_arm1 + 4)]))
    cuts = [rod(SL[1] + 0.4, (LS[0], LS[1] - 2, (z_lev0 + z_lev1) / 2), (LS[0], LS[1] + 1, (z_lev0 + z_lev1) / 2)),
            cyl(20.0, z0 - 1, 1)]                                                   # the lower collar
    for p in D["hb_xy"]:                                                            # M4 x 12, nuts from behind
        cuts += [cyl(4.5, z0 - 1, 1, *p), G.hex_prism(7.2, z0 - 1, z0 + 6.0, *p)]
    cuts += [cyl(BRG[0] + 0.2, D["Z_BOSS"] - BRG[2], D["Z_BOSS"] + 1, *LAY), cyl(12.0, z0 - 1, D["Z_BOSS"], *LAY)]
    cuts += [cyl(4.3, z0 - 1, D["z_piv"] + 1, *pivot), G.hex_prism(7.2, z0 - 1, z0 + 5.5, *pivot)]
    cuts += [cyl(H["STRUT_HOLE"], z0 - 1, z1 + 1, *p) for p in strut_xy]
    cuts += [cyl(M4, z0 - 1, z1 + 1, x, y) for x, y in list(BOX_BOLTS) + list(GRIP_BOLTS)]
    return s.cut(G.fuse_all(cuts)).removeSplitter()


hp = from_drive(head_plate())


# ---------------------------------------------------------------- trigger arm, stop rod
def trigger_arm():
    s = D["trigger_arm_shape"](LEVER_END[0] - 5, pivot[0] + D["TAB_AT"] + 4).fuse(cyl(8.0, z_arm0, z_arm1, *LEVER_END))
    return s.cut(cyl(ROD_D + 0.3, z_arm0 - 1, z_arm1 + 1, *LEVER_END)).removeSplitter()


arm_d = trigger_arm()
arm_pin = pivot[0] - pin_xy[0]
arm_end = pivot[0] - LEVER_END[0]
phi = D["phi_stop"]
end_travel = (D["PIN"][2] - D["PIN"][1]) * arm_end / arm_pin
arm = from_drive(arm_d)
arm_on = from_drive(D["about_pivot"](arm_d, phi))
end_on = D["turn_pt"](LEVER_END, phi)
z_rod = Z0 + z_arm0 - ROD_D / 2 - 0.3
z_pg = z_rod - HORN                                       # the grip lever's pivot, z
hook = (PIVOT_G[0], PIVOT_G[1])                          # the rod's hook at rest, on the horn


def stop_rod(top, low):
    """Straight wire from under the arm's end to the hook, its top bent up through the arm."""
    return G.fuse_all([rod(ROD_D, (top[0], top[1], z_rod), (low[0], low[1], z_rod)),
                       rod(ROD_D, (top[0], top[1], z_rod), (top[0], top[1], Z0 + z_arm1 - 0.5))])


rod_off = stop_rod(LEVER_END, hook)
rod_on = stop_rod(end_on, (hook[0] + end_on[0] - LEVER_END[0], hook[1] + end_on[1] - LEVER_END[1]))

# ---------------------------------------------------------------- grip, lever, supply cock
# the lever turns about x through the pivot; alpha > 0 squeezes it (the finger goes back, the horn down)
s_alpha = lambda a: math.sin(math.radians(a))
alpha_cock = math.degrees(math.asin((COCK_APPROACH + VR["PRESS"]) / CRAMP))
alpha_vol = math.degrees(math.asin(s_alpha(alpha_cock) + (SLACK + end_travel) / HORN))
over_travel = CRAMP * (s_alpha(alpha_vol) - s_alpha(alpha_cock))
yg, zg = PIVOT_G[1], z_pg
G_W = 28.0                                                   # grip's width across x
z_hf = zg - 7.0                                              # the grip's front face, clear of the lever's pivot boss
cock_tip = (yg - CRAMP, z_hf + 1.4)                          # the free button's tip, facing +z, a little proud of the face
FINGER_GAP = 40.0                                            # the lever's finger plate this far in front of the grip's face
P_OUT = 20.0                                                 # the plunger pin stands this far out of the lever's post
cock = H["valve_shape"](0)                                   # one bought valve, its button toward +z: 16 across x, 31.8 along y
bb0 = cock.BoundBox
cock = cock.translated(V(-bb0.Center.x, cock_tip[0] - bb0.Center.y, cock_tip[1] - bb0.ZMax))
c_bb = cock.BoundBox
grip = G.fuse_all([box(-TAB[0] / 2, TAB[0] / 2, TAB[1], TAB[1] + 14.0, c_bb.ZMin - 4.0, Z0 - HP_T),       # ear behind the tab
                   box(-G_W / 2, G_W / 2, yg - 132.0, TAB[1], c_bb.ZMin - 4.0, z_hf)])
grip = grip.cut(box(c_bb.XMin - 0.4, c_bb.XMax + 0.4, c_bb.YMin - 0.4, c_bb.YMax + 0.4, c_bb.ZMin - 0.01, zg + 5))   # the cock's pocket
grip = grip.cut(box(-6, 6, c_bb.YMin - 14, c_bb.YMin + 0.5, c_bb.ZMin + 4, c_bb.ZMax - 14))                    # its hoses, down
for x, y in GRIP_BOLTS:
    grip = grip.cut(cyl(M4, Z0 - HP_T - 16, Z0 + 1, x, y)).cut(                                              # M4 x 25, nut slid in
        box(*sorted((x - math.copysign(M4_NUT[0] / 2 + 0.2, x), x + math.copysign(40, x))), y - M4_NUT[0] / 2 - 0.2, y + M4_NUT[0] / 2 + 0.2,
            Z0 - HP_T - 15.0 - M4_NUT[1], Z0 - HP_T - 15.0))
grip = grip.fuse(G.fuse_all([rod(10.0, (-G_W / 2, yg, zg), (-G_W / 2 + 6.0, yg, zg)),                       # pivot cheeks
                             rod(10.0, (G_W / 2 - 6.0, yg, zg), (G_W / 2, yg, zg))]))
grip = grip.fuse(box(-G_W / 2, -G_W / 2 + 6.0, yg - 4.0, TAB[1], zg - 5.0, Z0 - HP_T + 0.01)).fuse(
    box(G_W / 2 - 6.0, G_W / 2, yg - 4.0, TAB[1], zg - 5.0, Z0 - HP_T + 0.01))
grip = grip.cut(rod(4.2, (-G_W / 2 - 1, yg, zg), (G_W / 2 + 1, yg, zg))).removeSplitter()


def lever_shape():
    """Plate in front of the grip from the pivot down past the finger, the horn forward to the rod's hook."""
    w = G_W - 12.4
    zf = z_hf + 2.4 + FINGER_GAP                                 # the finger plate's back face
    z_post = cock_tip[1] + COCK_APPROACH + P_OUT                  # the plunger's post, its face
    web = Part.Face(Part.makePolygon([V(0, yg + 5, zg - 4), V(0, yg + 5, zg + 5), V(0, yg - 38, zf + 6), V(0, yg - 46, zf),
                                      V(0, yg - 6, zg + 2), V(0, yg + 5, zg - 4)])).extrude(V(w, 0, 0)).translated(V(-w / 2, 0, 0))
    s = G.fuse_all([rod(10.0, (-w / 2, yg, zg), (w / 2, yg, zg)), web,
                    box(-w / 2, w / 2, yg - FINGER - 20.0, yg - 38.0, zf, zf + 6.0),
                    box(-w / 2, w / 2, yg - 4.0, yg + 4.0, zg, zg + HORN + 4.0),
                    box(-w / 2, w / 2, yg - CRAMP - 5.0, yg - CRAMP + 5.0, z_post, zf + 0.01)])   # the plunger's post
    s = s.cut(rod(4.2, (-w / 2 - 1, yg, zg), (w / 2 + 1, yg, zg)))
    s = s.cut(box(-1.6, 1.6, yg - 3.0, yg + 3.0 + SLACK, zg + HORN - ROD_D / 2 - 0.4, zg + HORN + ROD_D / 2 + 0.4))   # the hook's slot
    s = s.cut(cyl(4.2, z_post - 1.0, z_post + 20.0, 0, yg - CRAMP))                              # the plunger's bore and spring
    return s.removeSplitter()


lever = lever_shape()
turn_lever = lambda s, a: s.rotated(V(0, yg, zg), X, a)      # squeeze: the finger goes back (-z), the horn down
lever_on = turn_lever(lever, alpha_vol)

# ---------------------------------------------------------------- bench F: rail stubs and a foot
if BENCH:
    STUB = 120.0
    stubs = [cyl(RAIL[0], z_vp[0] - 0.0, ZV + STUB, *polar(RAIL_R, a)).cut(cyl(RAIL[0] - 2 * RAIL[1], z_vp[0] - 1, ZV + STUB + 1,
             *polar(RAIL_R, a))) for a in RAIL_ANGLES]
    foot = cyl(2 * (RAIL_R + 14.0), ZV + STUB - 20.0, ZV + STUB + 6.0).cut(cyl(2 * (RAIL_R - 30.0), ZV + STUB - 21, ZV + STUB + 7))
    for a in RAIL_ANGLES:
        foot = foot.cut(cyl(RAIL_HOLE, ZV + STUB - 21, ZV + STUB - 0.01, *polar(RAIL_R, a)))
        foot = foot.cut(Part.makeCylinder(GRUB[0] / 2, 16.0, V(*polar(RAIL_R, a), ZV + STUB - 10.0), V(*polar(1, a), 0)))
    foot = foot.removeSplitter()
    rail_parts = stubs
else:
    rail_parts = rails()

# ---------------------------------------------------------------- checks
checks = []
check = lambda ok, text: checks.append((text, bool(ok)))
wall = lambda a, b: a.distToShape(b)[0]
over = lambda a, b: a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.0
check(abs(RAIL_Z0 - z_vp[0]) < 1e-6 or BENCH, "rails start at the valve plate's back face, z %.0f (pack_frame.py's RAIL_Z0 %.0f)"
      % (z_vp[0], RAIL_Z0))
printed = {"head plate": hp, "valve plate": vplate, "retainer": retainer, "cam hub": cam_hub, "cam disc": cam_disc, "trigger arm": arm,
           "bevel box": drive_rear["box"], "grip": grip, "lever": lever}
if BENCH:
    printed["foot"] = foot
bad = [k for k, s in printed.items() if not G.single_solid(s)]
check(not bad, "every printed part one solid%s" % (" (not: " + ", ".join(bad) + ")" if bad else ""))
for nm in ("head plate", "valve plate"):
    b = printed[nm].BoundBox
    check(max(b.XLength, b.YLength) <= BED - 4, "%s %.0f x %.0f fits the %.0f bed" % (nm, b.XLength, b.YLength, BED))
# the cam at home: the parked buttons on the lobe's plateau, the rest off it
press = [k for k, j in enumerate(VALVES) if j in down]
d_press = max(wall(valves[k], pad) for k in press)
d_free = min(wall(valves[k], pad) for k in range(len(VALVES)) if k not in press)
check(len(down) == park["down"] and d_press < 0.05 and d_free > 0.05,
      "at home %d buttons on the lobe (valves %s, %.2f mm), the rest %.2f mm off it; valve_rotor's parking phase %.1f mm,"
      " %.1f mm to a ramp" % (len(down), ",".join(str(j) for j in down), d_press, d_free, park["phase"], park["clear"]))
# a turn of the rotor, step by step: at every stop (and the stop's play back) no button on a ramp
circ = N * pitch
bad_stop = 0
play = D["play"]
for k in range(N):
    for back in (0.0, play):
        sh = (k * 360.0 / N - back) * math.pi / 180.0 * R          # the rotor turned: every valve's x falls by this
        for j in range(N):
            h = VR["height"](VR["cam_x"](park["phase"] + j * pitch - sh, circ), lobe)
            if 1e-6 < h < VR["PRESS"] - 1e-6:
                bad_stop += 1
check(bad_stop == 0, "every one of the %d stops, and %.1f deg back (the stop's play): no button on a ramp" % (N, play))
# what turns: the cam and the stack, swept
r_cam = H["rg"]["R"] + 10.0
cam_sweep = cyl(2 * r_cam + 0.6, Z0 + z_c0 - 0.3, z_cam_face + H["LOBE_H"] + 0.3).fuse(cyl(CAM_HUB + 0.6, Z0 + D["z_seat"], Z0 + z_c0))
lay_sweep = cyl(D["M8_NUT"][0] / math.cos(math.pi / 6), Z0 + D["z_ss"][1], Z0 + D["z_nut1"], *LAY).fuse(
    drive_front["slip"]).fuse(cyl(8.0, Z0 + D["z_nut1"], Z0 + D["z_nut1"] + 1.0, *LAY))
d_cl = wall(cam_sweep, lay_sweep) + 0.3                  # the sweep is 0.3 fuller than the cam
check(d_cl >= CAM_CLEAR - 0.05, "the cam's back face %.1f mm off the slip clutch's stud, over the layshaft at r %.1f"
      % (d_cl, -LAY[0]))
fixed = dict(struts=G.fuse_all(struts), elbows=G.fuse_all(elbows), p_hoses=G.fuse_all(p_hoses), vents=G.fuse_all(vents),
             cage=cage, retainer=retainer, valve_plate=vplate, header=header, head_plate=hp, housing=drive_front["housing"])
d_cam = {k: wall(cam_sweep, s) for k, s in fixed.items() if k not in ("housing",)}
worst = min(d_cam, key=d_cam.get)
check(d_cam[worst] >= 1.0, "the cam's sweep %.1f mm clear of the struts, elbows, hoses, cage, plates and header (closest: %s)"
      % (d_cam[worst], worst))
nut_top = H["z_ret1"] + 0.2 + 6.4
check(H["z_cam_base"] - H["LOBE_H"] > nut_top + 0.4, "the lobe stays %.1f mm off the valves' nuts"
      % (H["z_cam_base"] - H["LOBE_H"] - nut_top))
d_col = min(wall(collar_up, s) for s in (G.fuse_all(valves), G.fuse_all(p_hoses), cage))
check(d_col >= 1.0, "the upper collar on the cam's face %.1f mm clear of the valves, hoses and cage" % d_col)
tips = G.fuse_all([cyl(3.0, z_cam_face, z_cam_face + stack_tip, *p) for p in D["stack_xy"]])
d_tip = min(wall(tips.fuse(cyl(2 * 12.0 + 6.0, z_cam_face, z_cam_face + stack_tip)), s)
            for s in (G.fuse_all(valves), G.fuse_all(p_hoses), cage))
check(0 <= stack_tip - 2.4 and d_tip >= 1.0, "the stack's M3 x %.0f through the hub and disc, nuts sunk in its face, %.1f mm proud;"
      " their sweep %.1f mm clear of the valves, hoses and cage" % (STACK_L_GUN, stack_tip, d_tip))
# the drive in front of the head plate, the levers and rod at rest and pulled
gear_sweep = cyl(2 * (D["GEAR_M"] * D["GEAR_Z"][1] / 2 + D["GEAR_M"]) + 0.4, Z0 + D["z_gear0"], Z0 + D["z_p1"])
moving = {"gear": gear_sweep, "clutch": lay_sweep, "stop disc": cyl(2 * D["STOP"][0], Z0 + D["z_stop0"], Z0 + D["z_stop0"] + D["STOP"][2]),
          "arm": arm, "arm pulled": arm_on, "lever": drive_front["stop_lever"], "lever pulled": drive_front["stop_lever_on"],
          "rod": rod_off, "rod pulled": rod_on}
others = {"struts": fixed["struts"], "head plate": hp, "housing": drive_front["housing"], "cam": cam_sweep, "box": drive_rear["box"]}
clash, near = [], (99.0, "")
for a, s in moving.items():
    for b, o in others.items():
        d = wall(s, o)
        if over(s, o) > 0.5 or d < 0.25:
            clash.append("%s/%s" % (a, b))
        elif d < near[0]:
            near = (d, "%s to %s" % (a, b))
check(not clash, "the stack, clutch, levers and rod (at rest and pulled) clear of the struts, head plate, housing, cam"
      " and box%s; closest %.1f mm (%s)" % (" (" + ", ".join(clash) + ")" if clash else "", near[0], near[1]))
land_box = hp.common(drive_rear["box"].translated(V(0, 0, 0.05))).Volume / 0.05
land_housing = hp.common(drive_front["housing"].translated(V(0, 0, -0.05))).Volume / 0.05
check(land_box >= 400 and land_housing >= 1000, "on the head plate: the bevel box's floor over %.0f mm2, the housing's flange"
      " over %.0f mm2" % (land_box, land_housing))
cb = drive_rear["crank"].BoundBox
r_sweep = max(math.hypot(y, z - z_crank) for y in (cb.YMin, cb.YMax) for z in (cb.ZMin, cb.ZMax))
crank_sweep = Part.makeCylinder(r_sweep, cb.XLength, V(cb.XMin, 0, z_crank), X)
d_crank = min(wall(crank_sweep, o) for o in (grip, fixed["struts"], header, G.fuse_all(rail_parts)))
d_crank_hp = wall(crank_sweep, hp)
check(d_crank >= 5.0 and d_crank_hp >= 1.0, "crank R%.0f swept round its shaft at z %.0f: %.0f mm clear of the struts, rails,"
      " header and grip, %.1f of the head plate's ear" % (D["CRANK_R"], z_crank, d_crank, d_crank_hp))
# the stop through the rod, the grip's two stages
pin_clear = D["PIN"][2] - D["PIN"][0] / 2 - D["STOP"][0]
_dl, DL = D["run_checks"]()                                   # bench E's loads (its own checks stay in its report)
f_rod = DL["worst"]["trig"] * D["LEVER"][1] / arm_end
f_finger = (f_rod * HORN + max(VR["FORCES"]) * CRAMP) / FINGER   # the cock's button at its worst, the plunger's spring stiffer
check(pin_clear >= 0.3, "lever %.0f : %.0f (pin : rod), turns %.1f deg: the rod pulls %.1f mm, the pin comes %.1f mm clear"
      " of the disc's rim" % (arm_pin, arm_end, phi, end_travel, pin_clear))
check(over_travel <= P_OUT - 2.0,
      "grip lever: air on at %.1f deg (the cock's button %.1f mm down), the rod's slack %.0f mm, the stop out at %.1f deg;"
      " the plunger takes %.1f mm of overtravel (it stands %.0f out); the finger moves %.0f mm"
      % (alpha_cock, VR["PRESS"], SLACK, alpha_vol, over_travel, P_OUT, FINGER * s_alpha(alpha_vol)))
check(f_finger <= F_FINGER_MAX, "squeezed: %.0f N on the rod (bench E's trigger %.1f N at 80 mm, here at %.0f) and the cock's"
      " button at %.0f N: %.0f N on the finger (<= %.0f)" % (f_rod, DL["worst"]["trig"], arm_end, max(VR["FORCES"]), f_finger,
                                                             F_FINGER_MAX))
swing = [0.0, alpha_cock, alpha_vol, alpha_vol + 2.0]
v_lev = max(over(turn_lever(lever, a), o) for a in swing for o in (grip, hp, cock))
d_lev = min(wall(turn_lever(lever, a), o) for a in swing for o in (grip, hp, cock))
check(v_lev < 0.5 and d_lev >= 0.15, "the lever swings to %.1f deg (2 past the volley) %.1f mm clear of the grip, the cock and the"
      " plate; the grip's face stops it further on" % (alpha_vol + 2.0, d_lev))
d_cock = over(cock, grip)
check(d_cock < 0.5, "the cock sits in the grip's pocket (%.1f mm3 overlap)" % d_cock)
# loads: the grip's pull goes through the head plate and the struts into the valve plate and the rails
n_strut = len(struts)
L_strut = z_vp[0] - Z0
m_rear_printed = sum(s.Volume for k, s in printed.items() if k != "foot") * DENSITY["printed"] / 1e6
moment = F_GRIP * (L_strut + 60.0)                       # pulled back at the grip's foot, about the valve plate
r_s = H["STRUT_R"]
n_ax = moment / (2 * r_s * math.cos(math.radians(45)))                                   # as a box, two struts a side
sig = n_ax / (math.pi * 4.9 ** 2 / 4)                                                    # M6 stud's core Ø4.9
check(sig <= STRUT_SIGMA_MAX, "struts: %.0f N on the grip, %.0f mm below and behind, %.0f N along a stud (%.0f MPa, <= %.0f)"
      % (F_GRIP, L_strut + 60.0, n_ax, sig, STRUT_SIGMA_MAX))
tab_m = F_GRIP * 132.0
tab_w = TAB[0] * HP_T ** 2 / 6
check(tab_m / tab_w <= TAB_STRESS_MAX, "tab: %.0f N on the grip's foot bends its root %.0f MPa (<= %.0f)"
      % (F_GRIP, tab_m / tab_w, TAB_STRESS_MAX))
# the supply: cock A to the header's barb
hb = header.BoundBox
hose_cock = (abs(hb.YMin - c_bb.YMin) + abs((hb.ZMin + hb.ZMax) / 2 - c_bb.ZMin) + 60.0)
d_hdr = min(wall(header, o) for o in (hp, fixed["struts"], G.fuse_all(rail_parts)))
check(d_hdr >= 1.0, "the header %.1f mm clear of the head plate, struts and rails; the cock's A hose ~%.0f mm to its barb"
      % (d_hdr, hose_cock))
if BENCH:
    d_ft = min(wall(foot, o) for o in (vplate, G.fuse_all(a_hoses)))
    check(d_ft >= 5.0, "bench F stands on its four rail stubs in the foot, %.0f mm in front of the valve plate and hoses" % d_ft)

# ---------------------------------------------------------------- weights and the centre of gravity
steel = [shaft, layshaft, drive_front["stop_pin"], drive_front["stack_bolts"], head_brgs, drive_rear["bearings"],
         drive_rear["crank_shaft"], collar_up, collar_lo, rod_off]
alu = [s.cut(cyl(6.0, -1000, 1000, *p)) for s, p in zip(struts, strut_xy)]
prt = [s for k, s in printed.items() if k != "cam"] + [drive_front[k] for k in ("gear", "pinion", "stop_disc", "trip_cam", "stop_lever", "housing")] + [
    drive_rear[k] for k in ("bevel_lay", "bevel_crank", "crank", "spacer_crank")]
if BENCH:
    prt.remove(foot)
items = [(s.Volume * DENSITY["printed"] / 1000, s.BoundBox.Center.z) for s in prt]
items += [(s.Volume * STEEL_G, s.BoundBox.Center.z) for s in steel]
items += [(s.Volume * DENSITY["alu"] / 1000, s.BoundBox.Center.z) for s in alu]
items += [((s.Volume - s.cut(cyl(6.0, -1000, 1000, *p)).Volume) * STEEL_G, s.BoundBox.Center.z) for s, p in zip(struts, strut_xy)]
items += [(VALVE_G, v.BoundBox.Center.z) for v in valves + [cock]]
items += [(ELBOW_G, e.BoundBox.Center.z) for e in elbows]
items += [(h.Volume / (math.pi * 4.0) * 0.0092, h.BoundBox.Center.z) for h in p_hoses + a_hoses]   # PU 4 x 2.5: 9.2 g/m
m_rear = sum(m for m, _ in items) / 1000
cg_rear = sum(m * z for m, z in items) / sum(m for m, _ in items)

# the whole gun's balance: the modules by their parts (docs/weights.md: 350 g, 74.1 g of it printed), the pack's
# frame and the carry mount as weighed there, this rear frame as drawn
MODULE_G, MODULE_PRINT_G, BRASS_G = 350.0, 74.1, 8.5
FRAME_G = {16: 459.0, 19: 441.0}          # plates, rails, grubs (weights.md; the rails now 369 mm, not 478: -41 g)
CARRY_G = {16: 674.0, 19: 645.0}
CG_PLATES = (-12.0, 112.0)                # carry_mount.py's two plates' mid-planes (Z_CG 50, CG_SPAN 124)
HAND = (CG_PLATES[0] + 11.0, CG_PLATES[1] - 11.0)   # the handle's clear length between its feet
SLEEVES_G = {16: 610.0, 19: 710.0}        # muzzle sleeves and their band, weights.md's estimate, at the sleeves' middle
CASING_G = 263.0                          # the head's printed casing, weights.md's estimate, round the rear frame
if not BENCH:
    key = {16: "j_rings_4_12", 19: "g_hex_19"}[HEAD_N]
    m0 = module_parts(key)[0]
    pr = [m0[k] for k in ("rp", "fp", "sr", "front_yoke", "muzzle")]
    pv = sum(s.Volume for s in pr)
    mod = [(MODULE_PRINT_G * s.Volume / pv, s.BoundBox.Center.z) for s in pr]
    mod += [(m0["barrel"].Volume * STEEL_G, m0["barrel"].BoundBox.Center.z),
            (m0["hardware"].Volume * STEEL_G, m0["hardware"].BoundBox.Center.z), (BRASS_G, m0["fitting"].BoundBox.Center.z)]
    mod.append((MODULE_G - sum(m for m, _ in mod), m0["chamber"].BoundBox.Center.z))
    z_mod_cg = sum(m * z for m, z in mod) / MODULE_G
    gun = [(N * MODULE_G, z_mod_cg), (FRAME_G[N] - 41.0, (RAIL_Z0 + z_fs) / 2),
           (CARRY_G[N], sum(CG_PLATES) / 2), (m_rear * 1000, cg_rear)]
    m_gun = sum(m for m, _ in gun) / 1000
    cg_gun = sum(m * z for m, z in gun) / sum(m for m, _ in gun)
    full = gun + [(SLEEVES_G[N], m0["barrel"].BoundBox.ZMax + 107.0), (CASING_G, cg_rear)]
    m_full = sum(m for m, _ in full) / 1000
    cg_full = sum(m * z for m, z in full) / sum(m for m, _ in full)
    check(HAND[0] <= cg_gun <= HAND[1] and HAND[0] <= cg_full <= HAND[1],
          "balance: %d modules %.0f g each (CG z %.0f), frame, carry mount and this rear frame: %.1f kg, CG z %.0f; with the"
          " muzzle sleeves and the casing %.1f kg, z %.0f: under the handle (z %.0f..%.0f), %.0f..%.0f mm ahead of the grip"
          % (N, MODULE_G, z_mod_cg, m_gun, cg_gun, m_full, cg_full, HAND[0], HAND[1], cg_gun - zg, cg_full - zg))
lay_len = layshaft.BoundBox.ZLength
report = [
    "Mitrailleuse concept A, v2: rear frame on the valve head%s, %d barrels (valves %s)"
    % (" — bench F" if BENCH else "", N, "all" if len(VALVES) == N else ",".join(str(j) for j in VALVES)),
    "  valve plate z %.0f..%.0f (front ZV), pedestal and valves to z %.0f, cam face z %.1f, cam seat z %.0f, head plate z %.0f..%.0f"
    % (z_vp[0], z_vp[1], ZV - H["z_body1"], z_cam_face, Z0 + D["z_seat"], Z0 - HP_T, Z0),
    "  struts 4 x Al 12 x 1 x %.0f on M6 x %.0f at r %.0f, gun angles %s" % (L_strut, L_strut + HP_T + PT + 2 * M6_NUT[1] + 4,
                                                                         H["STRUT_R"], "/".join("%.0f" % gun_ang(a) for a in H["STRUT_ANG"])),
    "  cam: hub Ø%.0f x %.0f on the seat, the lobe at the parking phase (%.1f mm); parked: valves %s down" % (
        CAM_HUB, z_c0 - D["z_seat"], park["phase"], ",".join(str(j) for j in down)),
    "  bevel box behind the plate to z %.0f, crank shaft at z %.0f on the right; layshaft M8 x %.0f" % (
        drive_rear["box"].BoundBox.ZMin, z_crank, lay_len),
    "  grip: lever pivot at y %.0f z %.0f; air on at %.1f deg, volley at %.1f; the rod pulls %.1f mm" % (yg, zg, alpha_cock, alpha_vol, end_travel),
    "  rear frame with its head, without the pack: %.2f kg, its CG at z %.0f" % (m_rear, cg_rear),
    "  A hoses leave the valve plate at z %.0f (for pilot_hoses.py)" % z_a_end,
] + ["  [%s] %s" % ("OK " if ok else "FAIL", t) for t, ok in checks]
if __name__ == "__main__" or not globals().get("REAR_FRAME_LIBRARY"):
    print("\n".join(report))

# ---------------------------------------------------------------- document and exports
if not globals().get("REAR_FRAME_LIBRARY"):
    os.makedirs(OUT_DIR, exist_ok=True)
    sc = FV.Scene(NAME)
    FV.STYLES.setdefault("alu", ((0.80, 0.82, 0.86), 0))
    FV.STYLES.setdefault("barrel", ((0.45, 0.46, 0.50), 0))
    SHOW = FV.VIEW_ROT.inverse().multiply(App.Placement(App.Matrix(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1)))

    def add(group, name, shape, style):
        s = shape.copy()
        s.Placement = SHOW.multiply(s.Placement)
        sc.add(group, name, s, style)

    for n_, s in printed.items():
        add("Printed", n_.title().replace(" ", "_"), s, "frame" if n_ in ("head plate", "valve plate", "foot") else "printed")
    for k in ("housing", "gear", "pinion", "stop_disc", "trip_cam", "stop_lever"):
        add("Drive", "Drive_" + k, drive_front[k], "drive")
    for k in ("bevel_lay", "bevel_crank", "crank", "spacer_crank"):
        add("Drive", "Drive_" + k, drive_rear[k], "drive")
    add("Bought", "Valves", Part.makeCompound(valves), "stator")
    add("Bought", "Supply_cock", cock, "stator")
    add("Bought", "Elbows", Part.makeCompound(elbows), "steel")
    add("Bought", "Hoses", Part.makeCompound(a_hoses + p_hoses + vents), "hose")
    add("Bought", "Header", header, "steel")
    add("Bought", "Struts", Part.makeCompound(struts), "alu")
    add("Bought", "Steel", Part.makeCompound(steel + [drive_front["plunger"], drive_front["push_pin"]]), "steel")
    add("Bought", "Slip_clutch", drive_front["slip"], "oring")
    add("Pulled", "Arm_pulled", arm_on.fuse(drive_front["stop_lever_on"]), "ghost")
    add("Pulled", "Rod_pulled", rod_on.fuse(lever_on), "ghost")
    if BENCH:
        add("Pack", "Rail_stubs", Part.makeCompound(rail_parts), "alu")
    else:
        key, tag = {16: ("j_rings_4_12", "A16"), 19: ("g_hex_19", "A19")}[HEAD_N]
        mods = module_parts(key)
        add("Pack", tag + "_rails", Part.makeCompound(rail_parts), "alu")
        for side in ("rear", "front"):
            add("Pack", tag + "_%s_plate" % side, plate(key, side)[0], "frame")
        for style, names in (("stator", ("rp", "fp", "front_yoke", "muzzle")), ("ghost", ("chamber",)),
                             ("barrel", ("barrel",)), ("steel", ("hardware", "fitting"))):
            add("Pack", tag + "_" + "_".join(names), Part.makeCompound([m[n] for m in mods for n in names]), style)
    sc.finish(hidden_groups=("Pulled",))
    sc.doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))

    import MeshPart

    def write(shape, name, rot=None):
        s = shape.copy()
        if rot is not None:
            s.rotate(O, *rot)
        s.translate(V(-s.BoundBox.Center.x, -s.BoundBox.Center.y, -s.BoundBox.ZMin))
        s.exportStep(os.path.join(OUT_DIR, name + ".step"))
        MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.1).write(os.path.join(OUT_DIR, name + ".stl"))

    tag = "16" if HEAD_N == 16 else "19"                        # the struts sit in other gaps at 16 and 19
    write(hp, "head_plate" + tag)                               # back face on the bed, bosses up
    write(vplate, "valve_plate" + tag, (X, 180))                # its front face on the bed, pedestal up
    write(retainer, "retainer" + tag)
    write(cam_hub, "cam_hub")
    write(cam_disc, "cam_disc" + tag)                          # back face down, the lobe up
    write(arm, "trigger_arm", (X, 180))
    write(bevel_box_b, "bevel_box", (X, 90))                    # on its side, as bench E's
    write(grip, "grip")                                         # back face down: the nut slots want supports
    write(lever, "grip_lever", (Y, 90))
    if BENCH:
        write(foot, "bench_foot")
    with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
        f.write("\n".join(report) + "\n")
    print("written to", OUT_DIR)
