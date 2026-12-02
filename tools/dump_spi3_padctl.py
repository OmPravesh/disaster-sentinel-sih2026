#!/usr/bin/env python3
"""Read-only: dump the PADCTL words around PY.04 (pin 16, 0x0243d020) and the kernel's view of PY.00-PY.04,
so the PY.01 (pin 22, LoRa RESET) register can be identified before anything writes it. Run with sudo."""
import mmap
import os
import re
import struct

BASE = 0x0243D000
fd = os.open("/dev/mem", os.O_RDONLY | os.O_SYNC)
mem = mmap.mmap(fd, 0x1000, mmap.MAP_SHARED, mmap.PROT_READ, offset=BASE)
print("== PADCTL words (bit0-1 PM, 2-3 PUPD, 4 TRISTATE, 6 E_INPUT, 10 IO_HV, 11 OPEN_DRAIN) ==")
for off in range(0x000, 0x048, 4):
    v = struct.unpack("<I", mem[off:off + 4])[0]
    print(f"0x{BASE + off:08x}: 0x{v:08x}  pm={v & 3} pupd={(v >> 2) & 3} tri={(v >> 4) & 1} "
          f"ein={(v >> 6) & 1} hv={(v >> 10) & 1} od={(v >> 11) & 1}")
mem.close()
os.close(fd)

print("== kernel pinconf for spi3 py0-py4 ==")
pc = [d for d in os.listdir("/sys/kernel/debug/pinctrl") if "2430000" in d][0]
txt = open(f"/sys/kernel/debug/pinctrl/{pc}/pinconf-groups").read()
for name in ("spi3_sck_py0", "spi3_miso_py1", "spi3_mosi_py2", "spi3_cs0_py3", "spi3_cs1_py4"):
    m = re.search(re.escape(name) + r".*?(?=\n\d+ \(|\Z)", txt, re.S)
    body = m.group(0) if m else "(not found)"
    fields = dict(re.findall(r"(pull|tristate|open-drain|io-hv|function)=(\w+)", body))
    print(name, fields)
