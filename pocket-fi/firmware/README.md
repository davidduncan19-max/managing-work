# ATtiny85 small-UPS firmware

Adds button, gauge and low-battery behaviour to an unmodified Pocket-Fi v2.2 board.
Flash the `.hex` that matches the lithium-ion pack: 2S (7.4 V), 3S (11.1 V) or 4S (14.8 V).

| Input / event | Result |
|---|---|
| Power applied | Output on |
| Hold POWER 1 s | Output off / on |
| FUEL | 1 to 4 red blinks = charge level |
| Battery low | Red blink every 2 s |
| Battery flat for 5 s | Output off, red LED solid (3.2 V/cell; 3.5 V/cell for 2S) |
| Charger returns, 3.8 V/cell for 5 s | Output back on by itself |

`make` builds, `make test` runs the compiled program on a simulated chip, `make flash CELLS=3` programs it.

## Limits

- The firmware cannot control charging or disconnect the battery. The pack must have its own
  protection board (BMS), and the jack must be fed by a CC/CV lithium charger matching the pack
  (8.4 V for 2S, 12.6 V for 3S, 16.8 V for 4S). Never use a plain power adapter with a battery connected.
- Charger current must exceed the load, and stay within the pack's rated charge current. Input diode D1 is marked 2.5 A.
- The LM338T burns the extra voltage as heat. Keep the load to about 0.5 A.
- Output is about 5.4 V, and "off" still leaves about 1.25 V.
- Tested in simulation only (`sim/run_charger_sim.py`, `make test`), not on hardware.
