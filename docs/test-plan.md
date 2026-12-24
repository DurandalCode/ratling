# Prototype Test Plan

> Selector test plan; the selector is frozen for now (see [status.md](status.md)).
> The `module/stage3*` files are barrel modules, not the Stage 3 selector below.

The project should validate the pneumatic routing concept incrementally, beginning with the smallest possible test article.

## Stage 0 — Single-channel flow fixture

Build a single stationary printed flow path before introducing any rotor or selector mechanism.

### Existing infrastructure

- workshop air compressor;
- compressor's integrated receiver.

No separate receiver is required for this stage.

### Test setup

Use the compressor's regulated output where suitable. The experimental printed part must remain downstream of pressure regulation and isolation hardware.

Suggested test-chain components:

- regulator and pressure gauge, if the compressor does not already provide a suitable regulated outlet;
- manual shut-off valve;
- rated pneumatic hose/tubing;
- standard metal push-in fittings;
- printed single-channel test fixture;
- replaceable seal where applicable;
- downstream attachment/interface fixture.

The downstream attachment is deliberately application-independent and is not specified by this repository. Its purpose in Stage 0 is simply to provide a repeatable mechanical connection at the output of the printed flow path.

### Stage 0 goals

Validate:

- fitting installation into the printed structure;
- gross leakage;
- leakage around inserts and seals;
- repeatable assembly/disassembly;
- behavior of candidate printed materials;
- downstream attachment stability;
- inspection after repeated pressure/depressure cycles.

Initial tests should vent to atmosphere and begin at the lowest practical regulated pressure.

---

## Stage 1 — Rotor/stator interface on a pivot

*Test article: `selector/stage1_interface.py`* — a stator strip cut from the
real geometry (centre to port track, the aligned port and both neighbours)
and the real rotor arm, carried as in Stage 2: hub, Ø8 shaft, two 608 bearings
in a rear bridge on four columns. Stator variant A has a printed face,
variant B a printed body with a 3 mm face plate; rotor and shoe are shared.

The strips were first bolted together; that held the rotor flat at both ends,
stiffer than the arm on its bearings, and could not move the shoe. Bolts never
loaded the shoe itself (spring and line pressure do, as in Stage 2), so the
change is about stiffness and travel, not shoe force.

The rotor turns by hand ±16°, across both neighbours. A Ø3 pin through the arm
into the stator's index sector holds it at whole degrees and at ±14.4°
(the neighbours); degree k sits in row k mod 3. Shims (8×14) between hub and
front bearing set the gap: 0.5 → 2.0, 1.0 → 1.5 (nominal), 1.5 → 1.0,
2.0 → 0.5 mm.

Measure:

- leakage at the aligned port and at the neighbours against angle (0 … ±3°,
  the port leaves the shoe face at ±2.4°) and against gap — the misalignment
  the detent must hold to in Stage 2;
- torque to start and keep the rotor moving (spring scale on the arm end),
  with and without pressure;
- the shoe crossing a neighbouring port: catching on the chamfer, wear.

Compare candidate sealing approaches such as replaceable elastomeric seals while keeping all pressure supply hardware off-the-shelf and rated.

Validate:

- face sealing;
- leakage against misalignment and against gap;
- seal drag;
- leakage across the interface;
- surface wear;
- sensitivity to print finish and flatness.

---

## Stage 2 — Single-channel rotating interface

*Test article: `selector/stage2_rotary.py`* — full-size unit: 25-port
stator, rotor arm with the shoe, rear frame with bearings, bevel pair and
crank. It already carries the valve cam, the pulse valve and the detent, so
indexing and pulse timing can be checked here; Stage 3 then needs no new
mechanism, only more ports fitted.

Add:

- central shaft;
- bearings;
- crank;
- rotor rotation;
- one functional selectable flow path.

The objective is to isolate the mechanical problems of a rotating sealed interface before adding multiple outputs.

Validate:

- crank torque;
- seal drag;
- alignment repeatability;
- leakage while indexed;
- wear after repeated rotations;
- serviceability.

---

## Stage 3 — Small multi-channel selector

