## How it works

RiskApple is a bit-serial RISC-V SoC based on the SERV core (Underserved variation), occupying 1x1 tile. It executes instructions directly from external SPI Flash (XIP) and decodes Run-Length Encoded (RLE) video frames, outputting serial pixel data via `uo_out[0]`.

## How to test

Connect an external SPI Flash loaded with the compiled RISC-V firmware and RLE video payload to `uo_out[7:5]` and `ui_in[7]`. Apply a 50 MHz clock and release `rst_n` to stream video bits on `uo_out[0]` until `uo_out[2]` goes high.

## External hardware

External 3.3V SPI NOR Flash (e.g., Winbond W25Q32JV) or RP2040 SPI Flash emulation on the Tiny Tapeout demo board.

## Repository Structure
* `src/`: Synthesizable Verilog RTL for RiscApple (SERV core + SPI XIP + GPIO).
* `badapple_payload/`: Precompiled `firmware.bin`, RLE video bitstream, and terminal Braille player.
* `hardware_bringup/`: PCB bring-up guide, 3.3V SPI Flash wiring, and RP2040 emulation setup.
