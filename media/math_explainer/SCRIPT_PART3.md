# Disaster Sentinel — Part3 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · the problem: 29 bytes, five kilometres, fifty milliwatts

- At the end of part two, the flood node had built a 29-byte priority packet.

- Now it has to reach the hub, five kilometres away, across a valley. No mobile network. No internet. No cables.

- Just a radio, sending fifty milliwatts. About the power of one small LED.

- How can so little power travel so far? We need three ideas: how radio waves fade, how LoRa hears signals weaker than the noise, and how the hub checks every byte.

## 2 · a radio wave at 433 MHz, its wavelength, the antenna, and decibels

- A radio sends a wave of electric and magnetic fields, rippling outward at the speed of light.

- Our radio wiggles 433 million times a second. That's its frequency: 433 megahertz.

- Light travels three hundred million metres a second, so one wiggle stretches over about 69 centimetres. That's the wavelength, lambda.

- That's why the little spring on the radio module matters: it's an antenna tuned for this wave, about a quarter of a wavelength long.

- Radio power spans enormous ranges, so engineers measure it in decibels: ten times the logarithm of the power, compared with one milliwatt.

- One milliwatt is zero dBm. Ten milliwatts is ten. Our radio's fifty milliwatts is 17 dBm. Every 3 dB doubles the power, and every 10 multiplies it by ten.

- Negative numbers mean less than a milliwatt. In a moment, we'll find the signal arrives at about minus 82 dBm: six picowatts. About eight billion times weaker than what was sent.

## 3 · inverse-square spreading in 3D, free-space path loss, and the link budget

- Imagine the radio's power spreading out as a growing sphere. All fifty milliwatts are smeared over the sphere's surface.

- A sphere's surface is four pi r squared. Take one square of that surface, like the face of an antenna.

- Double the distance, and the same power covers four times the area. Only a quarter lands on each square.

- In decibels, a quarter is minus 6. So every time the distance doubles, the signal drops by 6 dB.

- Add in how an antenna catches energy at this wavelength, and you get the free-space path loss formula.

- At five kilometres and 433 megahertz: twenty log of five, plus twenty log of 433, plus 32.44. About 99 dB.

- So 17 dBm goes in, 99 dB is lost on the way, and about minus 82 dBm arrives.

- The radio can still decode signals down to minus 123 dBm. That leaves a 41 dB margin: the signal could be more than ten thousand times weaker, and still be heard. Hills, trees and rain eat into that margin. That's why it has to be big.

- But look at the noise floor: the random hiss every receiver hears in a 125 kilohertz channel, about minus 117. Minus 123 is below the noise. How can a radio hear something quieter than its own hiss? That's the trick of LoRa.

## 4 · chirps: a 3D helix, its spectrogram, symbols as start offsets, SF7 timing

- A normal radio sends a steady tone. LoRa does something stranger: it sends chirps. Each chirp is a tone that sweeps steadily, from the bottom of the channel to the top.

- Here's a chirp in three dimensions. Time runs along the axis, and the signal spins around it. At first it spins one way, slows to a stop in the middle, then spins faster and faster the other way.

- Seen from the side, it's a wave whose pitch keeps changing.

- Engineers draw it as frequency against time: a straight, rising line, across the 125 kilohertz channel.

- To carry data, LoRa starts the chirp somewhere else. When it hits the top, it wraps around to the bottom, and keeps rising.

- With spreading factor seven, there are two to the seven: 128 possible starting points. So each chirp carries seven bits.

- And each chirp lasts two to the seven, over 125,000: 1.024 milliseconds.

- Higher spreading factors use longer chirps. Each step up doubles the time, and lets the radio dig deeper below the noise. The project uses S F 7, the fastest.

## 5 · hearing below the noise: dechirp, FFT, and 21 dB of processing gain (real simulation)

- At the hub, the chirp arrives buried in noise. Here's the clean chirp, and here's what the radio actually receives. The noise is more than five times stronger than the signal.

