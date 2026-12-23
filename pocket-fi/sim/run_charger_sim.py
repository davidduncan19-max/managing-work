# unmodified board, jack fed by a CC/CV lithium charger brick instead of a plain adapter
import subprocess,re
src=open('pocketfi.cir').read()
def run(vcv,icc,batt,rl):
    s=src.replace('VBATT=9','VBATT=%g'%batt).replace('RLOAD=5.4','RLOAD=%g'%rl)
    a='Vjack  jackp 0 {VJACK}'; b='Rjack  jackp VJACK {VJACK > 0 ? 0.1 : 1e9}'
    assert a in s and b in s
    s=s.replace(a,'Bchg 0 VJACK I = (time<5m ? 1 : 0)*%g*max(0,min(1,(%g-V(VJACK))*20))'%(icc,vcv)).replace(b,'Rjl VJACK 0 1meg')
    s=s.replace('\n.end\n','''\n.control
tran 5u 15m
meas tran vwall find v(vout) at=4m
meas tran vmin min v(vout) from=4m to=15m
meas tran ibwall find i(vbatt) at=4m
meas tran vb find v(vbat) at=4m
meas tran ibout find i(vbatt) at=14m
quit
.endc
.end\n''')
    open('/tmp/pocketfi_charger.cir','w').write(s)
    o=subprocess.run(['ngspice','-b','/tmp/pocketfi_charger.cir'],capture_output=True,text=True)
    r={k:float(v) for k,v in re.findall(r'^(v\w+|ib\w+)\s+=\s+(\S+)',o.stdout,re.M)}
    if len(r)<5: print(o.stdout[-900:],o.stderr[-900:]);return
    p=(r['vb']-r['vwall'])*r['vwall']/rl
    print(f"charger {vcv}V/{icc}A pack {batt}V load {5.4/rl:.2f}A: out wall {r['vwall']:.2f} min {r['vmin']:.2f} | into pack {r['ibwall']:+.2f}A, on batt {r['ibout']:+.2f} | pack node {r['vb']:.2f}V | heat {p:.1f}W")
for a in [(12.6,2,10,10.8),(12.6,2,11.1,10.8),(12.6,2,12.2,10.8),(12.6,1,11.1,5.4),(16.8,2,14.8,10.8),(8.4,2,7.4,10.8),(8.4,2,8.0,10.8)]: run(*a)
