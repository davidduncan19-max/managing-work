#!/usr/bin/env python3
"""Draws the recovered schematic. Usage: make_schematic.py schematic.svg   (needs schemdraw, matplotlib)"""
import schemdraw, schemdraw.elements as e
from schemdraw import flow
schemdraw.theme('default')
d=schemdraw.Drawing(show=False); d.config(fontsize=11,unit=2.2,lw=1.4)
def G(p): d.add(e.Ground().at(p))
def T(p,s,**k): d.add(e.Label().at(p).label(s,**k))
Y=12
# rail
J1=d.add(e.Dot(open=True).at((0,Y)).label('J1 charge jack\n(centre +)','left'))
d.add(e.Line().at((0,Y)).to((2,Y))); d.add(e.Dot())
D1=d.add(e.Diode().at((2,Y)).to((5,Y)).label('D1 "2.5A"'))
d.add(e.Resistor().at((2,Y)).to((2,Y-2.2)).label('R8 1k','bottom')); d.add(e.LED().to((2,Y-4.4)).label('Blue\n(charger\npresent)','bottom')); G((2,Y-4.4))
d.add(e.Line().at((5,Y)).to((22,Y))); d.add(e.Label().at((7,Y+.2)).label('VBAT  ("+9v plain")',color='#b00020'))
d.add(e.Dot().at((6,Y))); d.add(e.Battery().at((6,Y-3)).to((6,Y)).reverse().label('J2 battery\n(round pad = +)','bottom')); G((6,Y-3))
# divider
d.add(e.Dot().at((9.5,Y))); d.add(e.Resistor().at((9.5,Y)).to((9.5,Y-2.2)).label('R9 39k','bottom')); d.add(e.Dot().at((9.5,Y-2.2)))
d.add(e.Resistor().at((9.5,Y-2.2)).to((9.5,Y-4.4)).label('R10 4.3k','bottom')); G((9.5,Y-4.4))
d.add(e.Line().at((9.5,Y-2.2)).to((8.3,Y-2.2))); d.add(e.Tag().left().at((8.3,Y-2.2)).label('SENSE'))
# slide A
d.add(e.Dot().at((13,Y))); d.add(e.Switch().at((13,Y)).to((13,Y-2.2)).label('S1A slide\nswitch','bottom')); d.add(e.Line().to((13,Y-3)))
d.add(e.Dot().at((13,Y-3))); d.add(e.Capacitor().at((13,Y-3)).to((13,Y-5.2)).label('C1','top')); G((13,Y-5.2))
d.add(e.Line().at((13,Y-3)).to((14.2,Y-3)))
U1=d.add(e.Ic(size=(2.6,1.5),pins=[e.IcPin('IN',side='L',pin='3'),e.IcPin('OUT',side='R',pin='1'),e.IcPin('GND',side='B',pin='2')]).right().anchor('IN').at((14.7,Y-3)).label('U1 78L05','top'))
d.add(e.Line().at((14.2,Y-3)).to(U1.IN)); G(U1.GND)
d.add(e.Line().at(U1.OUT).to((19.6,Y-3))); d.add(e.Dot().at((19.0,Y-3))); d.add(e.Capacitor().at((19.0,Y-3)).to((19.0,Y-5.2)).label('C2','bottom')); G((19.0,Y-5.2)); d.add(e.Tag().right().at((19.6,Y-3)).label('+5V'))
# LM338
d.add(e.Dot().at((21.2,Y))); d.add(e.Capacitor().at((21.2,Y)).to((21.2,Y-2.0)).label('C3\n.33','top')); G((21.2,Y-2.0))
U2=d.add(e.Ic(size=(3,1.8),pins=[e.IcPin('IN',side='L'),e.IcPin('OUT',side='R'),e.IcPin('ADJ',side='B')]).right().anchor('IN').at((23,Y)).label('U2 LM338T (+ heatsink)','top'))
d.add(e.Line().at((22,Y)).to(U2.IN))
ox=28; d.add(e.Line().at(U2.OUT).to((36,Y))); T((31,Y+.2),'VOUT ~5.4 V',color='#b00020')
d.add(e.Dot().at((ox,Y))); d.add(e.Resistor().at((ox,Y)).to((ox,Y-3.2)).label('R2 1.8k','bottom')); d.add(e.Dot().at((ox,Y-3.2)))
d.add(e.Resistor().at((ox,Y-3.2)).to((ox,Y-6.0)).label('R1 5.6k','bottom')); G((ox,Y-6.0))
ax=U2.ADJ[0]; d.add(e.Line().at(U2.ADJ).to((ax,Y-3.2))); d.add(e.Line().to((ox,Y-3.2))); d.add(e.Dot().at((ax,Y-3.2))); T((26.3,Y-3.0),'ADJ',color='#b00020')
d.add(e.Line().at((ax,Y-3.2)).to((ax,Y-4.4)))
Q=d.add(e.BjtNpn(circle=True).right().anchor('collector').at((ax,Y-4.4)).label('T1','right')); G(Q.emitter)
d.add(e.Resistor().at(Q.base).left().length(2.0).label('R3 1k','top')); d.add(e.Tag().left().label('MCU 5'))
d.add(e.Dot().at((30.6,Y))); d.add(e.Capacitor().at((30.6,Y)).to((30.6,Y-2.2)).label('C4\n.33','bottom')); G((30.6,Y-2.2))
d.add(e.Dot().at((33.2,Y))); d.add(e.Resistor().at((33.2,Y)).to((33.2,Y-2.2)).label('R4 1k','bottom')); d.add(e.LED().to((33.2,Y-4.4)).label('Green\n(output on)','bottom')); G((33.2,Y-4.4))
d.add(e.Dot(open=True).at((36,Y)).label('J3 power out\n(round pad = +)','right'))
# slide B dashed
d.add(e.Tag().left().at((37.5,2.4)).label('ADJ')); d.add(e.Switch().at((37.5,2.4)).to((40.5,2.4)).label('S1B closes when slide is OFF\n(hidden under switch - INFERRED)','top',color='#8a5a00')); G((40.5,2.4))
# MCU
M=d.add(e.Ic(size=(4.2,4.6),pins=[
 e.IcPin('PB5/RST',side='L',pin='1',slot='4/4',anchorname='p1'),e.IcPin('PB3',side='L',pin='2',slot='3/4',anchorname='p2'),e.IcPin('PB4',side='L',pin='3',slot='2/4',anchorname='p3'),e.IcPin('GND',side='L',pin='4',slot='1/4',anchorname='p4'),
 e.IcPin('VCC',side='R',pin='8',slot='4/4',anchorname='p8'),e.IcPin('PB2/ADC1',side='R',pin='7',slot='3/4',anchorname='p7'),e.IcPin('PB1',side='R',pin='6',slot='2/4',anchorname='p6'),e.IcPin('PB0',side='R',pin='5',slot='1/4',anchorname='p5')]).right().anchor('p1').at((10.5,2.6)).label('8-pin socket: chip MISSING\n(ATtiny25/45/85 pinout fits)','top',color='#b00020'))
