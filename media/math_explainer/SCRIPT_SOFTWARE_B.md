# Disaster Sentinel — Software_b narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · the JSON arrives at door 5000, and turns into the dashboard on the laptop

- At the end of part A, a small piece of J S O N knocked on door five thousand of the Jetson. This part is about what happens next, and how it becomes this: a live dashboard in your browser.

- On our architecture map, this part covers the bright pieces: the web server and its A P I, the A I that runs on every packet, the browser on the laptop, and the alarms.

## 2 · what a web server is: Flask routes, pages vs API, GET vs POST, the API list, status codes

- A web server is just a program that waits for requests, and answers them. Ours is written with Flask, a small Python library. Each route connects an address to a Python function: ask for slash A P I slash state, and this function runs and replies.

- Our server has two kinds of routes. Pages return H T M L, the things you look at. The A P I returns J S O N, data meant for programs, including the dashboard's own code.

- Requests also carry a verb. GET means read: give me something, change nothing. POST means change: here's a new packet, or, turn the siren on.

- That's the whole A P I. There are four GET routes that the dashboard reads, and four POST routes: new packets, the alarms, drills, and the S O S message.

- Every answer starts with a status code. Two hundred means O K. Four hundred: the J S O N had no node name. Four oh four: that node doesn't exist.

## 3 · inside POST /api/telemetry: heartbeat, sensor mapping, the 10-reading window, normalising,
random forest verdict, GRU forecast, hard limits, alarms, history

- When the packet arrives at slash A P I slash telemetry, seven things happen in a few milliseconds. First, a heartbeat: the server notes the time. If a node goes quiet for more than fifteen seconds, the dashboard marks it disconnected.

- Second, the anonymous fields get real names. For the landslide node, l one raw becomes the slope angle, and l two raw becomes the soil saturation.

- Third, the reading joins a rolling window: the most recent readings, like a short memory. When a new one arrives, the oldest falls off the end. The G R U from part five looks at the last ten.

- Before the A I sees them, the numbers are scaled to between zero and one, using the smallest and largest values from training. Then two models run: the random forest gives a verdict for right now, and the G R U forecasts the next fifty minutes.

- Sixth, a safety net. Models can be wrong, so the server also keeps hard limits. For the landslide node, a slope past thirty degrees is at least a warning, and past forty-five, hazardous, no matter what the model says.

- And finally: if any node is hazardous, the buzzer and strobe switch on, and the reading is added to the history that the charts draw.

## 4 · the browser side: HTML/CSS/JS, one shared template, polling /api/state every 2.5 s, the libraries

- When the browser asks for a page, it receives three kinds of code. H T M L, the structure: headings, boxes, buttons. C S S, the look: colours, spacing, fonts. And JavaScript, the behaviour: the part that keeps the page alive.

- All the pages share one template, base dot H T M L, with the menu, the top bar, the red alarm banner and the polling code. Each page fills in only its own middle part, so the dashboard feels like one app.

- Here's the heartbeat of the dashboard. Every two and a half seconds, the page quietly asks the server for the current state, gets J S O N back, and updates the numbers, colours and charts, without reloading the page.

- This is called polling. So a packet that arrives between two checks waits at most two and a half seconds before it appears. For landslides and floods, that's plenty fast, and polling is very simple and robust.

- And we didn't draw every chart by hand. The pages use free, open-source libraries: Chart dot J S for the graphs, Leaflet and Map Libre for the maps, and Tailwind for the layout.

## 5 · a tour of the real dashboard (screenshots taken from web/server.py running a drill)

- Let's tour the real dashboard. I ran the server on a laptop, with drill data. The overview page answers one question first: is anything wrong? Four numbers at the top, then one row per station: the reading now, its warning and critical limits, and where the forecast says it's heading.

- Now the same page during a wildfire drill. A red banner runs across the top, the fire station turns critical, and the hub has switched on the siren and strobe by itself.

## 6 · alarms: button → POST → Flask → GPIO → transistor/relay; manual override; one owner per pin;
SMS through the SIM800L with AT commands

- Let's follow one click. You press turn on siren in the dashboard. The page sends a POST request to the server. Flask runs a function, which sets pin twelve on the Jetson's header to three point three volts.

- But a header pin can only supply a tiny current, so it doesn't power the buzzer directly. It switches a transistor, which switches the buzzer. The strobe light works the same way, through a relay.

- The server switches the alarms automatically when any node becomes hazardous. But if a person turned the siren on by hand, the automation is not allowed to switch it off. People get the last word.

- A neat detail: the radio listener also wants to sound the alarm. But if two programs grab the same pin, Linux says device busy. So only the web server owns the pins, and the listener simply asks it, with the same kind of web request.

- And the text messages. The Jetson talks to a GSM module with a real SIM card, through a serial port, using A T commands, plain text instructions from the age of modems. A T plus C M G F equals one: text mode please. Then the phone number, the message, and the byte twenty-six, control Z, which means send.

- This needs only the mobile network, not the internet. The listener sends it automatically for red-level risk. The S O S button in the dashboard currently prepares the same message as a drill.

## 7 · try it yourself: find the IP, SSH in, start both programs, open the dashboard, poke the API with curl, run a drill

- Let's put it all together, as if you were setting it up. Step one, on the Jetson itself, just once: ask for its I P address. Here it's one nine two dot one six eight dot one dot fifty.

- Step two, from the laptop: log in with S S H, go into the project folder, and start the two programs, the radio listener in the background, then the web server.

- One practical tip: if the S S H connection drops, programs started from it can stop too. A tool called tmux keeps them running on the Jetson, even after the laptop disconnects.

- Step three, open the dashboard: either straight to the Jetson's address, on the same Wi-Fi, or through the S S H tunnel we built in part A.

- Step four, the fun one: the A P I is just text, so you can talk to it yourself with a command called curl. Start a fire drill with a POST, then read the state with a GET, and watch the dashboard turn red at the same moment.

## 8 · built to keep running: drills, the 15-second disconnect rule, port fallback, debug off, bounded memory

- A warning system must work on its worst day, so a few design choices keep it dependable. First, drills: five scenarios can be played at any time, so the team can rehearse a flood, a landslide, a fire or smog and check that every alarm fires, without waiting for a real disaster.

- Second, silence is never treated as safety. If a station hasn't been heard for fifteen seconds, the dashboard says disconnected, instead of showing its last happy reading.

- And a few quieter safeguards: if door five thousand is already taken, the server picks another one. Flask's debug mode stays off, because on a shared network it would let a stranger run code.

- And every list has a size limit, so the hub can run for weeks without filling its memory.

## 9 · the whole journey from a sensor to a screen, and the series end card

- So here is the whole journey. Physics becomes a score on the node. Twenty-nine bytes cross the hills. S P I and Python decode them on the Jetson. The listener stores and checks them, then posts them as J S O N. Flask and the A I judge them. Every two and a half seconds, your browser asks, and the dashboard updates. And through it all, S S H keeps the laptop in control.

- From the ground moving, to a red banner on a screen in the relief centre: a few seconds, with no internet at all.