Scale the validated interface to 4–6 outputs and add a discrete indexer/detent.

Validate:

- port-to-port isolation;
- indexing accuracy;
- repeatability;
- adjacent-port leakage;
- hose/fitting packaging;
- behavior over repeated selection cycles.

Only after Stage 3 succeeds should the design be scaled toward the 25-channel target.

---

## Stage 3 v4.4 — barrel length and the muzzle sleeve

*Test article: `module/stage3v4_coaxial_chamber.py`* — one v4.4 module, shot
three ways, to choose how the mitrailleuse gets its length
(`mitrailleuse/mitrailleuse_concepts.py`, concept A):

1. bare 300 mm barrel with the muzzle clamp as drawn (the default since
   2026-10-21, a collar of two halves on four M3 screws over a wrap of tape; the reference);
2. the same barrel with the muzzle sleeve (`muzzle_sleeve.stl`) in place of
   the clamp: Ø30 bore 215 mm ahead of the barrel, four vents at its root;
   it takes the muzzle ring's rods, 362 mm (the clamp's are 358);
3. a 535 mm barrel: `OVERRIDE = {"BARREL_LEN": 535.0, "MUZZLE_CLAMP": True, "NAME": "stage3v4_long_barrel"}`,
   held by the muzzle clamp (a collar of two halves on four M3 screws, over a wrap of tape)
   300 mm from the shoulder; the rods stay 358 mm.

Same pressure, same balls, at least 10 shots each, the module clamped in the
same rest. Measure:

- the group at 5 m and at 10 m (centre and spread), against the bare barrel;
- velocity, if a chronograph is at hand (otherwise penetration into a
  repeatable target);
- the sleeve's bore after the shots: a marker line drawn along it shows any
  ball touching it;
- the vents: no ball rubbing at their edges, no cracks at the slots;
- the clamp after each barrel's shots: a mark on the barrel at the
  clamp's face shows any slip; then slide the clamp off and check the bore
  under it with a ball (it must pass as freely as elsewhere).

The sleeve's safe length (215 mm) assumes 0.1 mm play in its 25 mm socket,
0.2 mm of bow, and up to 5 mrad of sideways scatter as the ball leaves the
barrel; that last figure is a guess, and this test is what checks it.

---

## Stage 3 v4.4 — charge time and the quiet dump

*Test article: `module/stage3v4_coaxial_chamber.py`* (bleed Ø1.0, as v1.1) — the
mitrailleuse's distributor (`mitrailleuse/mitrailleuse_concepts.py`, concept A)
charges a module only shortly before it fires, and its dump valve empties the
charged ones without firing them. **2026-11-12:** the coaxial dump itself is
confirmed on the bench (fires very well at working pressure); the charge-time
and quiet-dump numbers below are still to measure. Side note vs pistol v1.3
(Ø16 seat, side-by-side): v1.3 dumps OK but exhaust velocity falls off hard
toward 2 bar — coaxial v4.4 is the better 2 bar dump. Both rest on numbers to check:

1. **Charge time.** Pilot from 0 to 2 bar through a valve, no ball; time how
   long until a shot is as strong as a fully charged one (a gauge on the
   chamber if one fits, otherwise velocity or penetration against the delay
   between charging and venting: 0.2, 0.3, 0.5, 1 s). The sketch takes 0.5 s
   (the v1.1 bench); its rate (~3.1 shots/s, two barrels charged ahead)
   scales with it.
2. **Quiet dump.** Charge the module through a tyre valve core (pressed),
   let the core go, shut the supply, then vent the supply line through a
   Ø0.5 jet: the pilot must flow back through the core (a check valve that
   way) and out through the jet. The module must not fire:
   the chamber should empty back through the bleed in ~5 s with no pop at the
   muzzle (ball in place, pointed safely). Repeat with Ø0.7 and Ø1.0 to find
   where it starts to fire; the model says Ø1.0 still holds with two modules
   on the jet but not with one, so the jet in the sketch is Ø0.5.

## Mitrailleuse head, bench B — one barrel on a hand slider

