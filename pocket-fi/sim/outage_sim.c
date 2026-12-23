/* Full power-outage runs: the real compiled firmware on a simulated ATtiny85 (simavr),
 * fed by a battery model and the ngspice output table made by run_outages.py.
 * Usage: outage_sim fw.elf|none series_cells usable_Ah start_soc program_cells step_s R10_kohm   (table on stdin: vb vout ib) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <simavr/sim_avr.h>
#include <simavr/sim_elf.h>
#include <simavr/avr_ioport.h>
#include <simavr/avr_adc.h>
static avr_t *a; static double R10=62; static int off, led, rises, N; static double T[4000][3];
static void h_out(struct avr_irq_t *i, uint32_t v, void *p){(void)i;(void)p;off=v;}
static void h_led(struct avr_irq_t *i, uint32_t v, void *p){(void)i;(void)p;if(v&&!led)rises++;led=v;}
static const double S[]={0,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,1},O[]={2.75,3.25,3.42,3.55,3.62,3.68,3.74,3.82,3.91,4.0,4.08,4.2};
static double ocv(double s){for(int i=1;i<12;i++)if(s<=S[i])return O[i-1]+(O[i]-O[i-1])*(s-S[i-1])/(S[i]-S[i-1]);return 4.2;}
static double look(double v,int c){for(int i=1;i<N;i++)if(v<=T[i][0]){double f=(v-T[i-1][0])/(T[i][0]-T[i-1][0]);return T[i-1][c]+f*(T[i][c]-T[i-1][c]);}return T[N-1][c];}
static void mcu(double vb,double s){ if(!a)return;
  double vcc=vb-1.7<5?vb-1.7:5,p=vb*R10/(39+R10); if(p>vcc+.5)p=vcc+.5; a->vcc=a->avcc=a->aref=vcc*1000;
  avr_raise_irq(avr_io_getirq(a,AVR_IOCTL_ADC_GETIRQ,ADC_IRQ_ADC1),(uint32_t)(p*1000+.5));
  avr_cycle_count_t e=a->cycle+(avr_cycle_count_t)(s*1e6);
  while(a->cycle<e){int st=avr_run(a);if(st==cpu_Done||st==cpu_Crashed){puts("CRASH");exit(1);}}}
int main(int c,char**v){ if(c<5)return 2;
  if(c>7)R10=atof(v[7]);
  int n=atoi(v[2]); double ah=atof(v[3]),soc=atof(v[4]),t=0,good=0,pmax=0,vmin=99,warn=-1;
  while(N<4000&&scanf("%lf %lf %lf",&T[N][0],&T[N][1],&T[N][2])==3)N++;
  if(strcmp(v[1],"none")){elf_firmware_t f;memset(&f,0,sizeof f);if(elf_read_firmware(v[1],&f))return 2;
    a=avr_make_mcu_by_name("attiny85");avr_init(a);avr_load_firmware(a,&f);a->frequency=1000000;a->vcc=a->avcc=a->aref=5000;
    avr_irq_register_notify(avr_io_getirq(a,AVR_IOCTL_IOPORT_GETIRQ('B'),0),h_out,0);
    avr_irq_register_notify(avr_io_getirq(a,AVR_IOCTL_IOPORT_GETIRQ('B'),4),h_led,0);}
  const char*why="?"; double vb=0; int step=0;
  /* settle at start-up with the charger absent */
  for(int i=0;i<8;i++)mcu(n*ocv(soc)-.15*(off?0:look(n*ocv(soc),2)),1);
  if(off){printf("never_on 0 0 %.2f 0 0 0 -1\n",ocv(soc));return 0;}
  /* The program only acts on voltage thresholds, so it runs in real time near them and briefly elsewhere. */
  int fc=c>5?atoi(v[5]):0; double lim=fc==2?3.5:3.2,wl=fc==2?3.6:3.4,dt=c>6?atof(v[6]):60;
  for(;;step++){
    double e=n*ocv(soc),ib=look(e,2),vo=look(e,1); vb=e-.15*ib;
    double p=(vb-vo)*ib; if(p>pmax)pmax=p; if(vo<vmin)vmin=vo;
    if(vo>=4.75)good=t;
    if(a){double x=vb/fc; rises=0;
      if(x<lim+.02)mcu(vb,6); else if(warn<0&&x<wl+.02)mcu(vb,2.3); else mcu(vb,.05);
      if(rises&&warn<0)warn=t;}
    if(off){why="program_cut";break;}
    if(vb/n<2.75){why="BMS_cut";break;}
    soc-=ib*dt/3600/ah; t+=dt; if(soc<=0){why="BMS_cut";break;} }
  double cutcell=vb/n; int sagged=good<t-1.5*dt;
  /* charger back: 2 A into the pack until the program restarts */
  double back=-1; if(off){double r=0;while(soc<1){double w=n*ocv(soc)+.15*2; if(w>n*4.05)w=n*4.05; if(w/fc>3.78)mcu(w,6);if(!off){back=r;break;}soc+=2*60/3600./ah;r+=60;}}
  printf("%s %.2f %.2f %.2f %.2f %.2f %.2f %.2f\n",sagged&&!strcmp(why,"program_cut")?"sag_then_cut":why,good/3600,t/3600,cutcell,pmax,vmin,warn<0?-1:warn/3600,back<0?-1:back/60);
  return 0;}
