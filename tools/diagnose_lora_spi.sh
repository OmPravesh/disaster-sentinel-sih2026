#!/usr/bin/env bash
# Read-only LoRa (SX1278 on SPI1) pad diagnostic for the Jetson Orin Nano. Run: sudo bash tools/diagnose_lora_spi.sh
# Shows pad config (function / tristate / pull) for the radio's pins and the reset line's GPIO level.
set -u
PC=$(ls -d /sys/kernel/debug/pinctrl/*2430000* 2>/dev/null | head -1)
# pin 19 MOSI=pz5, 21 MISO=pz4, 23 SCK=pz3, 24 CS=pz6, 22 RST=py1, 7 DIO0=pac6
echo "== pad config ($PC) =="
grep -iE -A14 "spi1_(mosi|miso|sck|cs0)_pz|spi3_miso_py1|soc_gpio59_pac6" "$PC/pinconf-groups" | grep -iE "group|tristate|pull|func|enable-input|open-drain|io-hv|lock" | head -60
echo "== pinmux owner =="
grep -iE "py1|pz3|pz4|pz5|pz6|pac6" "$PC/pinmux-pins" | head -10
echo "== gpio state =="
grep -E "PY.01|PAC.06|PZ.0[3-6]" /sys/kernel/debug/gpio
echo "== done =="
