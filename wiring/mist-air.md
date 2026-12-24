# Mist and air at the spindle

One nozzle does both jobs. The SST Lube Cube (ToolsToday 939395, 2026-11-29 - see
[`../orders/README.md`](../orders/README.md)) delivers either plain air or air-plus-coolant,
picked by which solenoids are energised. One 8 mm air line and one 4 mm coolant line run through
the overhead sleeve to the spindle; no second air line.

## The two solenoids - his, 2026-12-21

SETTLED: **THE COILS' 12 V IS THE RP23'S OWN - his, 2026-12-24.** The cabinet's 12 V supply feeds
the interface board at J18 and carries on into the RP23, where it powers the internal 5 V
regulator for the processor **and the relay outputs - mist and flood included**. Energising M7 or
M8 puts **switched 12 V across that output pair**, so each coil lands straight on its pair:
nothing external to loop through, no separate coil supply.

| | |
|---|---|
| **Air solenoid** | 2-port pneumatic, **12 V coil** - the same solenoid the Mega V used. Gates the air feed to the nozzle. Driven by the **MIST pair (J30/J34)** on the interface board - dry contact - so **M7** is air |
| **Coolant solenoid** | **3/2 normally closed, 12 V coil** (3V210-08 class), on the branch that pressurizes the canister, **teed off DOWNSTREAM of the air solenoid**. Driven by the **FLOOD pair (J31/J35)** - so **M8** adds coolant. Muffler in the exhaust port |
| **Both coils** | a **1N4007 across each coil, band to +**, at the coil end - the flyback diode that keeps the board's relay contacts from arcing on every switch-off |
| **The 3/2's third lug** | **earth**, marked with the earth symbol, bonded to the valve body - the DIN-connector layout. **Optional at 12 V**: land it if a ground is handy, don't run a dedicated conductor for it |

**The logic, by construction rather than by discipline:**

| G-code | Result |
|---|---|
| M7 | air only at the nozzle |
| M7 + M8 | mist |
| M8 alone | **nothing** - the coolant branch's supply sits behind the air solenoid, so there is no pressure to send. No g-code mistake can put oil on the table |

**Why the coolant valve is a 3/2 and not a plain 2-port:** the canister is a charged pressure
vessel. Close a 2-port feed and the trapped headspace keeps pushing - a half-full canister at
15 PSI holds enough air to push out roughly half the coolant left before the pressure dies. The
3/2 vents the canister to atmosphere whenever it is de-energised, so coolant stops in a second
or two, and every path back to "off" ends with the canister depressurised.

## Air

| | |
|---|---|
| **Pressure** | regulator on the unit set **10-15 PSI**. The listing's spec is 10-30 PSI at 0.7-2.0 CFM - **from the listing, not the manual; confirm against the paper manual on arrival.** Higher pressure atomises the coolant into the fog the unit exists to avoid |
| **Tubing** | **8 mm air, 4 mm coolant** - the unit's own sizes. 5/16 is 7.94 mm and interchanges with 8 mm in a push-in fitting at this pressure; if a fitting fusses, swap it for a true 5/16 push-to-connect on the same pipe thread |

## Open

- **The Lube Cube splits its air internally** (part to the canister headspace, part to the
  nozzle). Gating the canister separately means re-plumbing that branch through an external
  tee - regulator out to a tee, one leg through the air solenoid to the nozzle, the other
  through the 3/2 to the canister. **Verify the fitting arrangement on the real unit when it
  arrives.**
- **The 3/2 valve is not bought.** DC 12 V coil, normally closed, 1/4 or 1/8 port.
- **The wire runs out of the cabinet to the two coils** - gauge, cable, and which knockout. The
  supply question is settled (the RP23's switched 12 V, above), so the runs are all that is left.
  They ride the board's output pairs, never a supply directly, so they belong on the board
  drawing, not the panel schematic.
- **The compressor is not bought.**
