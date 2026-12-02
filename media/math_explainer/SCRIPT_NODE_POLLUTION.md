# Disaster Sentinel — Node_pollution narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · an industrial valley, chimneys and traffic, smog building up, and the pollution node

- In an industrial town, chimney smoke, traffic, and dust all mix into the air people breathe. On a still winter day, it can build into a haze that hangs over the valley.

- Disaster Sentinel's pollution node, P O L four, stands by the road. It has a tiny colour screen, so anyone walking past can see the air quality for themselves.

- In this episode: how a hot metal oxide smells gas, how a flash of infrared light measures dust, how two chips share one bus, and how two numbers become one decision.

## 2 · open the pollution node: ESP32, MQ-135, GP2Y1010 dust sensor, TFT screen and LoRa sharing one SPI bus

- Inside the pollution node: the same E S P thirty two again, and this time, only two sensors.

- A gas sensor, the M Q one thirty-five, a close cousin of the smoke sensor in the fire node. It gives an analog voltage on pin thirty four.

- A dust sensor, a small dark box with a hole through it. The chip switches its infrared LED on with one pin, and reads the answer as a voltage on another.

- A colour screen, and the LoRa radio. And here's something new: both of them talk over the same S P I wires.

- How can two chips share one set of wires without talking over each other? The clock and data lines are shared, but each chip gets its own chip-select wire.

- Only the chip whose chip-select is pulled low listens. So before sending a packet, the firmware lifts the screen's line high, pulls the radio's low, and the screen simply ignores everything on the bus.

- If the radio doesn't start, the firmware checks it by hand: register hex four two should read hex one two, the SX1278's version number.

## 3 · smelling gas: the MQ-135, its voltage, the 0–500 scale, the AQI bands, the gas score

- The M Q one thirty-five works just like the smoke sensor from the fire episode: tiny grains of tin dioxide, kept hot by a heater.

- Oxygen on the hot surface traps electrons. When polluting gases arrive, like ammonia, nitrogen oxides, benzene or smoke, they react with that oxygen and set the electrons free.

- The sensor's resistance falls, and its output voltage rises.

- The firmware reads the voltage with the twelve-bit A D C, and stretches it onto a scale from zero to five hundred, the same range as an air quality index. On a bad day, a reading of 2048 becomes 250.

- A common air quality index runs from good, below fifty, up to severe, above four hundred. Our 250 lands in poor. To be honest, the node's number is a simple straight-line stand-in on that scale, not the official calculation.

- The gas score is zero for good air, up to fifty, climbs steadily, and reaches one at three hundred. Our 250 scores 0.80.

## 4 · seeing dust: light scattering in the GP2Y1010, the 0.32 ms pulse, sampling at 0.28 ms, volts to µg/m³, the dust score

- The dust sensor is a dark box with a hole through the middle, so air can drift through it. On one side, an infrared LED. On the other, a light sensor, angled so that it can't see the LED directly.

- In clean air, the LED's beam crosses the hole and hits the far wall. The light sensor sees almost nothing.

- But when dust floats through, each grain scatters a little of the light sideways, and some of it reaches the sensor. More dust, more scattered light, more voltage. This time it's not upside down.

- The firmware reports this as P M two point five: particles smaller than two and a half micrometres, about thirty times thinner than a human hair.

- Strictly, this simple sensor can't sort dust by size, so treat that label as an approximation.

- Timing matters. The firmware pulls the LED pin low, which switches the LED on, for just a third of a millisecond. The sensor's output takes a moment to rise, so the firmware waits 0.28 milliseconds, reads the A D C near the peak, then switches the LED off.

- Turning volts into dust is a straight line. Clean air gives about 0.9 volts, and each extra volt means 0.2 milligrams of dust per cubic metre. Our reading of 2017 is 1.625 volts: 145 micrograms per cubic metre.

- The dust score ignores anything up to twenty-five, and reaches one at a hundred and seventy-five. So 145 scores 0.80.

## 5 · the little screen: 128×160 pixels, RGB565 colour maths, traffic-light thresholds, the threat bar

- The pollution node also draws its own little dashboard, on a screen 128 pixels wide and 160 tall.

- Each number is coloured like a traffic light: green, amber or red, using fixed limits. Our air is red on both counts. And a bar shows the combined score: eighty percent of the bar is filled.

- Every pixel's colour is packed into just sixteen bits: five for red, six for green, and five for blue. Green gets the extra bit because our eyes are most sensitive to green.

- Hex F 8 0 0 is red at full strength, and nothing else. Hex F D 2 0 is the amber: full red, two-thirds green. And hex zero seven F F is cyan. Scaling each part up to 255 gives the familiar colour values.

## 6 · two-layer vote, the one-pollutant test, report rate, the real packet, the hub

- This node has only two layers, so the vote is split two ways: fifty-five percent for gas, forty-five for dust. Both our scores are 0.80, so the vote is 0.80, and it's a priority packet.

- Like the other nodes, one sensor can't raise the alarm alone. The worst gas reading, with clean air otherwise, scores 0.55. The worst dust on its own, only 0.45. It takes both together to cross 0.7.

- Air changes more slowly than a landslide, so this node is calmer: every four seconds normally, every three when the score passes one half, and every two and a half in priority mode.

- The same 29-byte packet, type four for pollution. The third layer's slot is simply filled with zeros, so the hub can read every node the same way.

- The vote travels as eighty, the rate flag is three because the score is above 0.6, and the C R C seals it.

- At the hub, the dust becomes a PM two point five reading, and rough estimates of larger dust and carbon monoxide are worked out from the two sensors. 145 is past the warning limit of sixty. And a random forest sorts the air into safe, warning or hazardous.

## 7 · the pollution node's chain, and the whole four-node network

- So, the pollution node. Gas changes the resistance of hot tin dioxide, and becomes a number from zero to five hundred. Dust scatters a flash of infrared light, and a straight line turns volts into micrograms. Two weighted scores decide, and the result goes to the screen and over the air.

- And that completes the tour. Four nodes, each turning physics into a handful of numbers, all speaking the same 29-byte language over LoRa, to one hub, where the random forest and the G R U from parts four and five take over.