**Result, 2026-11-10: failed.** The 5V1 cores leak badly. The nipple head does not go into
the gun; do not reprint this bench and do not print bench C. The steps below are the record
of what was built. The next head is bought 3/2 push-button valves, one per barrel
(`mitrailleuse/valve_rotor.py`, `docs/rotor.md`).

*Test article: `mitrailleuse/head_bench.py`* with a v4.4 module: one port of
concept A's firing head (two tyre valve cores, pushers with return springs,
the printed channels) and the rotor's cam laid flat on a slider that clicks
into six stops. Supply on the block's side through a tee with the dump valve
(G1/8 ball valve into a plug drilled Ø0.5), pilot from the top to the
module's pilot port (4 mm hose, ~110 mm as in the gun), gauge on the end.

0. **Set the pins.** Slider at "ждёт", no air: slide each pin up to the
   core's pin, back off 0.5 mm (a feeler), tighten the grub screw. Push the
   slider by hand to where each core starts to hiss (supply on, module off)
   and note the pin travel: the cam gives 1.5 mm, the cores open at ~1.2
   (typical) and must not bottom before 1.8.
1. **Hold.** 2 bar, slider at "ждёт": the gauge stays at 0 (the charge core
   holds the supply). At "зарядка": the gauge rises to the supply; soap
   round the charge pin (its O-ring) and the block's faces.
2. **Charge time.** Hold the slider at a "зарядка" stop for 0.2, 0.3, 0.5,
   1 s, then push straight through to "сброс": compare the shots (velocity
   or penetration). The rotor charges each barrel ~1.55 shot intervals.
3. **Both shut.** Charge, stop at "оба закрыты" for 10 s: the gauge holds
   and the module does not fire; then "сброс" fires it.
4. **Snap.** From "оба закрыты" to "сброс": the module must fire as
   cleanly as from a 2/2 valve on the bench (v1.1). If it is soft, the
   vent core or the Ø4 exhaust is too small, or the pilot volume (block
   0.4 cm3 + hose 0.5 cm3) too large.
5. **Quiet dump.** Charge, stop at "оба закрыты", shut the supply and open
   the dump valve: the gauge falls over ~5 s and the module does not fire
   (as above, now through the real head).
6. **Pressure.** 1-5 repeated at 3 and 4 bar (the rotor's limit is 4 bar
   working).
7. **Life.** 500 strokes "ждёт" -> "выстрелил" and back with a module
   on, then 1 again: no leak at the cores or the O-ring.

## Mitrailleuse head, bench C — the rotor under a quarter of the head, by crank

*Test article: `mitrailleuse/rotor_bench.py`*: the 16-barrel rotor turning
under one quarter of the core block (four ports), cranked through a 1:1
bevel pair and 5:1 spur gears. The stop lever holds a Ø4 steel pin in the
stop disc's notches; the trigger's arm drives it through a coupling pin
that a trip cam under the gear knocks out once a turn (one volley a pull);
the pinion slips on the layshaft between rubber washers while the rotor is
stopped. All but the base, the lever and the
bevel box are the final head's parts. Bench B failed (cores leak, 2026-11-10),
so this bench is not printed: the nipple head is dropped. The crank, stop and
slip clutch are still the ones a valve head would reuse.

0. **Slip.** No cores. Trigger held, crank: the rotor turns. Let go: it
   stops and the crank slips. Set the nut so it does not slip while
   turning, and read the slipping force at the knob with a spring scale
   (the model: 6 N; turning a full 16-port head takes up to 4.6 N).
1. **Stop on a step.** Let the trigger go at random points, 50 times, slow
   and fast: the rotor must stop with every pusher either fully up or
   fully down (mark the pins), never on a ramp. Note if the pin ever
   fails to drop in at full crank speed (~1 turn/s).
