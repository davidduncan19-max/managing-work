# Pocket-Fi v2.2: recovered circuit

Reverse engineered from photos of both sides of the board. Nothing here has been checked with a meter yet.

**What it is:** a battery power supply with a push-button on/off and a battery "fuel" indicator. The name and the ~5 V output suggest it powered a portable Wi-Fi router. The 8-pin controller that runs the buttons and red LED is missing; its wiring matches an ATtiny25/45/85.

| File | What it holds |
|---|---|
| `schematic.svg` | Recovered schematic (`make_schematic.py` draws it) |
| `netlist.csv` | Every connection, with confidence |
| `sim/pocketfi.cir`, `sim/run_sim.py` | ngspice model and scenarios |
| `sim/pocket-fi.falstad.txt` | Import at <https://www.falstad.com/circuit/> (`make_falstad.py` writes it) |

## Part values

R1 5.6k, R2 1.8k (these two are printed as values on the board, the numbers are mine), R3 1k, R4 1k, R5 270, R6 10k, R7 10k, R8 1k, R9 39k, R10 4.3k (bands hard to read), C3/C4 0.33 uF, C1/C2 unmarked, D1 marked "2.5A Diode", U1 78L05, U2 LM338T, T1 NPN with E-B-C pinout (part number unreadable).

## Limits of the simulation

The LM338 and 78L05 are behavioural models using typical figures, not vendor models. Battery and adapter resistances are guesses, so charge-current results show only that nothing limits the current. Heat, oscillation and the missing chip's firmware are not simulated.
