# Mist and air at the spindle

One nozzle does both jobs. The SST Lube Cube (ToolsToday 939395, 2026-11-29 - see
[`../orders/README.md`](../orders/README.md)) delivers either plain air or air-plus-coolant,
picked by which solenoids are energised. The air line and the coolant line run through the
overhead sleeve to the spindle; no second air line.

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

NOTE: **BOTH VALVES ARE PILOT-OPERATED AND THE LISTINGS QUOTE 22-25 PSI AS THE MINIMUM THAT
SHIFTS THE SPOOL.** The layout below is planned for that worst case - his, 2026-12-24: every
valve sits in the 25 PSI zone, upstream of the Lube Cube's own regulator, so the question never
arises. 25 is the bottom edge of the quoted minimums: if the 3/2 ever shifts lazily, nudge the
dryer/regulator up a few PSI - the canister tracks it, and the listing's operating band runs to
30.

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
| **Tubing** | **Twin-line, on BARBED fittings at both ends - the product photos, 2026-12-25**: the nozzle block's COOL and AIR connections and the canister output are all brass barbs over the tubing. The kit's one push-fit is the **6 mm connector on the 1/4 NPT regulator inlet** - the shop-air side. FLAG: **this row said 8 mm air / 4 mm coolant until 2026-12-25, then 6 mm push-fit at the unit for a day** - both from conversation or a listing summary, not the product. **Measure the real tube bores when the unit is in hand** |
| **Everything convertible goes PUSH-FIT - his, 2026-12-25** | the whole point is disassembly: disconnect air and coolant without cutting a barb open. Inline push-fit connectors from **just before the check valve through to the canister**, and the barbs adapted or replaced wherever they allow it. Two checks at the bench: **a brass barb is usually a threaded part** (1/8 NPT or M5 into the block or lid) - unscrew one and a same-thread push-fit stem drops in; a molded barb instead keeps a short tube stub ending in an inline push-fit union. And **push-fit collets only seal on semi-rigid tube (PU or nylon)** - if the kit's twin-line is soft vinyl, the runs get replaced with PU of the measured size and the soft tube survives only as stubs on surviving barbs |
| **The nozzle block's own label** | printed **AIR 10-30 PSI** at the AIR barb - the unit's own confirmation of the operating band the listing quoted |
| **The inline brass piece** | the coolant line carries a **brass inline component just before the COOL barb** - the kit list names both a **brass check valve** and a **coolant pickup filter**, and which one this is gets read off the unit. If it is the check valve, it keeps the coolant line primed when the canister vents; **it stays in the line, downstream of wherever the line gets cut for the splice, and it has a flow direction** |

## The air path

