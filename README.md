# Disaster Sentinel

> **Solar-Powered Distributed Early-Warning Network with Layered Sensor Validation and PyTorch GRU AI Predictive Engine**
> Smart India Hackathon (SIH) 2026

---

### Tech Stack

[![ESP32](https://img.shields.io/badge/ESP32-Microcontroller-blue?style=flat-square&logo=espressif&logoColor=white)](https://www.espressif.com/en/products/socs/esp32)
[![C++](https://img.shields.io/badge/C++-Firmware-00599C?style=flat-square&logo=cplusplus&logoColor=white)](https://isocpp.org/)
[![PlatformIO](https://img.shields.io/badge/PlatformIO-Build%20System-orange?style=flat-square&logo=platformio&logoColor=white)](https://platformio.org/)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-GRU%20AI%20Engine-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Flask](https://img.shields.io/badge/Flask-Central%20Command%20Hub-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Web%20Dashboard-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![NVIDIA Jetson](https://img.shields.io/badge/NVIDIA-Jetson%20Orin%20Nano-76B900?style=flat-square&logo=nvidia&logoColor=white)](https://www.nvidia.com/en-us/autonomous-machines/embedded-systems/jetson-orin/)
[![LoRa](https://img.shields.io/badge/LoRa-433%20MHz%20Radio-8B4513?style=flat-square)](https://lora-alliance.org/)
[![GSM](https://img.shields.io/badge/SIM800L-GSM%20SMS%20Alerts-red?style=flat-square)](https://www.simcom.com/)
[![Solar Powered](https://img.shields.io/badge/Solar-Powered%20Nodes-FFD700?style=flat-square&logo=sun&logoColor=black)](#hardware-pin-connections)
[![SIH 2026](https://img.shields.io/badge/SIH-2026-purple?style=flat-square)](https://www.sih.gov.in/)

---

## Project Overview

**Disaster Sentinel** is an early-warning and environmental monitoring system built for areas with limited infrastructure.

The system uses **4 solar-powered ESP32 edge sensor nodes**, each dedicated to monitoring a specific disaster type: Flood, Landslide, Fire, and Air Pollution. Each node transmits compact LoRa packets to a central **NVIDIA Jetson Orin Nano** gateway at the Disaster Relief Center.

The Jetson runs **layered sensor confirmation** and a **PyTorch GRU neural network** that predicts disaster probabilities at **T+15, T+30, and T+60 minutes** ahead of time. Alerts are sent in real-time to a web dashboard, and also via GSM SMS, a buzzer, and strobe warning lights.




## Tutorial Videos

Narrated 3D + maths explainers (1080p, English narration) that walk through the whole system, from the sensors to the dashboard. All videos are on the [**Tutorial videos release**](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/tag/tutorial-videos-v1); the source for every scene is in [`media/math_explainer/`](media/math_explainer/).

**Start here:** [▶ 2-minute 3D overview](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/disaster_sentinel_explainer.mp4) · **New:** [Real-Data Series, 4 videos](#real-data-series-how-the-ai-models-are-trained)

| Video | What it covers | Length | Links |
|---|---|---|---|
| **Part 1**: How a machine feels the world | Sensors → ESP32: analog/ADC, ultrasonic, I²C, SPI | 15:08 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part1.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part1.srt) |
| **Part 2**: How a machine notices something is wrong | Baseline, z-score, sigmoid, 3-layer vote, priority packet | 10:17 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part2.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part2.srt) |
| **Part 3**: How 29 bytes cross the mountains | LoRa: wavelength, dB, path loss, chirps, FFT, airtime, CRC-16 | 11:34 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part3.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part3.srt) |
| **Part 4**: How a forest of questions makes a decision | Random forest: features, Gini, trees, voting, importances | 7:38 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part4.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part4.srt) |
| **Part 5**: How a network learns to see the future | GRU: neurons, recurrence, gates, hidden states, forecast, training | 8:53 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part5.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/part5.srt) |
| **Fire node** (FIR3) | IR flame sensor, MQ-2 gas sensing, BME280, vote, packet | 9:46 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/node_fire.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/node_fire.srt) |
| **Landslide node** (SLD2) | Factor of safety, MEMS accelerometer, 3D tilt, soil probe, pressure | 13:52 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/node_landslide.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/node_landslide.srt) |
| **Pollution node** (POL4) | MQ-135, AQI bands, GP2Y1010 dust sensor, shared SPI, TFT screen | 8:54 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/node_pollution.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/node_pollution.srt) |
| **Software A**: From radio waves to a web server | Architecture, Jetson, Linux, IP/ports/HTTP, SSH + tunnel, SX1278 over SPI, decoding | 13:47 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/software_a.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/software_a.srt) |
| **Software B**: From the server to your screen | Flask API, AI on every packet, browser polling, dashboard tour, alarms + SMS, hands-on | 10:46 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/software_b.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/software_b.srt) |

Parts 1–5 follow one flood reading from the river to the AI. The node episodes do the same for the other three nodes, and the two software episodes explain the Jetson, the API and how to open the dashboard from a laptop over SSH.

### Real-Data Series: How the AI Models Are Trained

Four videos on where the training data for the flood, fire and landslide models comes from, how it is cleaned, and how well the models really do.

| Video | What it covers | Length | Links |
|---|---|---|---|
| 1. **How satellites see the Earth** | Orbits, infrared light, how a satellite spots a fire smaller than a pixel, plus the weather, river and landslide sources | 15:33 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data1.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data1.srt) |
| 2. **Why real data beats made-up data** | The old synthetic floods against real river, rain, fire and landslide records, on a 3D map | 11:26 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data2.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data2.srt) |
| 3. **Cleaning and preparing the data** | Impossible readings, spikes and stuck sensors, training windows, rare events, fair train/test splits | 14:25 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data3.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data3.srt) |
| 4. **Training and results** | How the flood, fire and landslide models learn, ROC curves, alarm thresholds, what works and what doesn't | 16:01 | [▶ Watch](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data4.mp4) · [subtitles](https://github.com/OmPravesh/disaster-sentinel-sih2026/releases/download/tutorial-videos-v1/data4.srt) |

## Project Gallery & Hardware Showcase

All visual assets, circuit schematics, dashboard telemetry, and hardware photographs are cataloged in [`project_images/`](project_images/).

---

### [A] System Architecture Flowchart & Complete Multi-Node Hardware Setup

| End-to-End System Architecture Flowchart |
|:---:|
| ![System Flowchart](project_images/Flowchart.jpg) |
| *Complete system architecture pipeline: Multi-sensor edge data acquisition, SX1278 LoRa transmission, Jetson Orin Nano edge intelligence (Random Forest + PyTorch GRU), real-time web dashboard, and multi-channel emergency alerting.* |

| Full Multi-Hazard Hardware Testbed Array (4 Solar Nodes + Jetson) | Dual-Laptop Command Station & Live Testbed Demonstration |
|:---:|:---:|
| ![Full Hardware Setup](project_images/full_hardware_setup.jpg) | ![Dual Laptop Command Station](project_images/full_hardware_setup01.jpg) |
| *End-to-end physical testbed: All 4 dedicated solar-powered ESP32 multi-hazard sensor nodes (Flood, Landslide, Fire, Air Quality) operating concurrently with the central NVIDIA Jetson Orin Nano AI gateway and LoRa radio receiver.* | *Live hackathon command station: Dual-laptop monitoring terminal running the SIH Technical Approach poster & real-time telemetry dashboard, connected to the active Jetson gateway and 4-node cluster.* |

---

### [B] Circuit Schematics & Network Architecture

| Multi-Node Circuit Architecture | Complete System Pinout & Component Wiring Diagram |
|:---:|:---:|
| ![Multi-Node Circuit Architecture](project_images/multi_node_circuit_architecture.png) | ![Circuit Pinout Schematic](project_images/circuit_pinout_schematic.png) |
| *LoRa star network topology connecting 4 edge nodes to Jetson* | *Full hardware pinout schematic for ESP32 nodes, sensors, and Jetson Orin Nano* |

---

### [C] Dedicated Sensor Nodes & Central AI Gateway Hardware

| Node 1: Flood Monitoring (`FLD1`) | Node 2: Landslide Monitoring (`SLD2`) |
|:---:|:---:|
| ![Flood Monitoring Node](project_images/node_flood_fld1.jpg) | ![Landslide Monitoring Node](project_images/node_landslide_sld2.jpg) |
| *ESP32 Node FLD1: YL-83 Rain Sensor, JSN-SR04T Waterproof Ultrasonic Transducer, BME280, Solar Li-ion & LoRa 433MHz* | *ESP32 Node SLD2: Capacitive Soil Moisture Sensor v2.0, MPU-6050 Gyro/Tilt Inclinometer, Solar Li-ion & LoRa 433MHz* |

| Node 3: Wildfire Monitoring (`FIR3`) | Node 4: Air Pollution Monitoring (`POL4`) |
|:---:|:---:|
| ![Wildfire Monitoring Node](project_images/node_fire_fir3.jpg) | ![Air Pollution Monitoring Node](project_images/node_pollution_pol4.jpg) |
| *ESP32 Node FIR3: KY-026 Flame/IR Photodiode, MQ-2 Gas/Smoke, BME280, Solar Li-ion & LoRa 433MHz* | *ESP32 Node POL4: GP2Y1010AU0F Optical Dust / PM2.5, MQ-135 AQI, OLED Display, Solar Li-ion & LoRa 433MHz* |

| NVIDIA Jetson Orin Nano AI Gateway & LoRa Hub |
|:---:|
| ![Jetson Gateway Hardware](project_images/jetson_orin_gateway.jpg) |
| *Central command hub: NVIDIA Jetson Orin Nano with active cooling, SX1278 SPI LoRa receiver, SIM800L GSM SMS module, 2N2222 active piezo buzzer driver, and 5V strobe light relay.* |

---

### [D] Field Sensor Hardware Callouts & Physical Verification

| Node 1: Sensor Callouts (`FLD1`) | Waterproof Ultrasonic Pipe Transducer |
|:---:|:---:|
| ![Flood Sensor Callouts](project_images/Hardware03.jpg) | ![Ultrasonic Water Level Sensor](project_images/Hardware02.jpg) |
| *Annotated Flood node: Rain plate, MPU-6050 tilt, and SX1278 LoRa radio* | *Field deployment: Waterproof JSN-SR04T ultrasonic transducer mounted on river gauge pipe* |

| Node 2: Sensor Callouts (`SLD2`) | Node 3: Sensor Callouts (`FIR3`) |
|:---:|:---:|
| ![Landslide Sensor Callouts](project_images/Hardware05.jpg) | ![Wildfire Sensor Callouts](project_images/Hardware07.jpg) |
| *Annotated Landslide node: Soil moisture probe and tilt accelerometer* | *Annotated Wildfire node: KY-026 Flame/IR sensor, MQ-2 smoke detector, BME280* |

| Node 4: Sensor Callouts (`POL4`) | Central Hub & Node Bench Verification |
|:---:|:---:|
| ![Air Quality Sensor Callouts](project_images/Hardware06.jpg) | ![Bench Verification Setup](project_images/Hardware04.jpg) |
| *Annotated Pollution node: Optical dust PM2.5 and MQ-135 AQI detector* | *SIH qualifying bench setup: Jetson Orin Nano gateway wired to active sensor stations* |

---

### [E] Prototype Assembly & Breadboard Clustering

| Microcontroller Core Wiring | Breadboard Prototyping Layout |
|:---:|:---:|
| ![ESP32 Node Assembly 01](project_images/esp32_node_assembly_01.jpeg) | ![ESP32 Node Assembly 02](project_images/esp32_node_assembly_02.jpeg) |
| *ESP32 microcontroller pinout header assembly and bus routing* | *Breadboard prototyping of sensor bus and power regulation* |

| Sensor Bus & Power Rails | Multi-Node Transmitter Array |
|:---:|:---:|
| ![ESP32 Sensor Bus Integration](project_images/esp32_node_assembly_03.jpeg) | ![Multi-Node Transmitter Array](project_images/full_demo_network_setup_02.jpeg) |
| *Top-down view of power distribution rails and LoRa SPI connections* | *Benchtop testbed of multi-node LoRa transmitters operating concurrently* |

| Jetson SPI LoRa Header Wiring |
|:---:|
| ![Jetson SPI LoRa Header Detail](project_images/jetson_lora_gateway_01.jpeg) |
| *Jetson Orin Nano 40-pin GPIO header connections: SPI0 bus, interrupt line (DIO0), and reset control* |

---

### [F] IP65 Field Enclosures — 3D Printed, One per Node (SolidWorks 2024)

Four weatherproof enclosures built for unattended sites in Uttarakhand. All four share one **sealed main box** (110 × 165 × 52 mm) that holds the ESP32-DevKitC, Ra-02 LoRa, TP4056 charger and 2 × 18650 cells on a 70 × 90 mm solder board. Under it, each node gets its own **vented sensor pod**: 45° rain-proof louvers, a slotted drain floor, and sun and rain shading from the box above. Every cable enters from below through PG7 glands. An M12 breather vent stops condensation, and the LoRa antenna mounts on a 10 mm sealed bulkhead on top. Every lid carries the **TEAM WAYWOT · SIH 2026** logo.

| Flood Node — FLD1 | Landslide Node — SLD2 |
|:---:|:---:|
| ![Flood node enclosure](project_images/enclosure_flood_fld1.png) | ![Landslide node enclosure](project_images/enclosure_landslide_sld2.png) |
| *Pod: BME280 + **JSN-SR04T probe looking straight down** at the water. The YL-83 rain plate sits on a 20° pole mount above the box.* | *Pod: BME280 + soil-probe cable exit. **MPU6050 is fixed rigidly inside** the box; the soil sensor's electronics are sealed in a printed cap.* |

| Fire Node — FIR3 | Air Pollution Node — POL4 |
|:---:|:---:|
| ![Fire node enclosure](project_images/enclosure_fire_fir3.png) | ![Pollution node enclosure](project_images/enclosure_pollution_pol4.png) |
| *Pod: KY-026 flame sensor behind an **IR window with a 45° rain visor**. A divider keeps the hot MQ-2 heater away from the BME280.* | *Pod: MQ-135 + GP2Y1010 dust sensor lying flat on posts, so air rises through it. The louvers keep it dark, as the sensor needs.* |

| Common Sealed Main Box | Front Lid — TEAM WAYWOT · SIH 2026 |
|:---:|:---:|
| ![Main box](project_images/enclosure_main_box.png) | ![Lid with logo](project_images/enclosure_lid_logo.png) |
| *TPU gasket + 4 × M3 heat-set screws, perfboard standoffs, battery cradle with clamp bar, 3 × PG7 + vent in the bottom wall, pole-mount ears.* | *Engraved logo (prints face-down for a crisp finish) and a node-ID sticker panel. ASA, 5 perimeters, no supports, ≈ 370 g per node.* |

#### Inside each node: electronics and sensors in place (lid and pod shell hidden)

Every node assembly contains reference models of the real parts, dimensioned from the manufacturers' datasheets: the ESP32-DevKitC V4 (Espressif dimension drawing), Ra-02, TP4056, 2 × 18650, perfboard, glands, antenna and every sensor. SolidWorks' interference check runs on the full node; the only overlaps left are the intended gasket squeeze and the cable through its gland.

| Flood — FLD1 | Landslide — SLD2 | Fire — FIR3 | Pollution — POL4 |
|:---:|:---:|:---:|:---:|
| ![Flood inside](project_images/enclosure_inside_flood_fld1.png) | ![Landslide inside](project_images/enclosure_inside_landslide_sld2.png) | ![Fire inside](project_images/enclosure_inside_fire_fir3.png) | ![Pollution inside](project_images/enclosure_inside_pollution_pol4.png) |
| *JSN-SR04T + YL-83 boards on the perfboard; probe and BME280 in the pod* | *MPU6050 fixed on the board; BME280 in the pod, soil probe below* | *MQ-2 + KY-026 (on the IR window axis) and BME280 in the pod* | *GP2Y1010 on its posts and MQ-135 in the pod* |

#### Assembly animations

| Flood — FLD1 | Landslide — SLD2 | Fire — FIR3 | Pollution — POL4 |
|:---:|:---:|:---:|:---:|
| ![Flood assembly](hardware/enclosures/video/SN_Node_FLD1_Flood_assembly.gif) | ![Landslide assembly](hardware/enclosures/video/SN_Node_SLD2_Landslide_assembly.gif) | ![Fire assembly](hardware/enclosures/video/SN_Node_FIR3_Fire_assembly.gif) | ![Pollution assembly](hardware/enclosures/video/SN_Node_POL4_Pollution_assembly.gif) |

Full-resolution MP4s: [`hardware/enclosures/video/`](hardware/enclosures/video/). Each part flies in to its mounted position, the lid closes, then the camera orbits the finished node.

CAD, STEP, STL, print settings, bill of materials and the assembly guide are in [`hardware/enclosures/`](hardware/enclosures/README.md).

---

### [G] Sentinel Universal Node PCB — SUN-1 rev B (Ready to Order · Hardware v2.0)

We are developing our own PCB: **one universal board that can become any of the four nodes** (Flood, Landslide, Fire, Pollution). Sensors plug into labelled, keyed ports, and the board is configured for its node type, so one PCB design serves the whole network.

> SUN-1 is kept separate from the running system. The four deployed nodes (FLD1, SLD2, FIR3, POL4), their firmware and the Jetson gateway are unchanged. It will be integrated after prototype testing.

| 3D Render | Top View, Component Labels & Port Pinouts |
|:---:|:---:|
| ![SUN-1 Universal Node PCB 3D render](project_images/sun1_pcb_3d.png) | ![SUN-1 Universal Node PCB top view](project_images/sun1_pcb_top.png) |
| *Compact 100 × 80 mm 2-layer board: ESP32-S3, LoRa radio (same network as the current gateway), solar / USB-C battery charging, with 3D models of every part.* | *Every connector pin is named on the board, every part carries its reference, and diodes, LEDs and chips show their polarity / pin-1 marks.* |

| Bottom Side | Copper Traces (Top = red, Bottom = blue) |
|:---:|:---:|
| ![SUN-1 Universal Node PCB bottom view](project_images/sun1_pcb_bottom.png) | ![SUN-1 copper traces](project_images/sun1_copper_traces.png) |
| *All parts on the top side for single-side machine assembly; ground pour and stitching vias on the bottom.* | *Clean 0/45/90-degree routing, ground pours on both layers, and a keep-out under the ESP32 antenna.* |

| Top Copper Layer | Bottom Copper Layer |
|:---:|:---:|
| ![SUN-1 top copper layer](project_images/sun1_copper_top.png) | ![SUN-1 bottom copper layer](project_images/sun1_copper_bottom.png) |
| *USB-C sits beside the ESP32's USB pins; the USB data pair is routed as a matched pair with no vias.* | *Bottom layer: mostly a continuous ground plane, crossed by short signal links.* |

| Schematic (power input, charger and battery protection sheet) |
|:---:|
| ![SUN-1 schematic](project_images/sun1_schematic.png) |
| *The schematic is split into an overview page plus six sheets (power, regulators, MCU, radio and display, and two sensor-port sheets), with a short explanation on every block.* |

**What SUN-1 improves over the breadboard nodes:**
- Built-in battery protection, reverse-polarity protection and temperature-safe charging for sealed outdoor enclosures.
- Sensor power switched off during deep sleep, with soft-start so switching sensors on never resets the microcontroller.
- Protected sensor inputs, so 5 V sensors can't damage the microcontroller, and ESD protection on external sensor cables.
- Battery and solar monitoring on board.
- One board design for every hazard type, which simplifies manufacturing and maintenance.
- Every component is in stock at JLCPCB. The design passes the electrical rules check, design rules check and board function tests, and its key circuits were simulated.

---

### [H] Central Command Web Dashboard & 3D Tactical GIS

| Master Executive Overview (`/dashboard`) | Live Multi-Hazard Telemetry (`/monitoring`) |
|:---:|:---:|
| ![Dashboard Master Overview](project_images/dashboard_executive_overview.png) | ![Live Monitoring Telemetry](project_images/dashboard_live_telemetry.png) |
| *Situational awareness command panel: 4 hazard status cards, global threat index, GRU trajectory, and safety tripwires.* | *Real-time telemetry streams with calibrated radial gauges, sensor diagnostics, and active thresholds.* |

| Tactical 2D GIS Disaster Map (`/map`) | 3D Himalayan Tactical Terrain GIS (`/map3d`) |
|:---:|:---:|
| ![Geospatial Disaster Map](project_images/dashboard_gis_map_2d.png) | ![3D Himalayan Satellite Terrain](project_images/dashboard_3d_terrain_satellite.png) |
| *Interactive Leaflet GIS map with Uttarakhand regional bounds, threat radiuses, and sensor station inspector.* | *WebGL 3D Digital Elevation Model with satellite imagery, Himalayan elevation relief, and 3D node markers.* |

| 3D Topographic Contour & Ridge View (`/map3d`) | PyTorch GRU AI Forecast Engine (`/analytics`) |
|:---:|:---:|
| ![3D Topographic Terrain View](project_images/dashboard_3d_terrain_topo.png) | ![PyTorch GRU AI Forecast Engine](project_images/dashboard_ai_forecast_gru.png) |
| *3D topographic contour lines highlighting mountain slopes and runoff channels for landslide & flood analysis.* | *Deep learning recurrent forecast: Recorded historical steps vs projected +10m to +50m trajectory.* |

| Multi-Variable LoRa Historical Telemetry Stream (`/analytics`) |
|:---:|
| ![Multi-Variable Telemetry Stream](project_images/dashboard_telemetry_stream.png) |
| *Rolling observation window of LoRa packets across all 4 field stations with one-click CSV dataset export.* |

---

### [I] Technical Posters & Documentation

| SIH Technical Approach (Page 1) | System Architecture & Pipeline (Page 2) |
|:---:|:---:|
| ![Documentation Page 1](project_images/Documentation00.jpg) | ![Documentation Page 2](project_images/Documentation01.jpg) |
| *Problem statement, solution overview, and system features* | *Layered validation architecture and hardware-in-the-loop pipeline* |

| Implementation & Results (Page 3) |
|:---:|
| ![Documentation Page 3](project_images/Documentation02.jpg) |
| *Hardware setup, field validation results, and edge deployment specifications* |

---

## Layered Sensor Confirmation

To eliminate false alarms, every disaster type is validated across multiple dedicated sensor layers:

| Disaster | Node ID | Mode | Layer 1 (Primary) | Layer 2 (Corroborating) | Layer 3 (Context) |
|----------|---------|------|-------------------|--------------------------|--------------------|
| **Flood** | `FLD1` | 3-Layer | BME280 (Pressure drop + High humidity) | Rain Sensor (YL-83) | Ultrasonic Water Level (HC-SR04) |
| **Landslide** | `SLD2` | 3-Layer | BME280 (Pressure & Rain storm context) | Capacitive Soil Moisture | MPU6050 (Tilt & Gyro Vibration) |
| **Fire** | `FIR3` | 3-Layer | BME280 (Temp spike + Humidity drop) | MQ-2 Gas/Smoke Sensor | Flame/IR Sensor (KY-026) |
| **Pollution** | `POL4` | 2-Layer | Bypassed in 2-Layer Mode | PM2.5 Dust Sensor (GP2Y1010AU0F) | MQ-135 Air Quality (AQI) |

### Alert Rules

**3-Layer Nodes (FLD1, SLD2, FIR3):**
- [RED] All 3 layers triggered AND combined score >= 0.75 -> Full alert: Dashboard + SMS + Buzzer + Strobe
- [ORANGE/YELLOW] 1 to 2 layers triggered -> Warning shown on dashboard
- [GREEN] Single-layer trigger only -> Rejected as a false alarm

**2-Layer Node (POL4):**
- [RED] Both layers triggered AND combined score >= 0.75 -> Full alert
- [ORANGE/YELLOW] 1 layer triggered AND combined score >= 0.55 -> Warning

---

## Hardware Pin Connections

A summary of pin connections for all 4 ESP32 nodes and the Jetson gateway. For full schematic diagrams and power wiring, see [hardware_pinout_guide.md](hardware_pinout_guide.md).

### LoRa Module (SX1278) -- Common to All 4 Nodes

| SX1278 Pin | ESP32 Pin | Notes |
|---|---|---|
| SCK | GPIO 18 | SPI Clock |
| MISO | GPIO 19 | SPI Master-In-Slave-Out |
| MOSI | GPIO 23 | SPI Master-Out-Slave-In |
| NSS / CS | GPIO 5 | SPI Chip Select |
| RST | GPIO 14 | Hardware Reset |
| DIO0 | GPIO 2 | Interrupt (IRQ) |
| VCC | 3.3V | 3.3V Power |
| GND | GND | Ground |

### Node 1: Flood Monitoring (FLD1)

| Component | Pin | ESP32 Pin | Function |
|---|---|---|---|
| HC-SR04 Ultrasonic | TRIG / ECHO | GPIO 13 / GPIO 12 | Distance to water surface (critical < 3 m) |
| YL-83 Rain Sensor | AO / DO | GPIO 34 / GPIO 27 | Rain density reading |
| BME280 | SDA / SCL | GPIO 21 / GPIO 22 | Temperature, pressure, humidity |
| Battery Monitor | ADC | GPIO 36 | Voltage divider (10k/10k) |

### Node 2: Landslide Monitoring (SLD2)

| Component | Pin | ESP32 Pin | Function |
|---|---|---|---|
| MPU6050 Gyro/Tilt | SDA / SCL | GPIO 21 / GPIO 22 | Ground tilt & vibration |
| Soil Moisture v1.2 | AOUT | GPIO 32 | Soil water saturation |
| BME280 | SDA / SCL | GPIO 21 / GPIO 22 | Temperature, pressure, humidity |
| Battery Monitor | ADC | GPIO 36 | Voltage divider (10k/10k) |

### Node 3: Fire Monitoring (FIR3)

| Component | Pin | ESP32 Pin | Function |
|---|---|---|---|
| KY-026 Flame Sensor | AO / DO | GPIO 34 / GPIO 27 | Infrared flame detection |
| MQ-2 Smoke/Gas | AO / DO | GPIO 35 / GPIO 26 | Gas concentration reading |
| BME280 | SDA / SCL | GPIO 21 / GPIO 22 | Temperature, pressure, humidity |
| Battery Monitor | ADC | GPIO 36 | Voltage divider (10k/10k) |

### Node 4: Air Pollution Monitoring (POL4 -- 2-Layer Mode)

| Component | Pin | ESP32 Pin | Function |
|---|---|---|---|
| MQ-135 Air Quality | AO / DO | GPIO 34 / GPIO 27 | AQI reading |
| GP2Y1010AU0F Dust | LED Drive / Vo | GPIO 12 / GPIO 35 | PM2.5 dust density |
| Battery Monitor | ADC | GPIO 36 | Voltage divider (10k/10k) |

### Jetson Orin Nano -- Gateway & Alert System

| Device | Device Pin | Jetson 40-Pin Header | Pin No. | Notes |
|---|---|---|---|---|
| SX1278 LoRa | MOSI / MISO / SCK / CS | SPI0 pins | 19 / 21 / 23 / 24 | SPI LoRa interface |
| SX1278 LoRa | RST / DIO0 | GPIO25 / GPIO04 | Pin 22 / Pin 7 | Reset & IRQ |
| SIM800L GSM | TXD / RXD | UART1_RXD / TXD | Pin 10 / Pin 8 | SMS alerts |
| Piezo Buzzer | Signal / GND | GPIO18 / GND | Pin 12 / Pin 14 | Audio alarm |
| Strobe Relay | IN | GPIO23 | Pin 16 | 5V relay for warning light |

### Hardware v2.0 Roadmap: Custom Carrier PCB & Weatherproof Enclosure
While initial bench testing and field qualification were conducted using modular breadboards and jumper wires, the system is actively transitioning to **Hardware v2.0** for permanent field deployments:
- **Sentinel Universal Node PCB (SUN-1)**: one dual-layer PCB for all four node types, with an ESP32-S3, LoRa radio, protected solar battery charging and plug-in sensor ports. The design is complete and passes design-rule checks; the first prototype boards are next. See section [G] above.
- **IP65 3D-Printed Node Enclosures**: a common sealed main box plus a node-specific vented sensor pod for each of the 4 nodes, printed in UV-resistant ASA with a TPU gasket, PG7 glands, a breather vent and a pole mount. The design is complete; test prints are next. See section [F] above and `hardware/enclosures/`.

---

## PyTorch GRU AI Prediction Engine

The Jetson anomaly engine (`jetson/engine/ai_predictor.py`) and the Flask dashboard run separate GRU models. The Jetson anomaly engine uses the following configuration.

- **Input**: 30-timestep sliding window of sensor anomaly scores.
- **Output**: Disaster probability forecasts for **T+15**, **T+30**, and **T+60 minutes**.
- **Auto-Training**: If model weights are missing at startup, the system automatically generates synthetic data and trains the model (~30 seconds) before serving alerts.

### Reading a dashboard forecast

The web hub uses nine completed station intervals and the latest reading. Flood uses 15-minute intervals and projects five steps to +75 minutes. Other stations use 10-minute intervals and project to +50 minutes. The first live forecast takes **135 minutes for flood** or **90 minutes for other stations** with uninterrupted packets. Current sensor limits and the Random Forest checks still run during this period.

- `/api/state` and `/api/forecast/<node_id>` return a `forecast_state` of `waiting`, `warming`, `live`, `stale`, `drill` or `unavailable`. Check each forecast's `success` before using its projected values. An empty forecast has an unknown threat level.
- A link older than 15 seconds pauses the projection. A gap longer than one model interval restarts history collection. History is in memory and restarts with the hub.
- Drills show simulated projections. They can still activate connected alarm hardware. Their samples stay out of the live GRU windows and recent station readings.
- The flood dashboard flags missing rainfall inputs, which the current model treats as zero. Fire and landslide **daily danger** is a weather percentile (`danger_index`), separate from the GRU probability. It can be available while a station is collecting history.

### Models trained on real Uttarakhand data

Video explanation: [Real-Data Series](#real-data-series-how-the-ai-models-are-trained) (4 parts).

These results describe the checked-in models. The flood GRU weights were tested on 2026, but the saved probability calibration also used that season. Its ranking score does not establish that the displayed percentages are accurate on new data.

| Station | Model | Trained on | Tested on | Result |
|---|---|---|---|---|
| FLD1 flood | GRU, 15-min steps to +75 min, plus the chance of a 0.5 m rise | CWC river gauges at Karnaprayag, Lambagarh, Rudraprayag and Marchula (India-WRIS) + ERA5 hourly rain, 2023–2025 | 2026 monsoon | Rapid-rise warning AUC 0.857 (trend rule 0.627); level error on moving water 0.303 m at +75 min (no-change 0.308 m) |
| SLD2 landslide | Logistic regression on 30 days of rain + soil moisture | 89 rain-triggered landslides (NASA Global Landslide Catalog), 2007–2013 | 2014–2016, 36 landslides | ROC-AUC 0.706 (3-day rain rule 0.637) |
| FIR3 fire | Boosted trees on daily heat, dryness, wind and rain | NASA FIRMS VIIRS fires in 14 forest cells, 2012–2021 | 2022–2025 | ROC-AUC 0.809 (fire calendar 0.712) |

Live, the hub fetches the same weather from Open-Meteo (ECMWF) every 30 minutes; landslide and fire show as a 0–100 danger for the day. The raw data stays on the training machine (`data/`, git-ignored, ~25 MB); only the model files go to the Jetson. To rebuild everything:

```bash
python ai/downloaders/download_cwc_levels.py
python ai/downloaders/download_landslide_events.py
python ai/downloaders/download_fire_events.py
python ai/train_flood_real.py
python ai/train_landslide_real.py
python ai/train_fire_real.py
```

Data: India-WRIS (Central Water Commission), NASA Global Landslide Catalog, NASA FIRMS, weather data by [Open-Meteo.com](https://open-meteo.com) (ERA5 and ECMWF, CC BY 4.0), Uttarakhand boundary from geoBoundaries (DataMeet, CC BY 2.5 IN).

### Compare flood forecasts without replacing deployed weights

After downloading the CWC data, run the first command to score the saved model. The next two train and evaluate a separate candidate under the ignored `data/` directory.

```bash
python ai/train_flood_real.py --evaluate-only
python ai/train_flood_real.py --model-dir data/flood_candidate
python ai/train_flood_real.py --model-dir data/flood_candidate --evaluate-only
```

New training runs select epochs on early 2025 and refit through July 2025. August–October 2025 calibrates rapid-rise probabilities, and 2026 measures performance. Windows spanning the calibration boundary are excluded. Compare error by lead time against holding the last level and continuing the last hour's trend. Rapid-rise ranking uses ROC-AUC and average precision. Lower Brier scores indicate smaller probability errors.

Run `python -m unittest tools.test_forecasts` for offline checks with the bundled models. No weather downloads or GPIO are needed.

---

## Quick Start Guide

### 1. Run the Central Command Web Dashboard & 3D Tactical GIS

Run the full Flask Central Command server with real-time PyTorch GRU forecasting and 3D WebGL terrain mapping:

```bash
python web/server.py
```

> [!NOTE]
> The endpoints below are hosted locally on your device or NVIDIA Jetson gateway. Run `python web/server.py` first, then open:
> - **Executive Command Dashboard**: [http://localhost:5000](http://localhost:5000) (or via Jetson Wi-Fi: `http://192.168.1.50:5000`)
> - **Live Telemetry & Gauges**: [http://localhost:5000/monitoring](http://localhost:5000/monitoring)
> - **Tactical 2D GIS Map**: [http://localhost:5000/map](http://localhost:5000/map)
> - **3D Himalayan Tactical Terrain GIS**: [http://localhost:5000/map3d](http://localhost:5000/map3d)
> - **AI Forecast Engine**: [http://localhost:5000/analytics](http://localhost:5000/analytics)
> - **Hardware & Actuator Relays**: [http://localhost:5000/hardware](http://localhost:5000/hardware)

### 2. Run the Gateway Orchestrator (Simulation Mode)

No hardware required for simulated LoRa test streams:

```bash
cd jetson
python main.py --simulate --port 8080
```

Open embedded FastAPI SPA: `http://localhost:8080`

### 3. Train or Retrain the AI Models

```bash
python ai/jetson_model/train_gru_model.py --epochs 100
```

Model weights are saved to `jetson/data/models/`.

### 3. Run Disaster Scenarios

```bash
# Pollution event (AQI & PM2.5 escalation)
python simulation/pollution_scenario.py

# Flood event
python simulation/flood_scenario.py

# Fire event
python simulation/fire_scenario.py

# Landslide event
python simulation/landslide_scenario.py

# False alarm rejection test
python simulation/false_alarm_scenario.py
```

### 4. Flash ESP32 Firmware

```bash
# Node 1 (Flood - FLD1)
cd firmware/node_flood && pio run -t upload

# Node 2 (Landslide - SLD2)
cd firmware/node_landslide && pio run -t upload

# Node 3 (Fire - FIR3)
cd firmware/node_fire && pio run -t upload

# Node 4 (Pollution - POL4)
cd firmware/node_pollution && pio run -t upload
```

---

## Repository Structure

| Folder / File | What it contains |
|---|---|
| `ai/jetson_model/train_gru_model.py` | PyTorch GRU model trainer for all 4 disaster types |
| `firmware/node_flood/` | ESP32 firmware for Flood node (FLD1) — 3-layer mode |
| `firmware/node_landslide/` | ESP32 firmware for Landslide node (SLD2) — 3-layer mode |
| `firmware/node_fire/` | ESP32 firmware for Fire node (FIR3) — 3-layer mode |
| `firmware/node_pollution/` | ESP32 firmware for Pollution node (POL4) — 2-layer mode |
| `jetson/config.yaml` | Central configuration for all 4 nodes and Jetson settings |
| `jetson/main.py` | Master startup script — launches all services on the Jetson |
| `jetson/receiver/` | SX1278 SPI LoRa packet receiver and binary decoder |
| `jetson/data/models/` | Trained PyTorch GRU model weight files (.pt) |
| `jetson/engine/three_layer_validator.py` | 3-layer and 2-layer sensor confirmation logic |
| `jetson/engine/ai_predictor.py` | PyTorch GRU neural network and prediction manager |
| `jetson/engine/risk_predictor.py` | Risk scoring, severity levels, and ETA calculation |
| `jetson/alerts/` | SMS (SIM800L), buzzer, and strobe light alert drivers |
| `web/server.py` | Flask Central Command Server with REST API & 3D WebGL GIS engine |
| `web/templates/` | Multi-page templates: Dashboard, Monitoring, 2D Map, 3D Terrain, Analytics |
| `web/templates/map3d.html` | WebGL 3D Himalayan Digital Elevation Model (DEM) with MapLibre GL |
| `jetson/dashboard/app.py` | FastAPI web server with REST API and WebSocket support |
| `jetson/dashboard/static/` | Frontend CSS and JavaScript for the web dashboard |
| `jetson/dashboard/templates/` | HTML shell for the Single-Page Application |
| `project_images/` | All hardware photos, CAD enclosure models, custom PCB layouts, circuit schematics, and dashboard screenshots |
| `hardware/enclosures/` | IP65 3D-printed enclosures for all 4 nodes: SolidWorks parts/assemblies, STEP, STL, renders, build scripts and assembly guide |
| `hardware_pinout_guide.md` | Full hardware pin wiring and power circuit reference |
| `simulation/` | Scenario scripts to simulate disaster events for testing |
| `media/math_explainer/` | Tutorial video series: ManimGX scenes, narration scripts and render pipeline (videos on the release) |
| `media/explainer_video/` | Blender build scripts and storyboard for the short 3D overview video |

---

## License

Built for **Smart India Hackathon (SIH) 2026**.