1a. **One volley a pull.** Hold the trigger and crank: the rotor must stop
   at home after one turn (16 steps; 19 on the 19's disc) with the trigger
   still held, the crank slipping. Let go, pull again: one more turn. 20
   volleys slow and fast, plus a few with the crank jerked hard into the
   stop: it never stops a step early or late, never runs on into a second
   turn, and the coupling pin always pops back up when let go. Read the
   force on the knob as the cam pushes the push pin (the model: ~0.3 N m
   more at the rotor) and the trigger's holding force (the model: 8.4 N).
2. **Pushers.** Cores in, gaps set as on bench B, 2 bar, plugs or gauges
   on the four pilots. Step the crank: each pilot rises two steps ahead
   and drops on its vent step, in order 0, 1, 2, 3.
3. **Crank force.** Spring scale on the knob while turning, at 2 and 4
   bar: the most it takes, against the model's (four ports here, scale to
   16).
4. **Thrust.** Nothing rubs or tilts: the rotor stays clear of the posts,
   the block does not lift on its three screws, the stack runs true on the
   housing's upper 608, the bevels do not climb out of mesh.
5. **Firing.** A v4.4 module on port 0: hold the trigger, crank, it fires
   on its step; let go before it, it does not.
6. **Life.** 1000 steps by crank with stops in between; then 1 and 2
   again.

## Mitrailleuse head, bench D — one bought valve, by hand

*Test article: `mitrailleuse/valve_bench.py`* and one v4.4 module. One of the
twenty push-button valves, strapped down button-up, and a slider that is the
rotor's cam laid flat: 0.5 mm off the cap at rest, then a 12 mm ramp that
presses 2.0 of the drawing's 2.4 stroke and presses no deeper however far
you push. Pull it back and the button is free. Nothing printed carries air.
A barb in P from the regulator, a barb in A to the module's pilot on a 4 mm
hose, R left open. That is the head's piping on a single valve: supply from
outside, exhaust local, A to the pilot. It does not test nineteen in a ring,
the plate tunnel, the 8 mm bend or the header.

0. **The valve, before it is bolted in.** The free button must come back by
   itself. If it stays down, the cam cannot release it and the head is
   wrong. Blow the three ports. Rest has to be A joined to R and P shut, so
   the pilot is empty until the button is down. Supply in P and exhaust out
   of R is the piping drawn. If that is backwards and only supply in R gives
   an empty pilot, write it down: the head's P and R swap. If neither way
   gives an empty pilot at rest and a charged pilot when pressed, the valves
   do not fit the rotor.
1. **Hold.** Bolted in, 2 bar, slider at rest: soap on A and on the open R,
   the module stays empty.
2. **Charge.** Push onto the dwell and hold. Time until the module is full.
   The v1.1 bench was about 0.5 s through the Ø1.0 bleed; write this one down.
3. **Fire.** Pull the slider back. The module fires, as cleanly as it did
   from the valve on the v1.1 bench. A slow hiss means the open R, or the
   hose, is holding the pilot up.
4. **Force.** A spring scale on the slider as it climbs the ramp, with no
   air and at 2 bar. This is the number the rotor torque is waiting on.
5. **Quiet dump.** Charge, shut the supply, open the Ø0.5 jet on the supply
   tee (the same bought fitting as bench B): the module must not fire. A
   parked rotor still holds two buttons down, and this is how those chambers
   empty.
6. **Stroke.** The dwell is 2.0 mm on the drawing's 12.5 mm stack. If the
   real cap is high and the slider bottoms without switching, file the pad.
   If it is low and 2.0 does not switch, tape the pad. Write how far off
   the drawing was.

## Mitrailleuse drive, bench E — crank, clutch, stop, one volley a pull

*Test article: `mitrailleuse/drive.py`* (`plates/mitrailleuse_drive.json`).
Bench C's drive without its nipple block: crank, 1:1 bevels, a slip clutch on
the layshaft, 15 : 75 to the rotor stack, the stop lever with its pin in the
stop disc's notches, and the trigger arm coupled to it by a sprung pin that
the trip cam knocks out once a turn. A cord drum sits where the valve head's
face cam will bolt, with a step scale for 16 and for 19 under a pointer. No
air, no valve. Both stop discs are printed; swap them to run 16 and 19.
The model's numbers to check are in `exports/mitrailleuse_drive/`
`mitrailleuse_drive_report.txt`. Load on the drum is a weight on a cord:
1 kg is 0.39 N m at R 40.

