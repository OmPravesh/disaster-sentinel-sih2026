# Disaster Sentinel — Part 1 narration script

*How a machine feels the world* · voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

Every number below comes from the project's own code: `firmware/node_flood/src/` (sensors, config, anomaly, packet) and the SX127x LoRa library it uses.

## 1 · Cold open — the valley and the series map

- High in the Himalayas, a river can rise by metres, in a single night.

- Disaster Sentinel is a network of small, solar powered sensor nodes, that watch for floods, landslides, forest fires, and polluted air.

- Each node sends what it senses by radio, to a small AI computer, that predicts danger before it arrives.

- In this series, we will follow one single number, all the way from the river to the AI, and understand every step, and all the maths behind it.

- In part one: how a machine feels the world. How sensors turn water, rain and air, into electricity, and how a tiny chip turns electricity into numbers.

## 2 · Inside the flood node

- Let's open up the flood node. At its heart is the E S P thirty two: a tiny computer, smaller than a matchbox, running at two hundred and forty million cycles a second.

- Around it are four parts. A rain sensor, that speaks with a smooth, analog voltage.

- An ultrasonic sensor, that measures the river with sound, using simple digital pulses.

- A weather sensor, the B M E two eighty, that talks over a two-wire bus, called I squared C.

- And the LoRa radio, that talks over a faster, four-wire bus, called S P I.

- Four parts. Four ways of talking. Let's learn each one, from the very beginning.

## 3 · Analog vs digital, and the rain sensor

- A computer only understands numbers. But the world is not made of numbers. Rain, heat, pressure, the height of a river, all change smoothly.

- A sensor turns them into a voltage, a kind of electrical pressure, measured in volts.

- A voltage that can take any value is called an analog signal.

- A voltage that is only ever low or high, zero or one, is a digital signal.

- Let's start with analog, and the rain sensor. It's a plate, covered in thin metal tracks, that don't touch each other.

- When it's dry, electricity can't jump between them. The resistance between the tracks is huge: hundreds of thousands of ohms.

- But when a raindrop lands across two tracks, water bridges the gap, and current can flow. The more water, the lower the resistance.

- The module puts this resistance into a voltage divider: two resistors in a line, sharing the 3.3 volts between them.

- The voltage in the middle is a simple ratio.

- When the plate is dry, R rain is huge, so the ratio is nearly one, and the output is almost 3.3 volts.

- As it gets wetter, R rain falls, and so does the voltage. More rain, lower voltage.

- So the rain has become a voltage. Now, the chip has to measure it.

## 4 · The ADC: voltage → number → meaning

- Now the chip has to turn this voltage into a number. Inside the E S P thirty two is an analog to digital converter, an A D C.

- Think of it as a ruler with a fixed number of marks. The voltage is measured against the ruler, and rounded to the nearest mark.

- With just three bits, the ruler would have two to the power three, which is eight marks. Far too coarse.

- The E S P thirty two uses twelve bits. Two to the power twelve is 4,096 marks, numbered from zero to 4,095.

- So each step is 3.3 volts divided by 4,095, which is about 0.8 millivolts. Smaller than the width of a hair, in voltage terms.

- The rule is simple: the number equals the voltage, divided by 3.3, times 4,095, then rounded.

- For example, 1.65 volts, exactly halfway, gives 2,048. In binary, that's a one, followed by eleven zeros.

- But real signals are noisy. Each reading jumps around a little, even when the rain is steady.

- So the firmware takes twelve readings, four milliseconds apart, and averages them.

- Why does that help? Random errors point both ways, so they partly cancel out.

- Averaging n readings shrinks the noise by the square root of n. With twelve, the noise becomes about three and a half times smaller.

- Last step: meaning. A dry plate reads about 3,900. A soaked plate, about 600. The firmware maps this range onto a rain intensity, from zero to one.

- Intensity equals 3,900 minus the reading, divided by 3,300, then clipped to stay between zero and one.

- A reading of 1,850 gives 2,050 over 3,300, which is 0.62. Sixty-two percent rain intensity.

- The module also has a digital pin, a simple wet or dry switch. If it says wet, the firmware makes sure the intensity is at least 0.35. A second opinion.

- Water, to resistance, to voltage, to a number, to a meaning. That's the whole analog path.

## 5 · Measuring the river with sound

- Now, the river itself. The flood node hangs above the water, looking straight down, with a waterproof ultrasonic sensor.

- It works like a bat. It shouts a short burst of sound, at forty kilohertz, far too high for us to hear, and then listens for the echo.

- The conversation with the chip is purely digital. The E S P thirty two raises the trigger pin high, for twenty microseconds. That's the command: shout.

- The sensor then raises its echo pin, and holds it high, until the echo comes back. The chip just measures how long the echo pin stayed high.

