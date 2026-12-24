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
| **Coolant solenoid** | **BOUGHT, 2026-12-24: RIH 3V210-08** - 3/2 normally closed, **DC 12 V junction-box coil, 1/4 NPT**, max 1.0 MPa off the body, $17.49 Amazon. On the branch that pressurizes the canister, **teed off DOWNSTREAM of the air solenoid**. Driven by the **FLOOD pair (J31/J35)** - so **M8** adds coolant. Muffler in the exhaust port |
| **Both coils** | a **1N4007 across each coil, band to +**, at the coil end - the flyback diode that keeps the board's relay contacts from arcing on every switch-off |
| **The 3/2's third lug** | **earth**, marked with the earth symbol, bonded to the valve body - the DIN-connector layout. **Optional at 12 V**: land it if a ground is handy, don't run a dedicated conductor for it |
| **The runs** | **22/2 shielded from the interface board's output pair to each solenoid - his, 2026-12-24.** They ride the board's outputs, never a supply directly, so they belong on the board drawing, not the panel schematic |

🔴 **THE 3V210-08 IS PILOT-OPERATED, AND ITS SERIES IS SPECIFIED DOWN TO ~0.15 MPa (~22 PSI) -
BELOW THAT THE PILOT MAY NOT SHIFT THE SPOOL.** The mist system's regulated side runs 10-15 PSI,
under that figure. The number is the 3V200-series catalogue range, not this unit's leaflet - so
two checks before plumbing: **read the leaflet in the box**, and **bench-test the valve at
15 PSI** - if it clicks open, vents, and reseals at 15, the layout below stands as drawn. If it
will not shift that low, the valves have to move to the shop-pressure side of the regulator and
the plumbing gets rethought - flag it rather than improvise.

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

## The air path

SETTLED: **THE AIR IS THE EXISTING SHOP COMPRESSOR - his, 2026-12-24.** No new compressor; the
shop line feeds the Lube Cube's own regulator and everything past the regulator runs at the
10-15 PSI it sets.

<svg viewBox="0 0 900 330" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Air routing: shop compressor through the regulator and air solenoid to a tee; one leg to the nozzle, the other through the 3/2 valve to the canister; 4 mm coolant from the canister back to the nozzle">
  <defs>
    <marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#555"/>
    </marker>
  </defs>
  <g font-family="Segoe UI, Arial, sans-serif" font-size="12.5" fill="#111">
    <rect x="20" y="96" width="150" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="95" y="122" text-anchor="middle" font-weight="650">SHOP</text>
    <text x="95" y="140" text-anchor="middle" font-weight="650">COMPRESSOR</text>
    <rect x="220" y="96" width="170" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="305" y="116" text-anchor="middle" font-weight="650">LUBE CUBE</text>
    <text x="305" y="132" text-anchor="middle" font-weight="650">REGULATOR</text>
    <text x="305" y="148" text-anchor="middle">10-15 PSI</text>
    <rect x="440" y="96" width="150" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="515" y="116" text-anchor="middle" font-weight="650">AIR SOLENOID</text>
    <text x="515" y="132" text-anchor="middle">2-port &middot; M7</text>
    <text x="515" y="148" text-anchor="middle">open = air flows</text>
    <rect x="730" y="96" width="150" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="805" y="122" text-anchor="middle" font-weight="650">NOZZLE</text>
    <text x="805" y="140" text-anchor="middle">at the spindle</text>
    <rect x="565" y="222" width="150" height="56" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="640" y="243" text-anchor="middle" font-weight="650">3/2 VALVE</text>
    <text x="640" y="260" text-anchor="middle">3V210-08 &middot; M8</text>
    <rect x="120" y="222" width="170" height="56" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="205" y="243" text-anchor="middle" font-weight="650">CANISTER</text>
    <text x="205" y="260" text-anchor="middle">headspace pressure</text>

    <g stroke="#555" stroke-width="2.5" fill="none">
      <path d="M170 126 H 214" marker-end="url(#ar)"/>
      <path d="M390 126 H 434" marker-end="url(#ar)"/>
      <path d="M590 126 H 724" marker-end="url(#ar)"/>
      <path d="M640 126 V 216" marker-end="url(#ar)"/>
      <path d="M565 250 H 296" marker-end="url(#ar)"/>
    </g>
    <circle cx="640" cy="126" r="4" fill="#555"/>
    <path d="M715 250 H 756" stroke="#555" stroke-width="2" fill="none" stroke-dasharray="4 3" marker-end="url(#ar)"/>
    <text x="762" y="254">exhaust &middot; muffler</text>
    <text x="762" y="270">(vents the canister at off)</text>
    <path d="M205 278 V 306 H 845 V 162" stroke="#b36b00" stroke-width="2.5" fill="none" marker-end="url(#ar)"/>
    <text x="520" y="300" fill="#b36b00">4 mm coolant &middot; pushed by canister pressure</text>
    <text x="598" y="90" text-anchor="middle">8 mm air &middot; the tee</text>
    <text x="300" y="186">everything left of the tee lives at the cabinet/bench;</text>
    <text x="300" y="202">the 8 mm and the 4 mm run the overhead sleeve to the spindle</text>
  </g>
</svg>

The tee sits **after** the air solenoid, which is what makes M8-alone a no-op: with M7 off there
is nothing behind the 3/2 to send. The 3/2's exhaust is what empties the canister headspace the
moment M8 drops.

## Open

- **The Lube Cube splits its air internally** (part to the canister headspace, part to the
  nozzle). Gating the canister separately means re-plumbing that branch through an external
  tee - regulator out to a tee, one leg through the air solenoid to the nozzle, the other
  through the 3/2 to the canister. **Verify the fitting arrangement on the real unit when it
  arrives.**
- **The 3/2's minimum operating pressure** - the 🔴 flag above: read the leaflet, bench-test a
  shift at 15 PSI. The drawing stands or moves on that result.
- **Which knockout the two 22/2 runs leave the cabinet by.**
