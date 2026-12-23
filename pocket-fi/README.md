# Pocket-Fi v2.2: recovered circuit

Reverse engineered from photos of both sides of the board. Nothing here has been checked with a meter yet.

**What it is:** a battery power supply with a push-button on/off and a battery "fuel" indicator. It is probably a power board for the [RMR Communications Pocket-Fi](http://www.rmrcom.com/2_1_pocket-fi.html), a lithium battery powered mini computer for testing Wi-Fi and internet speed in the field. The name matches, the jack trace is printed "+9v plain", the output is ~5 V, and the adapter and battery feed the same line. No internal photo or schematic of that product was found, so this is an inference. The 8-pin controller that runs the buttons and red LED is missing; its wiring matches an ATtiny25/45/85.

| File | What it holds |
|---|---|
| `schematic.svg` | Recovered schematic (`make_schematic.py` draws it) |
| `netlist.csv` | Every connection, with confidence |
| `sim/pocketfi.cir`, `sim/run_sim.py` | ngspice model and scenarios |
| `sim/run_outages.py`, `sim/outage_sim.c`, `sim/results_outages.csv` | 120 full outages: each program (and no chip) x R10 value x each pack x each load |
| `sim/pocket-fi.falstad.txt` | Import at <https://www.falstad.com/circuit/> (`make_falstad.py` writes it) |

## Part values

R1 5.6k, R2 1.8k (these two are printed as values on the board, the numbers are mine), R3 1k, R4 1k, R5 270, R6 10k, R7 10k, R8 1k, R9 39k, R10 62k (blue-red-orange; an earlier version of these files misread it as 4.3k), C3/C4 0.33 uF, C1/C2 unmarked, D1 marked "2.5A Diode", U1 78L05, U2 LM338T, T1 NPN with E-B-C pinout (part number unreadable).

## What the 120 outage runs show

- **On an unmodified board (R10 62k) only the 2S program with a 7.4 V pack gives a safe low-battery cutoff.** The sensor tops out at about 8.1 V. The 3S program needs R10 changed to 22k, and the 4S program needs 15k.
- The program must match the pack. Too small a cell count gives no low-battery cutoff: the pack runs until its own protection board trips. Too large, with the matching R10, and the output never turns on.
- With no chip there is likewise no cutoff, and a 2S pack drags the output down to about 3.7 V.
- Runtime and peak regulator heat, matching program and R10: 2S 3500 mAh 4.2 h / 1.4 W at 0.5 A and 2.0 h / 2.7 W at 1 A; 3S 4400 mAh 6.4 h / 3.5 W at 0.5 A; 4S 4400 mAh 6.4 h / 5.6 W at 0.5 A.

Assumes 85 % of label capacity, 4.1 V/cell at the start, a generic lithium-ion curve and a 2.75 V/cell protection trip.

## Limits of the simulation

The LM338 and 78L05 are behavioural models using typical figures, not vendor models. Battery and adapter resistances are guesses, so charge-current results show only that nothing limits the current. Temperature, oscillation and the original chip's firmware are not simulated.
