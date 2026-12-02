"""
Disaster Sentinel — LoRa Receiver

Listens for SX1278 LoRa packets via SPI on the Jetson Orin Nano.
Decodes incoming packets and pushes them to the processing pipeline.

For development/simulation: includes a SimulatedReceiver that generates
fake packets for testing without hardware.
"""

import asyncio
import logging
import struct
import time
from typing import Callable, Optional
from datetime import datetime

from receiver.packet_decoder import decode_packet, DecodedPacket, format_packet_log

logger = logging.getLogger(__name__)


class LoRaReceiver:
    """
    SX1278 LoRa receiver using SPI interface.
    
    On Jetson Orin Nano:
      MOSI → Pin 19 (SPI0_MOSI)
      MISO → Pin 21 (SPI0_MISO)
      SCLK → Pin 23 (SPI0_SCK)
      CS   → Pin 24 (SPI0_CS0)
      RST  → Pin 22 (GPIO25)
      DIO0 → Pin 7  (GPIO04, IRQ)
    """

    def __init__(self, config: dict):
        self.config = config
        self.spi = None
        self.running = False
        self._callbacks = []

    def on_packet(self, callback: Callable[[DecodedPacket], None]):
        """Register a callback for received packets."""
        self._callbacks.append(callback)

    async def start(self):
        """Start listening for LoRa packets."""
        try:
            import os
            os.environ["JETSON_MODEL_NAME"] = "JETSON_ORIN_NANO"
            import spidev
            import Jetson.GPIO as GPIO

            # Initialize SPI
            self.spi = spidev.SpiDev()
            self.spi.open(
                self.config.get("spi_bus", 0),
                self.config.get("spi_device", 0)
            )
            self.spi.max_speed_hz = 1000000  # 1 MHz: reliable over header jumper wires (5 MHz was marginal)
            self.spi.mode = 0

            # Initialize GPIO for reset and DIO0
            try:
                GPIO.cleanup()
            except Exception:
                pass
            GPIO.setmode(GPIO.BCM)
            rst_pin = self.config.get("reset_pin", 25)
            dio0_pin = self.config.get("dio0_pin", 4)

            try:
                GPIO.setup(rst_pin, GPIO.OUT)
                GPIO.output(rst_pin, GPIO.LOW)
                await asyncio.sleep(0.01)
                GPIO.output(rst_pin, GPIO.HIGH)
                await asyncio.sleep(0.01)
            except Exception as e:
                logger.warning(f"GPIO Reset pin setup skipped/busy: {e}")

            try:
                GPIO.setup(dio0_pin, GPIO.IN)
            except Exception as e:
                logger.warning(f"GPIO DIO0 pin setup skipped/busy: {e}")

            self.running = True
            await self._wait_for_chip()
            self._configure_verified()
            logger.info("LoRa receiver initialized on SPI")

            # Main receive loop
            polls = 0
            while self.running:
                # Every ~2 s confirm the radio still answers; a dead SPI link reads random bytes
                # that look like endless "CRC errors", so stop reading until it is back.
                polls += 1
                if polls % 200 == 0:
                    if not self._chip_ok():
                        logger.error("SX1278 stopped answering on SPI; pausing receive until it is back")
                        await self._wait_for_chip()
                        self._configure_verified()
                        logger.info("SX1278 answering again; receive re-armed")
                    elif not self._config_ok():
                        self._configure_verified()

                # Watchdog: Ensure SX1278 remains armed in Continuous Receive mode (0x8D)
                try:
                    op = self._read_register(0x01)
                    if (op & 0x07) != 0x05:  # 0x05 is RxContinuous mode
                        self._write_register(0x01, 0x8D)
                except Exception:
                    pass

                has_packet = False
                try:
                    if GPIO.input(dio0_pin):
                        has_packet = True
                except Exception:
                    pass

                # SPI Register 0x12 fallback check for RxDone (0x40)
                if not has_packet:
                    try:
                        irq = self._read_register(0x12)
                        if irq & 0x40:
                            has_packet = True
                    except Exception:
                        pass

                if has_packet:
                    raw_data = self._read_packet()
                    if raw_data:
                        rssi = self._read_rssi()
                        packet = decode_packet(raw_data, rssi)
                        if packet:
                            logger.info(format_packet_log(packet))
                            for cb in self._callbacks:
                                await cb(packet) if asyncio.iscoroutinefunction(cb) else cb(packet)

                await asyncio.sleep(0.01)  # 10ms poll interval

        except ImportError:
            logger.warning("SPI/GPIO libraries not available — use SimulatedReceiver for testing")
            raise

    def _chip_ok(self) -> bool:
        """SX1278 RegVersion (0x42) always reads 0x12; anything else means no working SPI link."""
        try:
            return all(self._read_register(0x42) == 0x12 for _ in range(3))
        except Exception:
            return False

    async def _wait_for_chip(self):
        waited = 0
        while self.running and not self._chip_ok():
            if waited % 30 == 0:
                v = [f"0x{self._read_register(0x42):02X}" for _ in range(3)]
                logger.error(f"SX1278 not responding on SPI (version reads {', '.join(v)}, expected 0x12). "
                             "Check module wiring: VCC->pin 1 (3.3V), GND->pin 6, SCK->23, MISO->21, "
                             "MOSI->19, NSS->24, RST->22, DIO0->7")
            await asyncio.sleep(1)
            waited += 1

    def _configure_sx1278(self):
        """Configure SX1278 registers for LoRa reception (433MHz Low-Frequency mode)."""
        freq = self.config.get("frequency", 433000000)
        sf = self.config.get("spreading_factor", 7)
        bw = self.config.get("bandwidth", 125000)
        sync = self.config.get("sync_word", 0xF3)

        # Set to sleep mode with Low Frequency mode bit (0x08)
        self._write_register(0x01, 0x08)
        # Set to LoRa mode LF
        self._write_register(0x01, 0x88)
        time.sleep(0.01)
        self._write_register(0x01, 0x89)  # Standby

        # Set frequency
        frf = int(freq * (2**19) / 32000000)
        self._write_register(0x06, (frf >> 16) & 0xFF)
        self._write_register(0x07, (frf >> 8) & 0xFF)
        self._write_register(0x08, frf & 0xFF)

        # LNA Gain MAX (G1, highest gain, LNA boost on)
        self._write_register(0x0C, 0x23)
        # FIFO RX Base Addr = 0x00
        self._write_register(0x0F, 0x00)

        # Modem Config 1: BW 125kHz (0x70), CR 4/5 (0x02), Explicit Header (0x00) => 0x72
        self._write_register(0x1D, 0x72)

        # Modem Config 2: Spreading factor + RxPayloadCrcOn (0x04)
        self._write_register(0x1E, (sf << 4) | 0x04)

        # Modem Config 3: AGC Auto On => 0x04
        self._write_register(0x26, 0x04)

        # Preamble 8 bytes
        self._write_register(0x20, 0x00)
        self._write_register(0x21, 0x08)

        # Set sync word
        self._write_register(0x39, sync)

        # DIO0 Mapping -> RxDone (0x00)
        self._write_register(0x40, 0x00)

        # Clear IRQ
        self._write_register(0x12, 0xFF)

        # Set to continuous receive mode LF (0x8D: LoRa + LowFreq + RxContinuous)
        self._write_register(0x01, 0x8D)

        # Registers that must match the nodes exactly; checked after every configure and every ~2 s
        self._expected = {0x06: (frf >> 16) & 0xFF, 0x07: (frf >> 8) & 0xFF, 0x08: frf & 0xFF,
                          0x1D: 0x72, 0x1E: (sf << 4) | 0x04, 0x39: sync}
        logger.info(f"SX1278 configured (433MHz LF mode 0x8D): freq={freq/1e6}MHz, SF={sf}, sync=0x{sync:02X}")

    def _config_ok(self) -> bool:
        bad = {f"0x{a:02X}": f"0x{self._read_register(a):02X}!=0x{v:02X}"
               for a, v in getattr(self, "_expected", {}).items() if self._read_register(a) != v}
        if bad:
            logger.error(f"SX1278 settings don't match the nodes ({bad}); reconfiguring")
        return not bad

    def _configure_verified(self):
        """A write during a loose contact or hot-plug can land corrupted: write, read back, retry."""
        for _ in range(5):
            self._configure_sx1278()
            if self._config_ok():
                return True
            time.sleep(0.2)
        return False

    def _write_register(self, addr: int, value: int):
        """Write a single SX1278 register via SPI."""
        self.spi.xfer2([addr | 0x80, value])

    def _read_register(self, addr: int) -> int:
        """Read a single SX1278 register via SPI."""
        result = self.spi.xfer2([addr & 0x7F, 0x00])
        return result[1]

    def _read_packet(self) -> Optional[bytes]:
        """Read packet data from SX1278 FIFO."""
        # Get IRQ flags
        irq = self._read_register(0x12)
        # Check RxDone flag
        if not (irq & 0x40):
            return None

        # Check CRC error
        if irq & 0x20:
            logger.warning("LoRa CRC error — packet discarded")
            self._write_register(0x12, 0xFF)  # Clear IRQ
            return None

        # Get packet length
        length = self._read_register(0x13)
        # Set FIFO address to current RX address
        self._write_register(0x0D, self._read_register(0x10))

        # Read FIFO
        data = bytes(self.spi.xfer2([0x00] + [0x00] * length)[1:])

        # Clear IRQ flags and re-arm continuous receive
        self._write_register(0x12, 0xFF)
        self._write_register(0x01, 0x8D)

        return data

    def _read_rssi(self) -> int:
        """Read last packet RSSI."""
        return self._read_register(0x1A) - 157

    def stop(self):
        """Stop the receiver."""
        self.running = False
        if self.spi:
            self.spi.close()
        logger.info("LoRa receiver stopped")


