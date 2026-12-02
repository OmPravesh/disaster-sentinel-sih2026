# Disaster Sentinel — Node_landslide narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · a monsoon slope above a village, the landslide node, and the ground starting to move

- In the mountains, the monsoon pours water onto steep slopes, week after week. Most of the time the hillside holds. But sometimes it doesn't.

- Disaster Sentinel's landslide node, S L D two, is planted right in the slope. If the ground starts to slide, it slides with it.

- And as the block of earth creeps downhill, the node leans over, a few degrees at a time. That lean is exactly what it's built to feel.

- In this episode we'll open it up: why slopes fail, how a chip feels gravity, how a blade measures water in the soil, and how three numbers become one decision.

## 2 · open the landslide node: ESP32, MPU-6050 on bus 0, BME280 on bus 1, capacitive soil probe, LoRa

- Here's the inside of the landslide node. Once again, the same E S P thirty two sits at the centre.

- A motion sensor, the M P U sixty fifty. It contains an accelerometer, so it can feel which way gravity pulls. It talks over I squared C, on pins twenty one and twenty two.

- A soil moisture probe, a black blade pushed into the ground. It speaks only one language: an analog voltage, on pin thirty two.

- The weather sensor, the B M E two eighty, also on I squared C, but on a second, separate bus, pins twenty five and twenty six. And the LoRa radio, on S P I, exactly as before.

- Why two I squared C buses? The two chips don't share an address, so they could share one. But on two separate buses, a wet or broken wire on one can't freeze the other. Every three seconds, the firmware also checks for a missing sensor, and wakes it up again if it comes back.

- Before trusting a chip, the firmware asks it who it is. It reads register hex seven five, called who am I. An M P U sixty fifty answers hex six eight. Other family members give other answers, so the firmware knows exactly which chip it has.

- The weather sensor gets the same check on its own bus, register hex D zero: hex six zero means B M E two eighty, hex five eight means its cheaper cousin.

## 3 · why slopes fail: a block on a ramp, friction, the factor of safety, and what water does to it

- To see what this node is watching for, picture a block of soil on a slope, tilted at an angle beta.

- Gravity pulls it straight down, with its weight W. Split that pull in two: one part drags it along the slope, W sine beta. The other presses it into the slope, W cosine beta.

- Holding it back is friction between the grains. The harder the block is pressed in, the more friction it gets: the pressing force, times the tangent of phi, where phi is the soil's friction angle.

- Engineers divide one by the other and call it the factor of safety. The weight cancels out! For a thirty degree slope of soil with a thirty-five degree friction angle, it's 1.21. Bigger than one, so the slope holds.

- Now the rain arrives. Water fills the gaps between the grains, and its pressure pushes the grains apart, lifting the block with a force U. That cancels part of the pressing force, so friction weakens.

- Measure the water push as a fraction r of the pressing force. Then the factor of safety is simply 1.21 times one minus r. Once water carries just seventeen percent of the load, it drops below one, and the block slides.

- The node can't measure the factor of safety directly. Instead it watches three clues: how wet the soil is, whether a storm is coming, and the most direct one, whether the ground has actually started to move.

## 4 · inside the accelerometer: a tiny mass on springs, comb capacitors, Hooke's law

- So how can a chip feel gravity? Inside the M P U sixty fifty, carved out of silicon, is a tiny weight, called a proof mass, hanging on springs, all smaller than a grain of sand.

- Fingers on the mass sit between fixed fingers on the frame, a couple of micrometres apart. Each pair is a little capacitor, and its capacitance depends on the gap: squeeze the gap, and the capacitance goes up.

- Now tilt the chip. Part of gravity now pulls along the springs, so the mass slides until the spring force balances it. That's Hooke's law: the shift is proportional to the acceleration.

- The shift changes the gaps, the gaps change the capacitance, and a circuit inside the chip measures that change, turning it into a number for the acceleration.

- There are three of these, one for each direction. And here's the subtle part: even sitting perfectly still, the springs must hold the mass up against gravity, so a level chip reads one g, straight up the z axis.

## 5 · tilt in 3D: the chip's axes, gravity split three ways, and tilt = atan2(√(ax²+ay²), |az|)

- Here's the chip, with its three directions: x, y, and z, straight out of the board.

- Level, it feels one g along z, and nothing along x or y.

- Now let the slope push it over by fourteen degrees. Gravity hasn't changed, it still points straight down. But from the chip's point of view, gravity has leaked sideways, into x and y.

- Add up the sideways part with Pythagoras: the square root of a x squared plus a y squared, 0.242 g. The tilt is the angle whose tangent is sideways over vertical: the arc-tangent of 0.242 over 0.970. Fourteen degrees.

- Why use the sideways part, rather than just how much z has dropped? Because near level, the sideways part changes fast, while the vertical part barely moves. At two degrees, the sideways part has changed about sixty times more.

