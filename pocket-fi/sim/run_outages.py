"""Every program x every pack x every load: one full outage each. Writes results_outages.csv.
Assumes packs start at 4.1 V/cell, deliver 85 % of label Ah, and a BMS that trips at 2.75 V/cell."""
import subprocess,re,csv,os
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); src=open(H+'/pocketfi.cir').read()
subprocess.run('gcc -O2 -Wall -o /tmp/outage_sim %s/outage_sim.c -lsimavr -lelf -lm'%H,shell=True,check=True)
PACK={'7.4V 3500':(2,3.5),'11.1V 4400':(3,4.4),'14.8V 4400':(4,4.4),'14.8V 3000':(4,3.0)}
LOAD=[.1,.25,.5,1,2]; FW=['none','2S','3S','4S']
def table(i):
    f=f'/tmp/of_{i}.txt'
    s=src.replace('RLOAD=5.4','RLOAD=%g'%(5.4/i)).replace('\n.end\n',f'\n.control\ndc Vbatt 4.5 17.2 0.05\nwrdata {f} v(vout) i(vbatt)\nquit\n.endc\n.end\n')
    c=f'/tmp/of_{i}.cir'; open(c,'w').write(s); subprocess.run(['ngspice','-b',c],capture_output=True)
    return ''.join('%s %s %g\n'%(r.split()[0],r.split()[1],-float(r.split()[3])) for r in open(f))
tab={i:table(i) for i in LOAD}
R10={'none':62,'2S':62,'3S':22,'4S':15}   # value each program expects; 'stock' rows use 62k
def one(k):
    fw,p,i,r=k; n,ah=PACK[p]
    e='none' if fw=='none' else f'{H}/../firmware/pocketfi_ups_{fw}.elf'
    o=subprocess.run(['/tmp/outage_sim',e,str(n),str(ah*.85),'0.92',fw[0] if fw!='none' else '0','%g'%(30/i),str(r)],input=tab[i],capture_output=True,text=True).stdout.split('\n')
    o=[l for l in o if re.match(r'\w+ [-\d.]+ ',l)][-1].split()
    return [fw,r,p,i]+o
ks=[(f,p,i,r) for f in FW for r in sorted({62,R10[f]},reverse=True) for p in PACK for i in LOAD]
with ThreadPoolExecutor(os.cpu_count()) as x: rows=list(x.map(one,ks))
hd='program R10_kohm pack load_A ending good_hours total_hours cell_V_at_end max_heat_W min_out_V low_warning_at_h restart_min_after_charger'.split()
with open(H+'/results_outages.csv','w') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(hd); w.writerows(rows)
for r in rows: print(*r,sep=' | ')
