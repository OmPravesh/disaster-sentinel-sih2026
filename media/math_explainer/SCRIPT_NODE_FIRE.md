# Disaster Sentinel — Node_fire narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · a pine hillside, a spark, and the fire node

- In a pine forest, a single spark in dry summer needles can become a wildfire, within minutes.

- Disaster Sentinel's fire node, F I R three, stands guard among the trees. It never sees the whole forest. It has to feel the fire from where it stands.

- In this episode, we'll open it up, the same way we opened the flood node: how it sees flames, how it smells smoke, how it feels the heat, and how three numbers become one decision.

## 2 · open the fire node: ESP32, flame sensor, smoke sensor, BME280, LoRa

- Here's the inside of the fire node. At its heart is the same E S P thirty two as the flood node.

- A flame sensor, that watches for infrared light. It talks in two languages at once: a smooth analog voltage, and a simple digital yes or no.

- A smoke sensor, the M Q two, with a tiny heater inside. It also gives an analog voltage, and a digital alarm line.

- The same weather sensor, the B M E two eighty, on the I squared C bus, and the same LoRa radio, on S P I, both working exactly as we saw in part one.

- So this episode is about the two new sensors: how they turn light and smoke into electricity, and how the chip turns that into a fire score.

## 3 · seeing fire: Planck & Wien, the KY-026's infrared band, inverted output, mapping, comparator

- Everything warm glows. The hotter it is, the shorter the wavelength where it glows brightest. That's Wien's law: the peak wavelength is 2898 micrometre-kelvins, divided by the temperature.

- The Sun, at 5,800 kelvin, peaks right in visible light. A wood flame, around 1,500 kelvin, peaks near two micrometres, in the infrared. And a room, at 300 kelvin, glows far out, near ten.

- The flame sensor looks through a narrow infrared window, just past red, from 0.76 to 1.1 micrometres. A flame pours out light there, while a dark forest at night gives almost none. The full curve is Planck's law.

- Inside is a photo-transistor. Infrared light frees electrons inside it, so more light means more current. On this module, that current pulls the output down: more fire, lower voltage.

- So on the twelve-bit A D C, a dark, clean scene reads high, near four thousand, and a flame drags the reading down, towards a few hundred.

- The firmware turns that upside-down reading into a flame score between zero and one: 3700 minus the reading, divided by 3200. A reading of 900 gives 0.875.

- The module also has a comparator chip. It compares the analog signal with a threshold, set by turning the little blue knob, and flips the digital pin low the moment the signal crosses it.

- If the digital pin says flame, and the analog reading has dropped at all, the firmware makes sure the flame score is at least one half. A second opinion, as with the rain sensor.

- One catch: sunlight contains infrared too. A sunbeam through the trees can look like a flame. That's why this sensor gets half the vote, never all of it. We'll see why that matters at the end.

## 4 · smelling smoke: the MQ-2's heated tin dioxide, falling resistance, divider, mapping

- Now the smoke sensor. Inside its metal cap is a tiny ceramic bead coated with tin dioxide, kept hot by a heater coil. That's why it needs five volts.

- In clean air, oxygen molecules stick to the hot surface, and each one grabs electrons from the tin dioxide. With fewer free electrons, current struggles to cross from grain to grain: the resistance is high.

- When smoke arrives, its molecules react with that oxygen and carry it away. The trapped electrons are set free, current flows easily, and the resistance falls. More smoke, lower resistance.

- How fast does it fall? On a log-log graph, the datasheet curve is almost a straight line. That means a power law: the resistance ratio equals a constant, times the concentration to a negative power.

- On the module, the sensor sits on top of a load resistor, in a voltage divider. So when the sensor's resistance falls, the output voltage rises. Smoke pushes the reading up.

- One wiring rule from the project guide: the heater needs five volts, but the E S P thirty two's pin must never see more than 3.3. So the analog output must be kept below that limit, with a voltage divider if needed.

- On the A D C, clean air reads a few hundred. Thick smoke drives it past three thousand. The smoke score is the reading, minus 500, divided by 3,000. A reading of 2,600 gives 0.70.

- And just like the flame sensor, if the smoke module's digital pin fires, the score is lifted to at least 0.4.

## 5 · feeling the heat: BME280 oversampling, the IIR filter, the heat score, sanity checks

- The third layer is heat, from the same B M E two eighty. But the fire node sets it up more carefully, with two kinds of smoothing.

- First, oversampling. The sensor measures pressure sixteen times and averages them. As we saw with the rain sensor, averaging n readings shrinks the noise by the square root of n: four times less noise.

- Second, a smoothing filter. Each new reading only moves the output one sixteenth of the way towards the new value.

- After sixteen samples, it has covered about 64 percent of a sudden jump. A single hot gust gets smoothed away, but a real fire keeps pushing, and the filtered temperature climbs.

- The heat score is simple: zero up to 30 degrees, rising steadily to one at 70. At 50 degrees, near a fire, it's one half.

- The firmware also throws away impossible readings, and if the weather sensor is missing, it can fall back to a cheaper cousin, the B M P two eighty, which has no humidity.

## 6 · one decision: the weighted vote, the sunlight test, report rate, the real packet, battery, the hub

- Unlike the flood node, the fire node doesn't learn a baseline. A forest is never normally on fire, so each sensor gets a fixed scale instead.

- The three scores are combined with the same weights as the flood node: half for flame, thirty percent for smoke, twenty for heat. With our readings, that's 0.7475. Above 0.7, so this becomes a priority packet.

- Remember the sunbeam? Even a perfect flame score, with no smoke and no heat, adds up to only 0.5. Below the line. It takes flame, smoke and heat together to raise the alarm.

- The worse it looks, the faster it reports: every five seconds normally, every four once the score passes one half, and every three in priority mode.

- The packet has the same 29-byte layout as the flood node's. One small difference: here the scores are cut off, not rounded, so 0.875 travels as 87, and 0.7475 as 74.

- The battery byte uses another voltage divider: two equal resistors halve the battery voltage, so the firmware doubles it back. 3.7 volts is 58 percent.

- At the hub, the smoke score is turned into a gas level in parts per billion, times five thousand. Ours becomes 3,500, past the hub's warning limit of 1,500.

## 7 · the fire node's loop, its three numbers, and a bridge to the landslide node

- So, the fire node. Infrared light becomes a current, then a voltage, then a flame score. Smoke changes the resistance of hot tin dioxide. Heat is measured, smoothed and scaled. And one weighted vote decides whether to shout.

- Next, we climb the slopes, to the landslide node: how a machine feels the ground tilting, using gravity, and how it measures water inside the soil.
