# Project timeline

The arc of the build, milestone level, written 2026-11-28 and extended 2026-12-28. The fine grain
lives in the git log — the commit subjects narrate every decision — and in the session logs under
the hub (`claude-hub/projects/CNCBuild/conversations/`, and `ioSender` for everything before the
repo). This file is the orientation layer: which phase, when, and what each one closed.

## The dates, in one table

| Date | Milestone |
|------|-----------|
| 2026-06-07 | Design conversations begin, in ioSender sessions |
| 2026-08-25 | The machine gets a repo; the controller board schematic lands and verifies |
| 2026-09-29 | The mechanical design sprint opens — the one-trip milling constraint set |
| 2026-09-30 | The torsion box is designed; the spindle settles at 2.2 kW |
| 2026-10-02 | The dimension registry is created |
| 2026-10-07 | Steppers settle at 2.2 N·m NEMA 23 on all four axes |
| 2026-10-13 | Sheet goods bought; the plywood measured and every derived dimension re-swept |
| 2026-10-15 | The base design closes |
| 2026-10-21 | The base is together — fore-aft rails trimmed equal at 1223 |
| 2026-10-23 | The box walls go on; the mill trip becomes aluminum only |
| 2026-10-25 | The box is proven square — both diagonals 1564 |
| 2026-11-01 | The gantry is in |
| 2026-11-03 | Interface board Rev A ordered |
| 2026-11-15 | Rev B ordered |
| 2026-11-20 | The controller board ordered |
| 2026-11-26 | Rev C goes to copper; four HBT drives bought for this machine |
| 2026-11-28 | Panel power-up, firmware on the wire, first motion on the bench |
| 2026-11-29 | The panel goes into the machine |
| 2026-11-30 | First in-machine jogs through full homing; travels measured; 50-cycle shuttle at full rapids |
| 2026-12-01 | The toolsetter proven at the machine; auto-square firmware on the board |
| 2026-12-07 | The VFD programmed; the Z plate machined |
| 2026-12-16 | The stretched Z plate (216) designed and quoted; the model draws the machine as built |
| 2026-12-25 | Mist and air plumbing settled, push-fit end to end |

## Before the repo — June to August 2026

The machine's design was argued out in ioSender sessions (they run from 2026-06-07) while the
Mega V / Mega-XL work was live, and its facts accumulated in the firmware fork's scratch folder.
Travels, plate dimensions, and which stored setting disagreed with the machine kept getting
re-derived in conversation — which is the stated reason this repo exists.

## The encoder boards open the repo — 2026-08-25 to 2026-09-10

- **2026-08-25** — the machine gets a repo. The controller board (the linear-encoder CAN node's
  carrier) arrives the same day as a write-up and a KiCad schematic, verified that evening.
- **2026-08-26** — the RJ45 question closes: four discrete jacks, FMHXG RJ45NMCCFC-90D-10
  ordered; board outline fixed at 67–68 × 20 mm, standoff at 14 mm.
- **2026-08-29** — the sensor board gets its schematic, and the repo gets its own sessions
  (work until then had run under ioSender).
- **2026-09-10** — the axis connections move to a breakout box of their own.

## The mechanical design sprint — 2026-09-29 to 2026-10-05

Three months of accumulated intent becomes dimensioned design in one week.

- **2026-09-29** — the big survey: gantry beams confirmed as stacked pairs of 8020 30-6060,
  published 8020 numbers replace estimates, photographs become admissible evidence, the Z
  topology and travel budget close (246 mm), and the constraint that shapes everything lands:
  **the milling is one trip**, so every plate is designed before the trip.
- **2026-09-30** — the torsion box is designed (egg-crate ribs, doubled walls), the spindle is
  2.2 kW, and drawings become a thing this repo has — the shop pack is born.
- **2026-10-02 to 10-05** — the end-plate marathon: steel on Y accepted as a recorded reversal,
  the **dimension registry** created (authoritative values, Fusion export), STATUS and INDEX
  generated from markers in the prose, the shop pack redrawn in machining coordinates, and the
  interposer scheme settled. The purge of trade jargon from the shop pack begins, repo-wide.

## Numbers firm up, the model arrives — 2026-10-07 to 2026-10-12

- **2026-10-07** — steppers settle at 2.2 N·m NEMA 23 on all four axes; measured thicknesses
  replace carried nominals and sweep the registry.
- **2026-10-09** — X travel measured at 820 mm; the six bolt-on plates join the mill trip
  (126 holes is too many by hand).
