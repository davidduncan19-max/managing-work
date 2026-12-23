/* Pocket-Fi v2.2 small-UPS firmware for ATtiny85 (also fits ATtiny45), 1 MHz internal clock.
 * Build with -DCELLS=2, 3 or 4 to match the lithium-ion pack (cells in series).
 *
 * Pin 2 PB3  POWER button (pressed = high)    Pin 5 PB0  output off when HIGH (drives T1)
 * Pin 3 PB4  red LED                          Pin 6 PB1  FUEL button (pressed = high)
 * Pin 7 PB2  battery sense, R9 39k / R10 (ADC1, measured against the 5 V rail)
 *
 * R10 is 62k as built, which reads up to 8.1 V: right for a 2S pack, too low for 3S and 4S.
 * The 3S build needs R10 changed to 22k and the 4S build needs 15k. On an unmodified board
 * they would read a dead pack as full and never shut off.
 *
 * This program does NOT control charging and cannot disconnect the battery.
 * The pack needs its own protection board and the jack needs a matching CC/CV charger.
 */
#define F_CPU 1000000UL
#include <avr/io.h>
#include <avr/wdt.h>
#include <util/delay.h>
#include <stdint.h>

#ifndef CELLS
#error "Set CELLS to 2, 3 or 4"
#endif
#if CELLS < 2 || CELLS > 4
#error "CELLS must be 2, 3 or 4"
#endif

/* Trim: (meter volts / reported volts) * 1000. 1000 = no correction. */
#ifndef CAL
#define CAL 1000UL
#endif

/* R10 in ohms for this build, and mV at the battery for a full-scale reading */
#ifndef R10
#define R10 (CELLS == 2 ? 62000UL : CELLS == 3 ? 22000UL : 15000UL)
#endif
#define FULL_MV (5000UL * ((39000UL + R10) / 100) / (R10 / 100) * CAL / 1000UL)

/* 1.1 V reference read against the supply. Above this the 5 V rail has sagged below about
 * 4.3 V, so the pack is nearly dead and the ratio reading would look falsely full. */
#define SAG_COUNT 262

#if CELLS == 2              /* LM338T needs about 7 V in, so 2S must stop early */
#define CELL_OFF  3500UL
#define CELL_WARN 3600UL
#else
#define CELL_OFF  3200UL
#define CELL_WARN 3400UL
#endif
#define CELL_BACK 3800UL    /* must climb this high (charger back) to restart */

#define OUT  PB0
#define FUEL PB1
#define PWR  PB3
#define LED  PB4

#define TICK_MS 20
#define SECS(s) ((s) * 1000UL / TICK_MS)

static uint16_t adc(void)
{
    ADCSRA |= _BV(ADSC);
    while (ADCSRA & _BV(ADSC)) ;
    return ADC;
}

static uint16_t cell_mv(void)
{
    uint32_t sum = 0;
    ADMUX = _BV(MUX3) | _BV(MUX2);          /* 1.1 V reference */
    _delay_ms(1);
    adc();
    uint16_t ref = adc();
    ADMUX = _BV(MUX0);                      /* back to the battery */
    adc();
    if (ref > SAG_COUNT) return 0;
    for (uint8_t i = 0; i < 16; i++) sum += adc();
    return (uint16_t)((sum * (FULL_MV / CELLS / 16)) / 1024);
}

static void output(uint8_t on) { if (on) PORTB &= ~_BV(OUT); else PORTB |= _BV(OUT); }
static void led(uint8_t on)    { if (on) PORTB |= _BV(LED); else PORTB &= ~_BV(LED); }
static void wait(uint16_t ms)  { while (ms >= 10) { _delay_ms(10); wdt_reset(); ms -= 10; } }

/* 4 blinks = full ... 1 blink = nearly empty */
static uint8_t level(uint16_t mv)
{
    if (mv >= 3950) return 4;
    if (mv >= 3750) return 3;
    if (mv >= 3600) return 2;
    return 1;
}

int main(void)
{
    MCUSR = 0;
    wdt_enable(WDTO_2S);
    PORTB = 0;
    DDRB = _BV(OUT) | _BV(LED);
    DIDR0 = _BV(ADC1D);
    ADMUX = _BV(MUX0);                              /* VCC reference, ADC1 */
    ADCSRA = _BV(ADEN) | _BV(ADPS1) | _BV(ADPS0);   /* 125 kHz ADC clock */
    wait(100);

    uint8_t wanted = 1;          /* user wants power: defaults to ON after any restart */
    uint8_t flat = cell_mv() < CELL_OFF;
    uint8_t pwr_n = 0, fuel_n = 0;
    uint16_t low_t = 0, back_t = 0, blink = 0;

    for (;;) {
        wdt_reset();
        uint16_t mv = cell_mv();

        /* Low battery: 5 s below the limit turns the output off.
         * 5 s above the restart level turns it back on by itself. */
        if (!flat) {
            low_t = mv < CELL_OFF ? low_t + 1 : 0;
            if (low_t >= SECS(5)) { flat = 1; back_t = 0; }
        } else {
            back_t = mv >= CELL_BACK ? back_t + 1 : 0;
            if (back_t >= SECS(5)) { flat = 0; low_t = 0; }
        }

        /* POWER: hold 1 s to toggle, so a bump can't cut the load */
        if (PINB & _BV(PWR)) {
            if (pwr_n < 255) pwr_n++;
            if (pwr_n == SECS(1)) wanted = !wanted;
        } else pwr_n = 0;

        output(wanted && !flat);

        /* FUEL: blink the charge level */
        if (PINB & _BV(FUEL)) {
            if (fuel_n < 255) fuel_n++;
            if (fuel_n == 3) {
                led(0); wait(300);
                for (uint8_t i = level(mv); i; i--) { led(1); wait(200); led(0); wait(250); }
            }
        } else fuel_n = 0;

        /* Red LED: quick blink every 2 s = low, solid = shut off for low battery */
        if (++blink >= SECS(2)) blink = 0;
        led(flat || (mv < CELL_WARN && blink < 5));

        _delay_ms(TICK_MS - 4);
    }
}