- The trick: multiply by a falling chirp, its exact mirror image. Every rising sweep cancels, and what's left is a pure, steady tone, whose pitch is exactly where the chirp started.

- Now a Fourier transform, the F F T, sorts the tone into 128 frequency bins. Without noise, there's a single spike, at bin 89.

- Now with the real noise added. The noise spreads evenly over all 128 bins, while the chirp's energy piles into just one.

- Gathering everything into one bin out of 128 is a gain of ten log 128: 21 decibels. Minus 7.5 dB goes in, about plus 13.5 comes out. The peak stands clear.

- That's how LoRa hears below the noise. It doesn't shout louder. It spreads the signal out, in a known pattern, and then gathers it all back.

## 6 · the packet on air: preamble, sync word 0xF3, start marker, coded data; airtime and data rate

- Here's the whole packet, as it leaves the antenna. First, eight identical chirps: the preamble. They wake the receiver up, and let it lock onto the timing.

- Then two chirps that spell the sync word, hex F 3. It's this network's private signature: a LoRa radio set to a different sync word simply ignores us.

- Two and a quarter falling chirps mark the start of the data.

- Then the data: a small header with the length, and our 29 bytes. Every four bits get one extra check bit, that's coding rate four fifths, and the radio adds its own checksum on top.

- Counting it up: the preamble is 12.25 chirps. The data needs 53 chirps. 65 and a quarter chirps, at 1.024 milliseconds each: about 67 milliseconds on air.

- That's a data rate of seven bits, times 125,000 over 128, times four fifths: about 5.5 kilobits per second. Slower than a 1990s dial-up modem. On purpose: slow and steady is what crosses mountains.

- Sending every 3.5 seconds, the radio is on air less than two percent of the time. Even in priority mode, every 1.5 seconds, it's about four and a half percent.

## 7 · CRC-16: dividing with XOR, a worked example, and our packet's real checksum

- Radio noise can flip a bit. Flip one bit of the water score, and 94 becomes 92. The hub would never know.

- So the node adds a checksum, the C R C. Treat the whole packet as one long binary number, divide it by a fixed number, and send the remainder along with it.

- The division is special. Instead of subtracting, it uses X O R: two bits that match give zero, two that differ give one. No borrowing, and no carrying.

- Here's a small example: divide this message by one zero one one. Add three zeros, then slide the divisor along: wherever the leading bit is one, X O R it in.

- What's left at the end is the remainder: one zero zero. That's the checksum.

- The flood node does exactly this, with a 17-bit divisor, hex one, one, zero, two, one, starting from hex F F F F. For our packet, the remainder is hex 65 B 7. It rides in the last bytes, just before the end marker.

- At the hub, the Jetson repeats the division on the bytes it received. If one bit flipped, 94 to 92, the remainder becomes hex 25 D E. It doesn't match. The packet is rejected.

- A 16-bit CRC catches every single-bit error, and every burst of errors up to 16 bits long. Random garbage slips through only about once in 65,536 tries. And the radio checks its own CRC as well. Two locks on the same door.

## 8 · the hub receives, unpacks and checks the packet; recap and bridge to Part 4

- At the hub, the Jetson has an identical SX1278 radio on its own S P I bus, sitting in continuous receive mode.

- When a full packet has arrived and its radio checksum passes, the chip flags Rx Done, and the Jetson reads the 29 bytes out over S P I.

- Python unpacks them with exactly the same layout the E S P thirty two used, byte by byte, checks the CRC, and the reading is safely home.

- So: fifty milliwatts, 99 decibels of loss, chirps that carry seven bits each, a 21 decibel trick to hear below the noise, 67 milliseconds on air, and a checksum that proves every byte arrived intact.

- The hub now holds fresh numbers from every node. In part four, we'll see how a Random Forest, hundreds of simple yes or no questions, turns them into a verdict.
