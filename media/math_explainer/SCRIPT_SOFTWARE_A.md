# Disaster Sentinel — Software_a narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · four nodes, radio waves, the Jetson hub, and a laptop showing the dashboard

- Over the last episodes, we followed the hardware: four nodes that sense the world, and a radio that carries 29 bytes across the hills.

- This episode is about everything that happens after the radio: the software. Every packet lands on one small computer, the hub.

- And from that hub, the results reach your laptop's browser, as a live dashboard, over Wi-Fi.

- In part A: what the Jetson is, how Linux runs our programs, how the laptop talks to it, including S S H, and how radio bytes become data. In part B: the web server, the A P I, and the dashboard itself.

## 2 · the software architecture on one map: field → radio → two processes on the hub → outputs → laptop

- Before the details, here's the whole software system on one map. On the left, the field: four nodes, each running its own C plus plus firmware. They have only one way to talk: LoRa radio.

- In the middle, the hub: a Jetson running Linux. Its radio chip hands every packet, over S P I, to program one, the radio listener. It decodes the bytes, stores them in a small database, and judges the risk.

- Then it passes the packet to program two, the web server, with one H T T P request. The server holds the live state of every station, and runs the A P I, the random forest and G R U, the safety limits, and the alarm pins.

- Two kinds of output leave the hub: text messages, sent by the listener through a G S M module, and the siren and strobe light, switched by the web server.

- And on the right, your laptop, on the same Wi-Fi. It reaches the hub through two doors: S S H, door twenty-two, to control it, and H T T P, door five thousand, to view the dashboard, which asks the server for fresh data every two and a half seconds.

- Why two programs instead of one? Each has a single job. If the web server restarts, the radio listener carries on receiving and storing, so no packet is lost. The rest of this episode walks through this map, piece by piece.

## 3 · what a Jetson is: ESP32 vs Jetson, why compute at the edge, CPU vs GPU intuition

- The nodes run on an E S P thirty two: a tiny chip, perfect for reading sensors forever on a little battery. The hub is different. It's an Nvidia Jetson Orin Nano, a small but complete computer.

- Compare them. Six processor cores instead of two, plus a graphics processor with over a thousand small cores. Eight gigabytes of memory instead of half a megabyte: about sixteen thousand times more. And instead of one program running forever, a full Linux operating system, like a laptop.

- Why such a powerful hub? Because it has many jobs at once: receive radio packets, decode them, run the A I, keep a history, serve the dashboard, and sound the alarm.

- And it does all of this without the internet. In a disaster, the mobile network is often the first thing to fail, so the thinking happens right at the edge, next to the people who need the warning.

- The A I is mostly multiplication. One step of our G R U is like a grid of four thousand small multiply-adds. A processor core works through them one after another. A graphics processor does a thousand at once.

- To be honest, our models are small enough that the server currently runs them on the processor, in a few milliseconds. The graphics processor is spare power, room to grow.

## 4 · Linux on the Jetson: the two programs, processes, devices as files, the 40-pin header

- The Jetson runs Ubuntu Linux. At the bottom is the hardware. Above it, the Linux kernel, which shares out processor time, memory and devices. And on top, our two Python programs.

- The first, the radio listener, receives and decodes packets. The second, the web server, runs the A I and serves the dashboard. Linux runs both at once as separate processes, each with its own number.

- Linux has a lovely idea: hardware looks like files. The radio chip appears as a file called spi-dev zero point zero. The SMS modem is a serial port file. And the buzzer and strobe are pins the program can switch on and off.

- Physically, they all connect to the Jetson's forty-pin header: four S P I pins and two control pins for the radio, two serial pins for the S M S modem, and two output pins for the alarms.

## 5 · networks for beginners: IP addresses, ports, 0.0.0.0 vs 127.0.0.1, TCP handshake, an HTTP request

- First, how do two computers find each other? When the laptop and the Jetson join the same Wi-Fi network, each gets an I P address, like a house number on a street.

- But one computer runs many programs. So each address has numbered doors called ports. On the Jetson, door twenty-two is for remote login, and door five thousand is our dashboard.

- So a web address is really a computer and a door: this one means the Jetson, door five thousand.

- A server also chooses who it listens to. Bound to one two seven point zero point zero point one, it only hears programs on the same computer. Our dashboard is bound to zero point zero point zero point zero, meaning every network, which is why the laptop can reach it.

- When the browser opens that address, the two computers first shake hands, using T C P, the protocol that makes sure nothing gets lost: can we talk? Yes, can you hear me? Yes!

- Then they speak H T T P, the language of the web. The browser sends a request: get me the current state. The server sends back a response: two hundred, O K, and the data.

## 6 · SSH: a remote terminal, agreeing a secret key (Diffie–Hellman toy numbers), logging in,
starting the programs, then two ways to open the dashboard: direct IP, or an SSH tunnel

