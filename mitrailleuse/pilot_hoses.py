# -*- coding: utf-8 -*-
"""
Mitrailleuse concept A, v2 (2026-12-24): the pilot hoses, one per barrel from the valve head's A tube to the
module's pilot fitting (FreeCAD 1.0).

Every valve's A port feeds an L push-in, a PU tube 4 x 2.5 from it bends forward through the valve plate
(valve_head.py) and leaves its front face A_TAIL proud, at r 92..94 round the axis, toward the pack. Every v4.4
module has its pilot fitting in the rear plug, facing back at z -55. One tube does both: the hose here is the A
tube's run from the valve plate's face to the module's collet, laid in the layer between (rear_frame.py sets the
valve plate's ZV so it fits).

    route ....... in the plane through both ends' axes: forward STRAIGHT, an R_MIN bend inward, a straight run
                  across at its level, an R_MIN bend forward, STRAIGHT into the collet. Ends closer than 2 R_MIN
                  across: an S of two arcs (v1's). A run that passes under another hose's module goes a level
                  lower (LEVEL apart, longest path from the outer ring in): the run clears the other's bend
                  up. Levels from the start's bend up to the collet's bend down.
    which valve . valves and modules matched for the least total run (Hungarian): its plan views do not cross.
                  The rotor fires the valves in turn: this is the barrels' firing order (listed).
    room ........ hoses clear of each other, of the other modules' rear plugs, rods, nuts and fittings, of the
                  rails and of the valve plate's face.
    length ...... each valve's whole pilot run: the A tube inside the head (from in the elbow's collet to its
                  tail past the plate's face) plus this hose plus HOSE_IN in the module's collet; its volume against bench D's two hoses
                  (110 and 300 mm, docs/human-todo.md).

Both guns: HEAD_N 16 (j_rings_4_12) and 19 (g_hex_19), valve_head.py's real A tubes.
Run inside FreeCAD (or freecadcmd):
    REPO = '/Users/<you>/ratling'
    exec(open(REPO + '/mitrailleuse/pilot_hoses.py').read())
Prints a report with [OK ] / [FAIL] checks and writes exports/pilot_hoses/ (FCStd, the hose table).

v1 (2026-11, kept below for history; the code is in git): from bench C's nipple head's pilot fittings, which faced
the pack at R CHARGE_R + RISER_DR, an S of two arcs straight across to each module; the 19's centre hose came
out longer than bench B's 110 mm.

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
# the rear frame's levels and the valve head's parts (rear_frame.py up to its drive), for 16 and for 19
_rf = (open(os.path.join(REPO, "mitrailleuse", "rear_frame.py"), encoding="utf-8").read()
       .split("\n# ---------------------------------------------------------------- drive parts in the gun")[0])
RF = {}
for _n in (16, 19):
    RF[_n] = {"REPO": REPO, "HEAD_N": _n, "BENCH": False}
    exec(_rf, RF[_n])
_pf = RF[16]
for _k in ("V", "Z", "G", "FV", "LAYOUT", "KEYS", "module_parts", "rails", "plate", "polar", "cyl"):
    globals()[_k] = _pf[_k]

NAME = "pilot_hoses"
OUT_DIR = os.path.join(REPO, "exports", NAME)

# ---------------------------------------------------------------- parameters
HOSE = (4.0, 2.5)           # PU tube, OD x ID
R_MIN = 10.0                # its least bend radius (catalogue, PU 4 x 2.5 at 20 C)
STRAIGHT = 4.0              # straight out of the plate and into the collet, besides the bends
HOSE_IN = 12.0              # tube pushed into the module's fitting (G1/8 - 4 push-in; check on the bought ones)
LEVEL = HOSE[0] + 0.6       # runs a level apart pass under each other's bends
GAP = 0.5                   # hose to hose and to anything else
NEAR = 10.0
BENCH_D_HOSE = (110.0, 300.0)  # bench D's two pilot hoses, valve's A port to the module

def hungarian(c):
    """Least-cost assignment, rows to columns, of a square cost matrix: column of each row."""
    n = len(c)
    u, v, p, way = [0.0] * (n + 1), [0.0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        minv, used = [1e18] * (n + 1), [False] * (n + 1)
        while True:
            used[j0] = True
            i0, d, j1 = p[j0], 1e18, 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = c[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < d:
                        d, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += d
                    v[j] -= d
                else:
                    minv[j] -= d
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    a = [0] * n
    for j in range(1, n + 1):
        a[p[j] - 1] = j - 1
    return a


def hose_path(p, z0, m, z1):
    """Centre line from the head's collet (p, z0) to the module's (m, z1): straight, two arcs, straight.
    Returns (wire, bend radius, length)."""
    a0, b0 = V(p[0], p[1], z0), V(m[0], m[1], z1)
    a, b = a0 + V(0, 0, STRAIGHT), b0 - V(0, 0, STRAIGHT)
    d, L = math.hypot(m[0] - p[0], m[1] - p[1]), b.z - a.z
    if d < 0.5:
        return Part.Wire([Part.LineSegment(a0, b0).toShape()]), 1e9, (b0 - a0).Length
    e = V((m[0] - p[0]) / d, (m[1] - p[1]) / d, 0)
    th = 2 * math.atan2(d, L)
    r = L / (2 * math.sin(th))
    c1, c2 = a + e * r, b - e * r

    def on1(f):
        return c1 - e * (r * math.cos(f)) + V(0, 0, r * math.sin(f))

    def on2(f):
        return c2 + e * (r * math.cos(f)) - V(0, 0, r * math.sin(f))

    mid = on1(th)
    edges = [Part.LineSegment(a0, a).toShape(), Part.Arc(a, on1(th / 2), mid).toShape(),
             Part.Arc(mid, on2(th / 2), b).toShape(), Part.LineSegment(b, b0).toShape()]
    return Part.Wire(edges), r, 2 * STRAIGHT + 2 * r * th


def tube(wire, z0):
    start = wire.Edges[0].Vertexes[0].Point
    prof = Part.Wire(Part.makeCircle(HOSE[0] / 2, start, Z))
    s = wire.makePipeShell([prof], True, True)
    return s




def run_path(p, z0, m, z1, zl):
    """Centre line from the plate's face (p, z0) to the module's collet (m, z1), its run across at zl:
    straight, a bend inward, the run, a bend forward, straight. Returns (wire, length)."""
    d = math.hypot(m[0] - p[0], m[1] - p[1])
    e = V((m[0] - p[0]) / d, (m[1] - p[1]) / d, 0)
    a0, b0 = V(p[0], p[1], z0), V(m[0], m[1], z1)
    a1, b1 = V(p[0], p[1], zl - R_MIN), V(m[0], m[1], zl + R_MIN)
    a2, b2 = V(p[0], p[1], zl) + e * R_MIN, V(m[0], m[1], zl) - e * R_MIN
    k = math.sqrt(0.5)
    c1, c2 = V(p[0], p[1], zl - R_MIN) + e * R_MIN, V(m[0], m[1], zl + R_MIN) - e * R_MIN
    m1 = c1 - e * (R_MIN * k) + V(0, 0, R_MIN * k)
    m2 = c2 + e * (R_MIN * k) - V(0, 0, R_MIN * k)
    edges = []
    if a1.z - a0.z > 1e-6:
        edges.append(Part.LineSegment(a0, a1).toShape())
    edges += [Part.Arc(a1, m1, a2).toShape()]
    if d - 2 * R_MIN > 1e-6:
        edges.append(Part.LineSegment(a2, b2).toShape())
    edges += [Part.Arc(b2, m2, b1).toShape()]
    if b0.z - b1.z > 1e-6:
        edges.append(Part.LineSegment(b1, b0).toShape())
    return Part.Wire(edges), (a1.z - a0.z) + (b0.z - b1.z) + math.pi * R_MIN + max(0.0, d - 2 * R_MIN)


def seg_dist(p, a, b):
    """Plan distance from point p to the segment a-b."""
    ax, ay = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / (ax * ax + ay * ay)))
    return math.hypot(p[0] - a[0] - t * ax, p[1] - a[1] - t * ay)


# ---------------------------------------------------------------- build
checks = []
check = lambda ok, text: checks.append((text, bool(ok)))
built = {}
for (tag, key), n in zip(KEYS, (16, 19)):
    rf, H = RF[n], RF[n]["H"]
    pts = LAYOUT[key]
    mods = module_parts(key)
    ends = rf["a_ends"]                                          # gun xy of valve j's A tube at the plate's face
    z0 = rf["z_a_end"]
    z1 = mods[0]["fitting"].BoundBox.ZMin                         # the modules' collets
    a = hungarian([[math.dist(p, q) for q in pts] for p in ends])
    zl_lo, zl_hi = z0 + STRAIGHT + R_MIN, z1 - STRAIGHT - R_MIN
    # levels: a run that passes the bend up of another hose's module goes LEVEL under it
    runs = {j: (ends[j], pts[a[j]]) for j in range(n)}
    under = {j: [k for k in range(n) if k != j and math.dist(*runs[j]) >= 2 * R_MIN and
                 seg_dist(runs[k][1], *runs[j]) < R_MIN + HOSE[0] + GAP] for j in range(n)}
    depth = {}

    def dep(j, seen=()):
        if j not in depth:
            assert j not in seen, "a loop of runs under each other"
            depth[j] = 1 + max([dep(k, seen + (j,)) for k in under[j]], default=-1)
        return depth[j]

    for j in range(n):
        dep(j)
    hoses = []
    for j in range(n):
        p, m = runs[j]
        d = math.dist(p, m)
        if d < 2 * R_MIN:                                          # close across: an S of two arcs
            w, r, L = hose_path(p, z0, m, z1)
            zl = None
        else:
            zl, r = zl_hi - depth[j] * LEVEL, R_MIN
            w, L = run_path(p, z0, m, z1, zl)
        segs, _, _ = H["a_path"](j)
        a_in = sum(Part.Arc(*[V(*q) for q in s[1:]]).toShape().Length if s[0] == "A" else math.dist(s[1], s[2])
                   for s in segs) + H["ELBOW_COLLET"]           # in the elbow's collet, to the tail's end past the plate
        hoses.append({"valve": j, "module": a[j], "wire": w, "r": r, "len": L, "zl": zl, "d": d, "a_in": a_in,
                      "solid": tube(w, z0), "ang": rf["gun_ang"](H["valve_angle"](j))})
    built[tag] = dict(key=key, mods=mods, hoses=hoses, z0=z0, z1=z1, lv=(zl_lo, zl_hi), depth=max(depth.values()), rf=rf)

# ---------------------------------------------------------------- checks
wall = lambda s, o: s.distToShape(o)[0]


def near(a, b):
    bb = a.BoundBox
    bb.enlarge(NEAR)
    return bb.intersect(b.BoundBox)


fmt = lambda d: "> %.0f" % NEAR if d >= 1e8 else "%.1f" % d
vol = lambda L: math.pi / 4 * HOSE[1] ** 2 * L / 1000.0
lines = []
for tag, B in built.items():
    hoses, mods, rf = B["hoses"], B["mods"], B["rf"]
    n = len(hoses)
    check(sorted(h["module"] for h in hoses) == list(range(n)), "%s: %d valves, %d modules, one hose each" % (tag, n, n))
    lo = B["lv"][1] - B["depth"] * LEVEL
    check(lo >= B["lv"][0] - 1e-6, "%s: %d levels of runs, %.1f..%.1f, within the layer's %.1f..%.1f (valve plate's face z"
          " %.0f, collets z %.1f)" % (tag, B["depth"] + 1, lo, B["lv"][1], B["lv"][0], B["lv"][1], B["z0"], B["z1"]))
    r_min = min(h["r"] for h in hoses)
    check(r_min >= R_MIN - 1e-6, "%s: tightest bend R %.1f (>= %.0f, PU %g x %g); %d S hoses"
          % (tag, r_min, R_MIN, HOSE[0], HOSE[1], sum(1 for h in hoses if h["zl"] is None)))
    d_hh, worst = 1e9, ""
    for i, h in enumerate(hoses):
        for g in hoses[i + 1:]:
            if near(h["solid"], g["solid"]):
                dd = wall(h["solid"], g["solid"])
                if dd < d_hh:
                    d_hh, worst = dd, "valves %d and %d" % (h["valve"], g["valve"])
    check(d_hh >= GAP, "%s: hoses %s mm apart at the closest (%s)" % (tag, fmt(d_hh), worst))
    d_mod = 1e9
    for h in hoses:
        for k, m in enumerate(mods):
            for part in ("rp", "hardware", "fitting"):
                if k == h["module"] and part == "fitting":
                    continue
                if near(h["solid"], m[part]):
                    d_mod = min(d_mod, wall(h["solid"], m[part]))
    rails_all = G.fuse_all(rails())
    d_rail = min(wall(h["solid"], rails_all) for h in hoses)
    d_vp = min(wall(h["solid"].cut(cyl(HOSE[0] + 1, B["z0"] - 1, B["z0"] + 1.0, *rf["a_ends"][h["valve"]])), rf["vplate"])
               for h in hoses)
    check(min(d_mod, d_rail, d_vp) >= GAP, "%s: hoses clear of the other modules' plugs, rods and fittings by %s, the rails"
          " %.1f, the valve plate's face %.1f" % (tag, fmt(d_mod), d_rail, d_vp))
    tot = [h["a_in"] + h["len"] + HOSE_IN for h in hoses]
    lines.append("  %s: hoses %.0f..%.0f mm cut (%.2f m), the whole pilot run valve to module %.0f..%.0f mm, %.2f..%.2f cm3"
                 " (bench D: %.0f mm %.2f, %.0f mm %.2f cm3)" % (tag, min(h["len"] for h in hoses) + HOSE_IN,
                                                                 max(h["len"] for h in hoses) + HOSE_IN,
                                                                 sum(h["len"] + HOSE_IN for h in hoses) / 1000, min(tot), max(tot),
                                                                 vol(min(tot)), vol(max(tot)), BENCH_D_HOSE[0], vol(BENCH_D_HOSE[0]),
                                                                 BENCH_D_HOSE[1], vol(BENCH_D_HOSE[1])))
    check(max(tot) <= BENCH_D_HOSE[1], "%s: the longest pilot run %.0f mm, within bench D's long hose (%.0f mm): bench D's"
          " two shots bracket every barrel" % (tag, max(tot), BENCH_D_HOSE[1]))

report = [
    "Mitrailleuse concept A, v2: pilot hoses, the valve plate's face (A tubes, z %.0f) to the modules' collets (z %.1f)"
    % (built["A16"]["z0"], built["A16"]["z1"]),
    "  PU %g x %g: forward, R%.0f inward, across at its level, R%.0f forward, %.0f in the collet; valves matched to modules"
    " for the least total run" % (HOSE[0], HOSE[1], R_MIN, R_MIN, HOSE_IN),
] + lines + ["  [%s] %s" % ("OK " if ok else "FAIL", t) for t, ok in checks]
print("\n".join(report))

# ---------------------------------------------------------------- the hose table
os.makedirs(OUT_DIR, exist_ok=True)
table = []
for tag, B in built.items():
    pts = LAYOUT[B["key"]]
    table.append("%s (%s)" % (tag, B["key"]))
    table.append("  valve  at deg  ->  module  at (x, y)        level z  cut mm  A in head  whole run")
    for h in B["hoses"]:
        x, y = pts[h["module"]]
        table.append("  %5d  %6.1f  ->  %6d  (%6.1f, %6.1f)  %7s  %6.0f  %9.0f  %9.0f"
                     % (h["valve"], h["ang"], h["module"], x, y, "S" if h["zl"] is None else "%.1f" % h["zl"],
                        h["len"] + HOSE_IN, h["a_in"], h["a_in"] + h["len"] + HOSE_IN))
    table.append("  firing order (modules, valve by valve as the rotor turns): " + " ".join(str(h["module"]) for h in B["hoses"]))
with open(os.path.join(OUT_DIR, "hose_table.txt"), "w") as f:
    f.write("\n".join(table) + "\n")
with open(os.path.join(OUT_DIR, NAME + "_report.txt"), "w") as f:
    f.write("\n".join(report) + "\n")
print("\n".join(table))

# ---------------------------------------------------------------- document
if not globals().get("PILOT_HOSES_LIBRARY"):
    sc = FV.Scene(NAME)
    FV.STYLES.setdefault("alu", ((0.80, 0.82, 0.86), 0))
    SHOW = FV.VIEW_ROT.inverse().multiply(App.Placement(App.Matrix(0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1)))

    def add(group, name, shape, style):
        s = shape.copy()
        s.Placement = SHOW.multiply(s.Placement)
        sc.add(group, name, s, style)

    try:
        SHOW_TAG            # which gun the document shows: "A16" or "A19"
    except NameError:
        SHOW_TAG = "A19"
    B = built[SHOW_TAG]
    rf = B["rf"]
    add("Hoses", SHOW_TAG + "_pilot_hoses", G.fuse_all([h["solid"] for h in B["hoses"]]), "hose")
    add("Head", "Valve_plate", rf["vplate"], "frame")
    add("Head", "Valves", Part.makeCompound(rf["valves"]), "stator")
    add("Head", "A_hoses", Part.makeCompound(rf["a_hoses"]), "hose")
    add("Pack", SHOW_TAG + "_rails", Part.makeCompound(rails()), "alu")
    add("Pack", SHOW_TAG + "_rear_plate", plate(B["key"], "rear")[0], "frame")
    for style, names in (("stator", ("rp",)), ("steel", ("hardware", "fitting"))):
        add("Module_rears", SHOW_TAG + "_" + "_".join(names), Part.makeCompound([m[nm] for m in B["mods"] for nm in names]), style)
    sc.finish()
    sc.doc.saveAs(os.path.join(OUT_DIR, NAME + ".FCStd"))
    print("written to", OUT_DIR)