0. **Slip.** No load. Trigger held, crank: the rotor turns. Let go: it stops
   and the crank slips. Set the clutch nut so it does not slip while turning
   against the heaviest weight below, and read the slipping force at the knob
   with a spring scale (model: 3.6–7.9 N for button forces 15–40 N).
1. **Stop on a step.** Let go at random points, 50 times, slow and fast: every
   stop puts a mark of the scale under the pointer, never between. Note if the
   pin ever skips a notch at full crank speed (~1 turn/s).
1a. **One volley a pull.** Hold the trigger and crank: the rotor stops at home
   (the wide mark) after one turn with the trigger still held, the crank
   slipping. Let go, pull again: one more turn. 20 volleys slow and fast, plus
   a few with the crank jerked into the stop. Then let go half-way, pull again:
   it finishes to home and stops, never runs past into a second turn. Watch the
   step before home with the trigger let go: the push pin is free, the cam
   stands off it (model: 2.4 deg on 19, 5.9 on 16).
2. **Load.** Weights 2, 3.5 and 5.5 kg on the cord (0.78, 1.37, 2.16 N m: the
   rotor torque for 15, 25 and 40 N on a button, 19 barrels). At each: knob
   force while turning (model 2.3 / 3.8 / 6.1 N), trigger force with the rotor
   stopped (model up to 9.3 N), and 1 and 1a again.
3. **Thrust.** Nothing rubs or tilts: the stack runs true between its collars,
   the gear does not lift at the trip, the bevels do not climb out of mesh.
4. **Life.** 1000 steps by crank with stops in between, half of them loaded;
   then 1 and 1a again. Look at the notches and the stop pin for wear.

## Mitrailleuse head, bench F — the valve head on four valves, the gun's rear frame

*Test article: `mitrailleuse/rear_frame.py` with `BENCH = True`*
(`plates/valve_head_bench.json`, the drive's parts from
`plates/mitrailleuse_drive.json`). The 19 gun's rear frame as it is: the
printed valve plate with its cage, retainer, face cam on its hub, head
plate, bevel box, grip with the lever and the supply cock, on four rail
stubs in a printed foot. Only four valves in the ring: the two the cam
parks down at home and one either side (valves 18, 0, 1, 2). The modules
lie beside it on their pilot hoses. Gates bench D (one valve fires a
module) and bench E (the drive stops on a step and once a pull). The
model's numbers are in `exports/valve_head_bench/valve_head_bench_report.txt`.

0. **Dry, no air.** Crank with the grip squeezed: every valve's button goes
   down once a turn, the two parked ones are down at home and the rest up.
   Let go anywhere: the rotor stops on a step, no button half-way on a ramp
   (model: 4.8 mm to the ramp at home, every stop clear with the stop's 1.7
   deg of play). Knob force with all four buttons and with none.
1. **Grip.** Squeeze slowly: the cock's button goes down first (air on, model
   5.4 deg of the lever), then the rod pulls the stop out (model 25.4 deg,
   10.4 mm of rod). Finger force at the end (model 29 N with the button at
   40 N). Let go: the stop drops in and the cock vents.
2. **One barrel.** One module on valve 0's hose, 2 bar. Squeeze and crank one
   volley: it fires once, at its valve's turn. Then on valve 1 (parked down at
   home: it fires as the volley ends, before the stop). Note the shot by ear
   and the chrono if there is one, against bench D.
3. **Four barrels.** Four modules on the four valves. One volley a squeeze, 20
   volleys at slow and fast crank: each fires once, in order, none twice.
4. **Let go with charges in.** Stop half-way with modules charged ahead: let
   go of the grip. The cock vents the header through its Ø0.5 jet and every
   pressed valve's pilot through it: the charged chambers drain without a
   shot (the nipple head's quiet dump, docs/rotor.md). If one fires, try a
   Ø0.3 jet.
5. **Hose length.** The same as 2 with the longest pilot run the guns need:
   162 mm at 16, 195 mm at 19 from valve to module (`pilot_hoses.py`).
