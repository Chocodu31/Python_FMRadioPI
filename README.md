# Python_FMRadioPI
Transform an RPI(3B) into a working true FM Radio/Bluetooth Speaker.

## Equipment :
- 3.5 inch LCD Screen GPIO 480x320 XPT2046 Touch Display. (No name)
- TEA5767 FM module
- KY-040 Rotary encoder
- Raspberry Pi 3B (overkill)
- Things to connect them together

## Language :
I choose python because simplicity, however one day i might switch to C or Rust. C to expand my knoledge or Rust to Learn.
There mostly 3 lib, smbus2, gpiozero, and pygames (YEAH PYGAME, I DON'T KNOW WHAT TO USE ELSE)

## Source : 
- Product data sheet https://cdn.sparkfun.com/assets/4/5/f/a/d/TEA5767.pdf
- Tutorial to use i found on internet https://piddlerintheroot.com/fm-radio-tea5767/
- LinuxCircle Code https://github.com/LinuxCircle/tea5767
- Pygames doc https://www.pygame.org/docs/
- this guy https://www.youtube.com/watch?v=GMBqjxcKogA
