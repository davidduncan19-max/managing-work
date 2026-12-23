#!/usr/bin/env python3
"""Run the Pocket-Fi scenarios in ngspice.  Needs `ngspice` on PATH."""
import re, subprocess, tempfile, pathlib
SRC = (pathlib.Path(__file__).parent / "pocketfi.cir").read_text()
PROBES = ["v(vbat)", "v(vout)", "v(adj)", "v(v5)", "v(sense)", "i(vbatt)", "i(vjack)"]
def run(**p):
    s = SRC
    for k, v in p.items():
        s, n = re.subn(rf"\b{k}=\S+", f"{k}={v}", s, count=1)
        assert n, k
    s = s.replace("\n.end\n", "\n.control\nop\nprint " + " ".join(PROBES) + "\nquit\n.endc\n.end\n")
    with tempfile.NamedTemporaryFile("w", suffix=".cir") as f:
        f.write(s); f.flush()
        o = subprocess.run(["ngspice", "-b", f.name], capture_output=True, text=True)
    r = {m[0].lower(): float(m[1]) for m in re.findall(r"^(\S+\(\S+\)) = (\S+)", o.stdout, re.M)}
    assert len(r) == len(PROBES), o.stdout + o.stderr
    return r
def show(name, **p):
    r = run(**p); rl = p.get("RLOAD", 5.4); il = r["v(vout)"] / rl
    print(f"{name:46s} VBAT {r['v(vbat)']:5.2f}  VOUT {r['v(vout)']:5.2f}  Iload {il:5.2f}A  "
          f"+5V {r['v(v5)']:5.2f}  SENSE {r['v(sense)']:5.3f}  Preg {(r['v(vbat)']-r['v(vout)'])*il:5.2f}W  "
          f"Ibatt {-r['i(vbatt)']:+7.3f}A  Ijack {-r['i(vjack)']:+6.2f}A")
if __name__ == "__main__":
    show("switch ON, no MCU, no load", RLOAD=1e6)
    show("switch ON, 1 A load")
    show("switch ON, 2 A load", RLOAD=2.7)
    show("MCU pin 5 HIGH (soft off)", VPB0=5)
    show("slide switch OFF (pole B as inferred)", SW_ON=0)
    print()
    for v in (9, 8.4, 8, 7.5, 7, 6.5, 6): show(f"battery at {v} V, 1 A load", VBATT=v)
    print()
    show("9 V adapter in jack, 7.2 V battery, no load", VJACK=9, VBATT=7.2, RLOAD=1e6)
    show("12 V adapter in jack, 7.4 V battery, no load", VJACK=12, VBATT=7.4, RLOAD=1e6)