G(M.p4)
d.add(e.Line().at(M.p8).right().length(.8)); d.add(e.Tag().right().label('+5V'))
d.add(e.Line().at(M.p7).right().length(.8)); d.add(e.Tag().right().label('SENSE'))
d.add(e.Line().at(M.p6).right().length(.8)); d.add(e.Tag().right().label('FUEL'))
d.add(e.Line().at(M.p5).right().length(.8)); d.add(e.Tag().right().label('MCU 5'))
d.add(e.Line().at(M.p1).left().length(.8)); d.add(e.Tag().left().label('RST'))
d.add(e.Line().at(M.p2).left().length(.8)); d.add(e.Tag().left().label('PWR'))
d.add(e.Line().at(M.p3).left().length(.8)); d.add(e.Tag().left().label('RED'))
# buttons etc
def btn(x,name,res,net):
    d.add(e.Tag().up().at((x,2.4)).label('+5V')) if 0 else T((x,2.6),'+5V')
    d.add(e.Button().at((x,2.4)).to((x,0.4)).label(name,'bottom')); d.add(e.Dot().at((x,0.4)))
    d.add(e.Line().at((x,0.4)).to((x-.6,0.4))); d.add(e.Tag().left().label(net))
    d.add(e.Resistor().at((x,0.4)).to((x,-1.8)).label(res,'bottom')); G((x,-1.8))
btn(24.4,'Power\nbutton','R6 10k','PWR'); btn(29.4,'Fuel\nbutton','R7 10k','FUEL')
d.add(e.Tag().left().at((33.2,2.4)).label('RED')); d.add(e.Line().at((33.2,2.4)).to((34,2.4))); d.add(e.Resistor().at((34,2.4)).to((34,.3)).label('R5 270','bottom')); d.add(e.LED().to((34,-1.8)).label('Red\n(fuel)','bottom')); G((34,-1.8))
S=d.add(e.Ic(size=(2.4,1.9),pins=[e.IcPin('1',side='R',slot='2/2',anchorname='a1'),e.IcPin('2',side='R',slot='1/2',anchorname='a2'),e.IcPin('4 ?',side='L',slot='2/2',anchorname='a4'),e.IcPin('3 ?',side='L',slot='1/2',anchorname='a3')]).right().anchor('a4').at((1.6,2.6)).label('4-pin socket (EMPTY)\npurpose unknown','top',color='#b00020'))
d.add(e.Tag().right().at(S.a1).label('RST')); d.add(e.Tag().right().at(S.a2).label('+5V'))
T((0,Y+2.6),'Pocket-Fi v2.2  -  schematic recovered from photos',fontsize=17,halign='left')
import sys
for f in sys.argv[1:]: d.save(f,dpi=110,transparent=False)