class SimulatedReceiver:
    """
    Simulated LoRa receiver for development/testing without hardware.
    Generates realistic fake packets at configurable intervals.
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.running = False
        self._callbacks = []
        self._scenarios = []

    def on_packet(self, callback: Callable):
        """Register a callback for received packets."""
        self._callbacks.append(callback)

    def add_scenario(self, scenario):
        """Add a simulation scenario that generates packets."""
        self._scenarios.append(scenario)

    async def start(self):
        """Start generating simulated packets."""
        from simulation.fake_node import (
            create_normal_flood_packet,
            create_normal_fire_packet,
            create_normal_landslide_packet,
            create_normal_pollution_packet,
        )

        self.running = True
        logger.info("Simulated LoRa receiver started (4 Nodes: FLD1, SLD2, FIR3, POL4)")

        seq = 0
        while self.running:
            # Generate normal packets from all 4 nodes
            for gen_func in [
                create_normal_flood_packet,
                create_normal_fire_packet,
                create_normal_landslide_packet,
                create_normal_pollution_packet,
            ]:
                raw = gen_func(seq)
                packet = decode_packet(raw, rssi=-50)
                if packet:
                    logger.info(format_packet_log(packet))
                    for cb in self._callbacks:
                        if asyncio.iscoroutinefunction(cb):
                            await cb(packet)
                        else:
                            cb(packet)
                seq += 1
                await asyncio.sleep(0.5)  # Stagger packets

            # Run any active scenarios
            for scenario in self._scenarios:
                if hasattr(scenario, 'generate_packet'):
                    raw = scenario.generate_packet(seq)
                    if raw:
                        packet = decode_packet(raw, rssi=-60)
                        if packet:
                            for cb in self._callbacks:
                                if asyncio.iscoroutinefunction(cb):
                                    await cb(packet)
                                else:
                                    cb(packet)
                        seq += 1

            await asyncio.sleep(2.0)  # Wait between cycles

    def stop(self):
        """Stop the simulated receiver."""
        self.running = False
        logger.info("Simulated receiver stopped")
