# Needs: gcc-avr avr-libc avrdude; for `make test` also libsimavr-dev libelf-dev gcc
CELLS ?= 3
PROG ?= usbasp

all: pocketfi_ups_2S.hex pocketfi_ups_3S.hex pocketfi_ups_4S.hex

pocketfi_ups_%S.elf: pocketfi_ups.c
	avr-gcc -mmcu=attiny85 -Os -Wall -Wextra -DCELLS=$* -o $@ $<

%.hex: %.elf
	avr-objcopy -O ihex -R .eeprom $< $@

test_ups: test_ups.c
	gcc -O2 -Wall -o $@ $< -lsimavr -lelf

test: test_ups pocketfi_ups_2S.elf pocketfi_ups_3S.elf pocketfi_ups_4S.elf
	./test_ups pocketfi_ups_2S.elf 2
	./test_ups pocketfi_ups_3S.elf 3
	./test_ups pocketfi_ups_4S.elf 4

# Factory-default fuses (1 MHz internal clock). Example: make flash CELLS=3 PROG=usbasp
flash: pocketfi_ups_$(CELLS)S.hex
	avrdude -c $(PROG) -p t85 -U lfuse:w:0x62:m -U hfuse:w:0xDF:m -U flash:w:$<:i

.PRECIOUS: %.elf
.PHONY: all test flash