- So even tiny leans show up. With this chip's settings, one step of the reading is about one seventieth of a degree. And the absolute value of a z means it works even if the box is mounted upside down.

## 6 · tilt in firmware: register setup, six bytes, ÷4096, averaging, the 0.3/0.7 smoother, the tilt score

- At start-up, the firmware writes three registers, just like the I squared C writes we saw in part one. The first wakes the chip up. The second sets the range to plus or minus eight g.

- The third switches on a filter that removes shaking faster than about forty-four times a second, like wind or rain on the box.

- Then, every reading, it asks for six bytes, starting at register hex three B: a high byte and a low byte for each of the three directions.

- Shift the high byte left by eight bits, and slot the low byte in below it. X is eight hundred. The same for the others: Y is 585, and Z is 3973.

- Sixteen bits, half for positive and half for negative, cover plus or minus eight g, so one g is 4096 counts. Divide, and we get exactly the readings from our fourteen degree tilt.

- Before computing the angle, the firmware takes five quick readings and averages them. As in part two, averaging five readings divides the noise by the square root of five.

- Then it smooths across readings. Each new angle counts for thirty percent, and the old value keeps seventy. A real lean pulls the value up within a few readings, but one bump of the box barely moves it.

- Finally, the tilt score. The first two degrees are ignored: a pole in the ground is never perfectly straight. From there it climbs steadily, reaching one at seventeen degrees. Our fourteen degree lean scores 0.80.

- And if the chip stops answering five times in a row, the node marks it offline and reports zero. It never makes up a number.

## 7 · water in the soil: the capacitive probe, dielectric constants, the inverted voltage, the soil score

- Now the second clue: water. The soil probe is a single black blade, pushed into the ground. There are no bare metal contacts touching the soil at all.

- Hidden under its coating are two copper strips, forming a capacitor. The electric field between them bulges out into the soil, so the soil itself becomes part of the capacitor.

- How much charge a capacitor holds depends on the material in the field, its relative permittivity, epsilon r. Air is one, dry soil about four, but water is about eighty. So wetter soil means a much bigger capacitance.

- On the board, a small timer chip makes a fast square wave. It passes through a resistor into the probe's capacitor, and the result is smoothed into a steady voltage for the E S P.

- A bigger capacitor soaks up each pulse before it can charge, so less voltage is left over. Just like the flame sensor, it's upside down: more water, lower reading.

- The firmware was calibrated with two readings: about 1200 with the probe in water, and 2800 in dry air. Everything in between is mapped onto zero to a hundred percent.

- Our soaked slope reads fifteen twenty. That's 1280 counts below dry, out of sixteen hundred: eighty percent.

- The soil score ignores anything up to forty percent, normal damp ground, and reaches one at ninety. Eighty percent scores 0.80.

## 8 · the pressure score, the weighted vote, the rain-only test, report rate, the real packet, the hub

- The third clue is air pressure, from the B M E two eighty on the second bus. Storms are areas of low pressure, so the score measures how far the pressure has fallen below 1013 hectopascals, the standard pressure at sea level.

- A falling twenty hectopascals takes the score from zero to one. Our storm reads 1001: a score of 0.60. And as always, impossible readings are thrown away.

- The three scores meet in the same weighted vote as the other nodes. Here, tilt gets half, soil water thirty percent, and pressure twenty. Our slope scores 0.76. Above 0.7, so it's a priority packet.

- Watch how the score grows on our slope. Soaked but still: 0.36, nothing unusual. Leaning eight degrees: 0.56, the node gets watchful. Leaning fourteen: 0.76, alarm.

- And even the wettest storm imaginable, with no movement at all, adds up to only 0.5. Water raises the node's attention, but only real movement can raise the alarm.

- Landslides can be fast, so this node is the chattiest of all: every two seconds normally, every second and a half once the score passes one half, and every single second in priority mode.

- Same 29-byte layout again, with type three for landslide. The raw values travel as floating-point numbers: the tilt in degrees, the moisture in percent, and the pressure in hectopascals.

- Then the scores as whole numbers, seventy six for the vote, the rate flag, the battery, a sequence number, and the C R C that proves nothing was damaged in the air.

- At the hub, the tilt becomes a slope angle, and moisture becomes a saturation fraction. The hub has its own hard limits, and a random forest, like the one in part four, that weighs slope, soil water and rainfall together.

## 9 · the landslide node's chain, and a bridge to the pollution node

- So, the landslide node. Water in the soil weakens the friction that holds a slope. A tiny mass on springs feels gravity, and a little trigonometry turns it into a tilt. A blade capacitor measures the water, the air pressure warns of storms, and one weighted vote decides when to shout.

- Next, we come down to the city, to the pollution node: how a machine smells harmful gases, and how it measures dust in the air with a flash of light.
