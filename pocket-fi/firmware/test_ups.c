/* Runs the real compiled firmware on a simulated ATtiny85 (simavr) and checks its behaviour.
 * Usage: test_ups firmware.elf cells [R10 in kohm] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <simavr/sim_avr.h>
#include <simavr/sim_elf.h>
#include <simavr/avr_ioport.h>
#include <simavr/avr_adc.h>

static avr_t *a;
static int fails, ledrise, off, led;
static double r10;

static avr_irq_t *pin(int n) { return avr_io_getirq(a, AVR_IOCTL_IOPORT_GETIRQ('B'), n); }
static void h_out(struct avr_irq_t *i, uint32_t v, void *p) { (void)i; (void)p; off = v; }
static void h_led(struct avr_irq_t *i, uint32_t v, void *p)
{
    (void)i; (void)p;
    if (v && !led) ledrise++;
    led = v;
}
static void batt(double v)
{
    /* 78L05 needs about 1.7 V of headroom, so the chip's supply sags with a flat pack.
     * The pin is clamped just above the supply. */
    double vcc = v - 1.7 < 5 ? v - 1.7 : 5, p = v * r10 / (39 + r10);
    if (p > vcc + .5) p = vcc + .5;
    a->vcc = a->avcc = a->aref = vcc * 1000;
    avr_raise_irq(avr_io_getirq(a, AVR_IOCTL_ADC_GETIRQ, ADC_IRQ_ADC1), (uint32_t)(p * 1000 + .5));
}
static void run(double s)
{
    avr_cycle_count_t e = a->cycle + (avr_cycle_count_t)(s * 1e6);
    while (a->cycle < e) {
        int st = avr_run(a);
        if (st == cpu_Done || st == cpu_Crashed) { printf("FAIL crashed\n"); exit(1); }
    }
}
static void chk(const char *n, int ok) { printf("%s  %s\n", ok ? "PASS" : "FAIL", n); fails += !ok; }
static void press(int p, double s)
{
    avr_raise_irq(pin(p), 1); run(s);
    avr_raise_irq(pin(p), 0); run(.1);
}

int main(int c, char **v)
{
    if (c < 3) return 2;
    double n = atoi(v[2]);
    r10 = c > 3 ? atof(v[3]) : n == 2 ? 62 : n == 3 ? 22 : 15;
    elf_firmware_t f;
    memset(&f, 0, sizeof f);
    if (elf_read_firmware(v[1], &f)) return 2;
    a = avr_make_mcu_by_name("attiny85");
    avr_init(a);
    avr_load_firmware(a, &f);
    a->frequency = 1000000;
    a->vcc = a->avcc = a->aref = 5000;
    avr_irq_register_notify(pin(0), h_out, 0);
    avr_irq_register_notify(pin(4), h_led, 0);
    avr_raise_irq(pin(1), 0);
    avr_raise_irq(pin(3), 0);

    double cut = n == 2 ? 3.5 : 3.2;
    batt(n * 3.9); run(1);       chk("powers up with output on", !off);
    press(3, .3);                chk("short bump on POWER ignored", !off);
    press(3, 1.3);               chk("1 s POWER press turns output off", off);
    run(30);                     chk("stays off", off);
    press(3, 1.3);               chk("second press turns it back on", !off);

    double lv[] = {4.1, 3.8, 3.65, 3.55};
    int want[] = {4, 3, 2, 1};
    for (int i = 0; i < 4; i++) {
        char b[80];
        batt(n * lv[i]); run(2.5);
        ledrise = 0;
        avr_raise_irq(pin(1), 1); run(.4 + want[i] * .45); avr_raise_irq(pin(1), 0);
        snprintf(b, sizeof b, "FUEL at %.2f V/cell gives %d blink(s), saw %d", lv[i], want[i], ledrise);
        /* 2S is already in its low-battery warning at 3.55, which adds its own blink */
        chk(b, ledrise == want[i] || (n == 2 && i == 3 && ledrise == want[i] + 1));
        run(.3);
    }
    batt(n * (cut - .1)); run(2);  chk("2 s sag does not cut the output", !off);
    batt(n * 3.8); run(3);         chk("recovers from sag", !off);
    batt(n * (cut - .1)); run(6.5); chk("low battery cuts the output", off);
    chk("red LED solid when cut", led);
    batt(n * (cut + .2)); run(30); chk("battery rebound alone does not restart", off);
    batt(n * 3.95); run(6.5);      chk("charger back: restarts by itself", !off);
    run(3600);                     chk("still on after 1 simulated hour", !off);
    if (n == 2) {
        avr_reset(a); off = 0;
        batt(4.6); run(3);         chk("nearly dead pack (4.6 V) is not mistaken for full", off);
        batt(8.4); run(8);         chk("full 8.4 V charger reading restarts it", !off);
    }
    printf("%s\n", fails ? "SOME TESTS FAILED" : "ALL PASSED");
    return fails != 0;
}