- The sound went down, and came back up. So the distance is half the trip: d equals v times t, over two.

- But the speed of sound depends on temperature. Warm air carries sound faster. The firmware uses this line: v equals 331.3, plus 0.606 times the temperature, in degrees Celsius.

- The B M E two eighty, which we'll meet in a moment, measures that temperature. At twenty five degrees, sound travels at 346.45 metres per second.

- Suppose the echo pin stays high for 25,000 microseconds. Then d equals 346.45, times 0.025 seconds, over two, which is 4.33 metres.

- Ignore the temperature, use the speed at zero degrees, and you'd get 4.14 metres. Nineteen centimetres wrong, just because of the weather.

- Sometimes an echo bounces off a leaf, or a wave. So the firmware pings five times, sixty milliseconds apart, sorts the results, and keeps the middle one.

- This is the median. One wild reading can't move it, while an average would be dragged ten centimetres away.

- Finally, a calibration line, measured against a real tape, corrects the sensor: distance equals 1.1039 times the raw value, minus 4.9 centimetres. So 433.1 becomes 473.2 centimetres.

- Remember, this is the distance down to the water. When the river rises, this number falls. Below 4.5 metres is a warning. Below 3 metres, danger.

## 6 · I²C: two wires, many devices

- The B M E two eighty is different. It's not a simple sensor. It's a tiny computer, that measures pressure, humidity and temperature, and keeps the results in its own memory, in numbered slots called registers.

- To read it, the chip uses I squared C. Just two wires, shared by everyone on the bus. S D A carries the data. S C L carries the clock: a steady tick that says when to read each bit.

- Both wires are pulled up to 3.3 volts by resistors. A device can pull a wire down to zero, but no one ever pushes it up. So two devices can never fight. The worst that can happen is, both pull low.

- Every device has an address. The B M E two eighty is hex seventy six. The screen is hex three C.

- A conversation begins with a start signal: the data line falls, while the clock is still high. Everyone on the bus wakes up and listens.

- Then the chip sends seven address bits, one per clock tick. Hex seventy six is one, one, one, zero, one, one, zero. Each bit is read when the clock rises.

- An eighth bit gives the direction. Zero means write. One means read.

- Only the device with that address answers. It pulls the data line low, for one tick. That's an acknowledgement: an ACK.

- Next comes a whole byte: the register to start from, hex F 7, where the pressure reading lives. Another ACK. And then a stop signal: data rises, while the clock is high.

- Then it reads the eight bytes stored there, pressure, temperature and humidity, each byte followed by its own acknowledgement.

- At one hundred kilohertz, each bit takes ten microseconds. The whole exchange is over in about a millisecond.

- When the node boots, the firmware even calls every address, from 1 to 127, and lists who answers. That's how it finds the screen.

## 7 · SPI: four wires and a ring

- The LoRa radio needs more speed, so it uses S P I: the serial peripheral interface.

- S P I uses four wires. A clock, S C K. Data out of the chip, M O S I. Data back in, M I S O. And chip select, which picks who we're talking to.

- To begin, chip select is pulled low. Now, the radio is listening.

- Here's the beautiful part. Inside both chips is an eight bit shift register, and the two are wired into a ring.

- On each clock tick, one bit leaves the E S P thirty two and enters the radio, and at the same moment, one bit leaves the radio, and comes back.

- After eight ticks, the two bytes have completely swapped places. Sending and receiving happen together. This is called full duplex.

- Let's do a real example. To tune the radio to 433 megahertz, the firmware writes a number called F R F.

- The radio counts frequency in tiny steps: its 32 megahertz crystal, divided by two to the nineteen. About 61 hertz each.

- So 433 megahertz is 7,094,272 steps. In hex: six C, four zero, zero zero.

- Each S P I write is two bytes: the register's address, with its top bit set to one, to mean write, then the value. Register six becomes hex eighty six, followed by six C.

- No addresses on the bus. No acknowledgements. Just a clock, running at millions of bits per second. Simple, and fast.

- So: two wires, addresses and acknowledgements, for the slow sensors. Four wires, a chip select, and full duplex speed, for the radio.

## 8 · The loop, the five numbers, and what comes next

- Let's step back. Every few seconds, the flood node runs this loop.

- It reads the weather sensor over I squared C, pings the river five times, samples the rain plate twelve times, and even checks its own battery, through another voltage divider. Then it does some maths, and sends the result by radio.

- The result is a handful of numbers: distance to the water, rain intensity, pressure, humidity, and temperature. Five numbers that describe this river, right now.

- But a number alone is not a warning. Is 4.73 metres dangerous? That depends on what's normal, for this river.

- In part two, we'll see how the node learns what normal looks like, using the mean, the standard deviation, and the z-score, and how it turns surprise into a single risk score.