| | |
|---|---|
| **The dryer/regulator** | **RIH filter-regulator-lubricator combo, 1/4 NPT auto-drain variant** (AW2000-02D filter/regulator + AL2000-02 lubricator on the unit's labels), 0-150 PSI gauge, poly bowl, bracket - $32.99 Amazon, his, 2026-12-24 |
| 🔴 **The lubricator bowl stays EMPTY** | the AL2000-02 half exists to oil air tools. This air feeds the mist nozzle and the coolant canister headspace - **lubricator oil in either is contamination, not lubrication.** Run it dry; it passes air happily with nothing in the bowl |

SETTLED: **THE AIR IS THE EXISTING SHOP COMPRESSOR, THROUGH HIS DRYER + REGULATOR COMBINATION
SET TO 25 PSI - his, 2026-12-24, planned for the pilot-pressure worst case so either way it
just works.** The 25 PSI feeds the air solenoid, then the tee: **leg 1** drops through the Lube
Cube's own regulator to 10-15 PSI for the nozzle air; **leg 2 runs straight to the 3/2 and the
canister at the full 25**, which the listing's 10-30 operating band covers - the needle valve
trims the drip rate. Every valve lives in the 25 PSI zone, so no regulator ever starves a
pilot.

<svg viewBox="0 0 900 345" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Air routing: shop compressor through the dryer and regulator at 25 PSI, then the air solenoid, then a tee; leg 1 through the Lube Cube regulator at 10-15 PSI to the nozzle, leg 2 straight to the 3/2 valve and the canister at 25 PSI; the coolant line from the canister back to the nozzle">
  <defs>
    <marker id="ar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M0 0 L8 4 L0 8 z" fill="#555"/>
    </marker>
  </defs>
  <g font-family="Segoe UI, Arial, sans-serif" font-size="12.5" fill="#111">
    <rect x="20" y="20" width="140" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="90" y="46" text-anchor="middle" font-weight="650">SHOP</text>
    <text x="90" y="64" text-anchor="middle" font-weight="650">COMPRESSOR</text>
    <rect x="200" y="20" width="170" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="285" y="40" text-anchor="middle" font-weight="650">DRYER +</text>
    <text x="285" y="56" text-anchor="middle" font-weight="650">REGULATOR</text>
    <text x="285" y="72" text-anchor="middle">set 25 PSI</text>
    <rect x="410" y="20" width="150" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="485" y="44" text-anchor="middle" font-weight="650">AIR SOLENOID</text>
    <text x="485" y="62" text-anchor="middle">2-port &middot; M7</text>
    <rect x="680" y="20" width="200" height="64" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="780" y="40" text-anchor="middle" font-weight="650">LUBE CUBE REGULATOR</text>
    <text x="780" y="56" text-anchor="middle">set 10-15 PSI</text>
    <text x="780" y="72" text-anchor="middle">nozzle air only</text>
    <rect x="535" y="150" width="150" height="56" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="610" y="171" text-anchor="middle" font-weight="650">3/2 VALVE</text>
    <text x="610" y="188" text-anchor="middle">3V210-08 &middot; M8</text>
    <rect x="210" y="150" width="170" height="56" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="295" y="171" text-anchor="middle" font-weight="650">CANISTER</text>
    <text x="295" y="188" text-anchor="middle">at the full 25 PSI</text>
    <rect x="700" y="240" width="160" height="60" fill="#f2f2f2" stroke="#111" stroke-width="1.6" rx="3"/>
    <text x="780" y="266" text-anchor="middle" font-weight="650">NOZZLE</text>
    <text x="780" y="284" text-anchor="middle">at the spindle</text>
    <g stroke="#555" stroke-width="2.5" fill="none">
      <path d="M160 50 H 194" marker-end="url(#ar)"/>
      <path d="M370 50 H 404" marker-end="url(#ar)"/>
      <path d="M560 50 H 674" marker-end="url(#ar)"/>
      <path d="M610 50 V 144" marker-end="url(#ar)"/>
      <path d="M535 178 H 386" marker-end="url(#ar)"/>
      <path d="M780 84 V 234" marker-end="url(#ar)"/>
    </g>
    <circle cx="610" cy="50" r="4" fill="#555"/>
    <text x="622" y="110">25 PSI</text>
    <text x="795" y="160">air &middot; 10-15 PSI</text>
    <path d="M610 206 V 240" stroke="#555" stroke-width="2" fill="none" stroke-dasharray="4 3" marker-end="url(#ar)"/>
    <text x="610" y="258" text-anchor="middle">exhaust &middot; muffler</text>
    <text x="610" y="274" text-anchor="middle">vents the canister at off</text>
    <path d="M295 206 V 320 H 840 V 304" stroke="#b36b00" stroke-width="2.5" fill="none" marker-end="url(#ar)"/>
    <text x="320" y="312" fill="#b36b00">coolant &middot; pushed by the 25 PSI headspace</text>
    <text x="20" y="338">the air and coolant lines run the overhead sleeve to the spindle</text>
  </g>
</svg>

The tee sits **after** the air solenoid, which is what makes M8-alone a no-op: with M7 off there
is nothing behind the 3/2 to send. The 3/2's exhaust is what empties the canister headspace the
moment M8 drops.

## Open

- **The Lube Cube splits its air internally** (part to the canister headspace, part to the
  nozzle). In the layout above its own regulator serves **the nozzle leg only**, so the factory
  branch to the canister has to be blocked off and the canister fed from leg 2 instead.
  **Verify the fitting arrangement on the real unit when it arrives.**
- **Which knockout the two 22/2 runs leave the cabinet by.**