- **2026-10-10 to 10-11** — the 3D model push: all four drive assemblies, every bolt with its
  length from a new **fastener schedule**, the box cut list (two sheets of 4×8), and the
  interactive model grows jogging, a DRO, tooltips and a live clash check. registry.html makes
  the registry browsable.
- **2026-10-12** — the 2026-09-26 electrical notes land in the repo and the memory notes retire:
  drives identified as IG57 (the HBT57C was the Mega V's), the 36 V 600 W supply, the TST57
  manual committed. NC limit sensors bought.

## Wood: the torsion box and the base — 2026-10-13 to 2026-10-26

- **2026-10-13** — the plywood is measured at 24 and 18 against nominal 25 and 19, and every
  derived dimension moves. The Y drive flips to the rear. Sheet goods bought at Crosscut.
- **2026-10-14 to 10-15** — Torsion Box Construction and Base Construction become generated
  build documents; the base design closes (legs built from strips, cross rails, a full-height
  central wall, a back shear wall).
- **2026-10-16 to 10-17** — the aluminum quote goes out as three requests with its DXF package;
  six leveling casters on cut-to-fit blocks.
- **2026-10-18 to 10-22** — the base goes together, as-built measurements replacing targets as
  they land (central wall 1218 × 756 trimmed, fore-aft rails cut equal at 1223).
- **2026-10-23** — the waterjet takes the rear plate off the mill trip — **the mill trip is
  aluminum only** from here. The box walls go on: back, left, right, front.
- **2026-10-24 to 10-26** — the box is proven square (both diagonals 1564), a 2.0 mm symmetric
  tongue toe is found, a carriage jig built from the real shelf bars measures it, and the Y1
  tongue is router-skimmed to close it. The Z spacers are miked and their step closed with metal.

## Steel prep, and the gantry stands — 2026-10-27 to 2026-11-01

- **2026-10-27 to 10-29** — steel prep and finish scheme settle: abrasive for mill scale,
  self-etch on mating faces, 2K clear on show faces.
- **2026-11-01** — **the gantry is in.** The part answers the span the tape could only bound,
  and the Y block pitch is chosen at 80.

## The electronics sprint — 2026-11-02 to 2026-11-16

- **2026-11-02 to 11-03** — the interface board (the DB37 breakout's replacement, feeding the
  RP23U5XBB) is schematic'd, placed and routed in two days; **Rev A ordered** from OSH Park
  on 11-03 ($164.95 for 3).
- **2026-11-03 to 11-04** — the sensor puck goes to a 35 mm disc for the bored-rod mount and
  **six puck boards are ordered** ($27.50); the controller board is placed, routed and its fab
  package built.
- **2026-11-05 to 11-08** — cabinet power distribution designed end to end: the E-stop chain,
  two WCT-25 contactors, per-pair DIN breakers, the 12 V supply, a five-sheet panel drawing,
  the wiring document, drag chain contents and every wall penetration.
- **2026-11-09** — **Rev B** called and designed in a day: 121 × 104.5 on 4 layers, the DVRD-36
  rail sense replacing the rejected monitoring relay.
- **2026-11-10** — the three-socket totem passes its bench check, toned top to bottom.
- **2026-11-13 to 11-14** — the XDR-960-36 motor supply bought and in hand; the 36 V
  distribution moves off Rev B into the DIN box.
- **2026-11-15** — **Rev B ordered** — OSH Park Super Swift, $429.80 with Next Day Air.
- **2026-11-16** — stencils ordered for the sensor board; the PVC enclosure gives way to
  everything on a 500 mm square of 3/4 ply.

## The controller board rebuilt, the bench readied — 2026-11-19 to 2026-11-23

- **2026-11-19** — the controller board is re-laid out around through-hole 85508 jacks on a
  back band, turned 90° onto a 70 × 28 outline off his caliper measurement, routed clean.
- **2026-11-20** — **the controller board is ordered** (OSH Park, 3 boards, $23.75 delivered)
  with its stencil; the paste/reflow bench sheet covers both boards end to end; the VFD control
  wiring is nailed down off the Mega V's working run.
- **2026-11-21 to 11-23** — switch run, spindle connector orientation and drive flying-lead
  colours onto the figures; R1–R3 built at 150 Ω as the mid-range start.

## New drives, and Rev C — 2026-11-25 to 2026-11-26

- **2026-11-25** — **four new drives bought for this machine**: the alarm-OR gate opens once
  HBT57112C alarm sense is measured assert-on-fault on the bench. The drives file changes name
  for the second time — both machines now run the HBT family.
- **2026-11-26** — the HBT manual lands and its numbers sweep the repo (3.2 N·m, 1780 g,
  power-cycle alarm clearing). The axis split confirms: three 57112C on X/Y1/Y2, a 5776C at
  2.0 N·m on Z, all four new. **Rev C goes to copper** — the four changes placed, routed,
  silkscreened, ERC and DRC clean, quote package built, README reads Rev C.

## The panel lights, the machine moves — 2026-11-28 to 2026-12-01

- **2026-11-28** — the bench session: the 12 V path measured good, section 1 reads 36.12 at both
  ends, the DVRD window set at 33/39 on the live rail and its contact proven by tone through the
  whole trip delay, the controller flashed from the RP2040 fork and on the wire at .177, and
  **first motion on the bench** — the signal chain works end to end, $1=255 the keeper.
- **2026-11-29** — **the panel goes into the machine.** Y couplers swapped to 30 mm; touch plate
  wiring settled (signal on the 2P pin 1, return through the frame).
- **2026-11-30** — commissioning day. The e-stop loop proven in both directions, first in-machine
  jogs, X reversed and fixed with $3=1, steps/mm found reading 39 for a commanded 100 and fixed
  at the DIP row, the crossed limit column (the interface TB runs X Y A Z, the RP23 runs X Y Z A)
  found and relanded, **full homing passes end to end** with $27=2.5, travels measured and latched
  ($130=820, $131=814), **the 50-cycle shuttle runs clean at full rapids** — then rapids capped at
  7600, the full-rapid scream traced to the whip table. The all-day P was an open probe line,
  closed with $6=1.
- **2026-12-01** — **the DM26 toolsetter proven at the machine**, $6=3 the keeper, Rev C
  formalizing it as J12 with over-travel in series. The same day, the auto-square firmware goes
  on the board from an ioSender session — $171 tuning still in flight.

## Finishing metal and the Z chain — 2026-12-04 to 2026-12-16

- **2026-12-04** — the X carriage plate comes back as the retired revision — the shop cut the
  October file. The recut plate is in hand on 12-07, the day the Z plate is machined.
- **2026-12-06 to 12-07** — the VFD walk list written and printed, and **the drive programmed**:
  the 400 Hz group, 6 s ramps, reverse forbidden, the pump on PD52.
- **2026-12-14** — the nut doubler remake recorded: spot-through method, 0.5 shim.
- **2026-12-16** — Z passes its row check and tape test, and the measured chain says stretch:
  **the Z plate goes to 216** — the spindle drops 40 and the collet lands 10 over the table. The
  spoilboard stack measures 87 as built, the reorder quote is the Z plate alone, and the model
  draws the machine as it is.

## Mist, air, and the spindle run — 2026-12-21 to 2026-12-25

- **2026-12-21** — the 36 V indicator lamp lands on the XDR's spare output pair; mist and air
  share the Lube Cube nozzle, one solenoid each.
- **2026-12-24** — the 3V210-08 bought and the air path drawn: the shop compressor feeds it, a
  25 PSI zone for both valves, the RIH FRL combo at its head, the coils on the RP23's switched
  12 V. The spindle pigtail settles — the PNW 18 AWG foot, DT-spliced to the 16 run, shields
  jumped around the DT.
- **2026-12-25** — the mist plumbing settles push-fit end to end: barbs adapted, disassembly
  without cutting.
- **2026-12-28** — the X beam comes up 12.5 on paper, so the encoder bore clears the rail end. The
  Z plate grows to 233 to give the height back at the spindle. The Z plate, both X end plates and
  the three 1/4" front strips go into one waterjet request, `quote-4-6061-plates`.
- **2026-12-29** — a 600 mm square board goes through Setup, a 25-point height map and a full dry
  run of `functional_test`, nothing cut. Setup run twice finds the front-left corner within
  0.25 mm in X and 0.15 mm in Y, the size within 0.3 mm and the skew within 0.04°. Two tool setter
  references land 0.045 mm apart.

## Where that leaves the build — 2026-12-28

The machine homes, holds its measured travels and runs the 50-cycle shuttle at full rapids, with
the panel in the machine, the toolsetter proven and the VFD programmed. The new
Z plate, X end plates and front strips are drawn and the quote request is written; nothing is cut.
After the plate swap, one tape measurement settles the
collet-over-table chain. The mist and air path is settled down to the tubing. Still owed to the
commissioning log: the auto-square $171 value once tuned, and the settings baseline re-save.
STATUS.md carries the live open items.