- The Jetson usually has no screen or keyboard in the field. So we control it from the laptop, using S S H, the secure shell: you type on the laptop, and the commands run on the Jetson.

- The secure part matters. Wi-Fi is shared air: anyone nearby can record what's sent. So before anything else, the two sides agree on a secret key.

- Here's the trick, with small numbers. Two public numbers, twenty-three and five, are known to everyone. Each side picks a secret it never sends: six for the laptop, fifteen for the Jetson. Each raises five to its secret power and keeps the remainder after dividing by twenty-three: eight, and nineteen.

- They swap those results openly. Someone listening sees twenty-three, five, eight and nineteen, but not the secrets.

- Now each side raises the number it received to its own secret. Both land on the same answer, two, without ever sending it. Real S S H uses numbers hundreds of digits long, so working backwards is practically impossible.

- With the key agreed, everything is encrypted. We log in with the Jetson's user name and address, then start the radio listener, the ampersand keeps it running in the background, and start the web server.

- Now, two ways to see the dashboard. The simple way: if both are on the same Wi-Fi, just type the Jetson's address and door five thousand. It works, but the dashboard's traffic isn't encrypted.

- The secure way: an S S H tunnel. This command says: anything sent to door five thousand on my laptop, carry it inside the encrypted S S H connection, and deliver it to door five thousand on the Jetson. Then the browser simply opens localhost, five thousand.

- The dashboard's traffic now rides inside the tunnel, protected all the way. It even works when only door twenty-two is open.

## 7 · the Jetson talks to its SX1278 over SPI: write/read framing, set-up registers, the
433 MHz frequency maths, waiting for RxDone, reading the 29 bytes from the FIFO

- The Jetson talks to its LoRa chip exactly like the nodes did: over S P I, two bytes at a time. To write, it sends a register address with its top bit set to one, then the value.

- To read, it sends the address with the top bit zero, and the chip fills in the second byte with the answer. In Python, that's one line each.

- The most important setting is register one, the mode. Hex eight D, in binary, says: use LoRa, use the low-frequency band for four thirty-three megahertz, and keep listening, forever.

- Then the frequency. The chip's crystal ticks at thirty-two megahertz, and its tuner moves in steps of about sixty-one hertz.

- Four thirty-three megahertz is about seven million and ninety-four thousand steps, written as three bytes: six C, four zero, zero zero.

- A few more registers set the same bandwidth, coding rate and spreading factor the nodes use, and a sync word, hex F three, so the Jetson ignores other LoRa networks nearby. Get any of these wrong, and the Jetson hears nothing.

- Now the receiving loop. Every ten milliseconds, the program checks the DIO0 pin, the chip's doorbell. When it rings, it reads the flag register to confirm a packet arrived, and throws the packet away if the radio's own check failed.

- Then it asks the length, twenty-nine, points at the start of the packet in the chip's memory, and pulls all twenty-nine bytes in one burst. Finally it clears the flags and keeps listening.

## 8 · decoding: struct.unpack('<B4sBfBfBfBBBBHHB'), the CRC check, a Python object → JSON,
the main.py pipeline (store, validate, predict, alert), and the HTTP POST to the web server

- Twenty-nine raw bytes. To the program, they're just numbers. Python's struct module turns them back into meaning, using a short pattern string that mirrors the C structure in the node's firmware.

- Each letter is a size and a type. Less-than means little-endian, lowest byte first, as the E S P thirty two stores them. B is one byte. Four s, four letters. F, a four-byte decimal number. H, a two-byte whole number.

- Laid over the bytes, the pattern cuts them into fields: header, name, type, the three raw readings, the scores, and so on. Out come real values: the S L D two packet from the landslide episode, tilt fourteen degrees, soil eighty percent, pressure one thousand and one.

- For example, the four tilt bytes are read backwards, because of little-endian, and interpreted as a standard floating-point number: fourteen point zero.

- Then the same C R C sum the node computed is recomputed over the first twenty-six bytes. If it matches, the packet is intact.

- The decoded values become a Python object, and then J S O N: plain text, with a name and a value on every line. Any program, in any language, and every web browser, can read it. That's why almost every web A P I speaks J S O N.

- Inside the listener program, every packet runs through five steps. It's stored in a small database file. The layers are checked for agreement. A risk level is worked out. Alarms are raised if needed. And finally the packet is forwarded to the web server.

- To avoid alarm spam, the same hazard won't trigger another S M S for five minutes. And the forwarding is one H T T P request to the web server on the same Jetson: localhost, door five thousand, with the J S O N attached.

## 9 · the path so far, and a bridge to part B

- So far: radio waves become bytes in the chip, S P I carries them into Linux, struct turns them into numbers, J S O N gives them names, the listener stores and checks them, and one H T T P request hands them to the web server. And from the laptop, S S H lets us control it all, securely.

- In part B, we follow that request into the web server: the A P I, the A I running on every packet, and the dashboard that turns it all into something a person can read in a glance.
