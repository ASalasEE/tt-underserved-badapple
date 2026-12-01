#!/usr/bin/env python3
import os, sys, time

path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "pixels_full.txt")
with open(path) as f:
    bits = f.read().strip()

W, H = 64, 48
fsize = W * H
total = len(bits) // fsize
print(f"Reproduciendo Bad Apple!!: {total} cuadros ({total/10:.1f} s)...")
time.sleep(1)

bmap = [
    (0, 0, 0x01), (0, 1, 0x02), (0, 2, 0x04), (0, 3, 0x40),
    (1, 0, 0x08), (1, 1, 0x10), (1, 2, 0x20), (1, 3, 0x80)
]

t0 = time.time()
for fr in range(total):
    chunk = bits[fr*fsize : (fr+1)*fsize]
    out = [f"\033[H\033[JRiscApple SERV RISC-V (1x2 Tiles) | Frame {fr+1}/{total} ({fr/10:.1f}s)"]
    for y in range(0, H, 4):
        row_chars = []
        for x in range(0, W, 2):
            code = 0x2800
            for dx, dy, mask in bmap:
                if chunk[(y + dy) * W + (x + dx)] == "1":
                    code |= mask
            row_chars.append(chr(code))
        out.append("".join(row_chars))
    print("\n".join(out), flush=True)
    target = t0 + (fr + 1) * 0.1
    if target > time.time():
        time.sleep(target - time.time())
