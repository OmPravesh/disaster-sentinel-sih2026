# Disaster Sentinel — Real data · Part 1 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · cold open: the satellite that went quiet, the fires it saw, and the series roadmap

- On the second of November, 2026, a satellite called Suomi N P P went quiet.

- For fifteen years, it had circled the Earth eight hundred and twenty-four kilometres up, fourteen times a day.

- Twice a day, it passed over Uttarakhand, a mountain state in the north of India, looking for one thing in particular: fire.

- Between 2012 and 2025, it flagged nearly a hundred and seventy-four thousand fire detections here: places where something was burning.

- Every one of them is in the data that trained this project's fire model.

- Its work is done. In December 2026, engineers began lowering its orbit, so that it will fall back into the atmosphere over the empty South Pacific.

- So how can a satellite, eight hundred kilometres away, spot a fire far smaller than one of its own pixels?

- This series follows the real data behind our models: where it comes from, what's in it, how we cleaned it, and how well our models learned from it, the good and the bad.

- And to understand the satellite, we have to start more than three hundred years ago, with a cannon on top of a mountain.

## 2 · Newton's cannonball: an orbit is falling forever; v = √(GM/r) and 101 minutes a lap; Sputnik

- More than three hundred years ago, Isaac Newton imagined a cannon on top of an impossibly tall mountain, firing a ball sideways.

- Fire it gently, and the ball curves down and lands nearby. Fire it faster, and it lands farther away.

- But the Earth is round. So the faster the ball goes, the more the ground curves away beneath it.

- At just the right speed, the ground curves away exactly as fast as the ball falls. It never lands. It's in orbit.

- So an orbit isn't floating. It's falling, forever, while moving sideways fast enough to keep missing the Earth.

- How fast is just right? Gravity's pull must be exactly the force needed to bend the path into a circle.

- Cancel the m on both sides, and solve for the speed: v is the square root of G M over r.

- For Suomi N P P, r is the Earth's radius, six thousand three hundred and seventy-one kilometres, plus its height, eight hundred and twenty-four.

- For the Earth, G M is three hundred and ninety-eight thousand six hundred. So v is 7.44 kilometres a second, twenty-two times the speed of sound.

- One lap is the distance around, two pi r, divided by that speed: about a hundred and one minutes. That's fourteen laps every day.

- Newton's idea became real in October 1957, when the Soviet Union launched Sputnik one: a polished metal ball, fifty-eight centimetres across, with four long antennas.

- It circled the Earth every ninety-six minutes, beeping a radio signal that anyone with a receiver could hear.

- It couldn't see anything. But it proved a machine could stay up there.

## 3 · the first eyes: TIROS-1's TV cameras, light as a wave, Landsat's four bands, VIIRS's 22

- Sputnik couldn't see. The first satellite with eyes came three years later.

- On the first of April, 1960, NASA launched TIROS one, the first weather satellite.

- It carried two small television cameras. In seventy-eight days, it sent back about twenty-three thousand pictures, mostly of clouds.

- For the first time, forecasters could see whole storm systems from above.

- But a camera sees only what our eyes see: visible light. And visible light is a tiny slice of something much bigger.

- Light is a wave. Its colour is set by its wavelength: violet is about 0.4 micrometres, red about 0.7. A micrometre is a thousandth of a millimetre.

- Beyond red, there's infrared: waves too long for our eyes. And every warm object gives it off.

- In 1972, Landsat one took the next step. Instead of a camera, it carried a scanner that saw the ground in four bands at once: green, red, and two of near infrared.

- Each band is like a separate camera, tuned to one range of wavelengths. Different things shine in different bands: healthy plants, for example, reflect near infrared strongly.

- Our satellite's main instrument, VIIRS, has twenty-two bands, from violet to deep infrared.

- For fire, two matter most: one around four micrometres, in the middle infrared, and one around eleven, in the thermal infrared.

- Why those two? The answer is in how hot things glow.

## 4 · everything glows: Planck's law, Wien's law, and why fire shouts at 4 µm but not at 11 µm

- Here's a strange fact: everything glows. You glow. The ground glows. Even ice glows. You just can't see it, because the glow is infrared.

- In 1900, the German physicist Max Planck found the formula for that glow: how brightly a perfect glowing object shines at each wavelength, depending only on its temperature.

- Here it is for the ground on a warm day: 300 kelvin, about twenty-seven degrees Celsius. Its glow peaks near ten micrometres, in the thermal infrared.

- Notice the scale on the left: each step up is ten times brighter. The visible colours are only this sliver.

- Now a forest fire: around a thousand kelvin, about seven hundred degrees Celsius. Its whole curve is far higher, and its peak moves left, to about three micrometres.

- This shift is Wien's law: the peak wavelength is 2,898 divided by the temperature.

- Now compare them at four micrometres. There, the fire is about four and a half thousand times brighter than the ground.

- At eleven micrometres, it's only about twenty-nine times brighter.

- That's the fingerprint of fire. Hot things blaze at four micrometres, while the warm ground glows mostly at eleven.

## 5 · the pixel problem: a 375 m pixel, Matson & Dozier's sub-pixel blend, 350 K at 4 µm vs 302 K at 11 µm

- But there's a problem. From 824 kilometres up, VIIRS doesn't see trees or flames. It sees the ground as a grid of squares called pixels, each 375 metres across.

- One pixel covers fourteen hectares, about twenty football pitches. A fire burning inside it is usually far smaller than that.

- In 1981, two scientists, Michael Matson and Jeff Dozier, worked out how to find fires smaller than a pixel. Here's their idea.

- The pixel's brightness is a blend: the fire's share of the pixel, p, times the fire's glow, plus the rest, one minus p, times the ground's glow.

- Say the fire covers just one thousandth of the pixel: about a hundred and forty square metres, the floor of a small house.

- At eleven micrometres, the blend looks like a pixel at 302 kelvin: just two degrees warmer than its neighbours. Easy to miss.

- But at four micrometres, the fire's glow is so strong that the same pixel looks like 350 kelvin: fifty degrees warmer!

- So the rule is simple: if a pixel is much hotter at four micrometres than at eleven, and hotter than its neighbours, it's probably a fire.

- VIIRS uses the same trick, just sharper. Its 375-metre fire product finds about three times more fire pixels by day, and twenty-five times more at night, than the older 750-metre one.

## 6 · one real FIRMS row: place, time, confidence, fire radiative power; saturation; what our downloader kept

- When VIIRS flags a fire pixel, NASA's FIRMS system, short for Fire Information for Resource Management System, adds it to a table, usually within three hours.

- Here's a real row from our data: the fourteenth of May, 2024, at 8:34 universal time, just after two in the afternoon in India, at latitude 30.1, longitude 78.7.

- Its confidence is h, for high. And the last column is F R P, the fire radiative power: how much heat the fire is sending out as light. This one: 115 megawatts.

- That's the strongest fire of 2024 in our data. A typical detection radiates just 2.4 megawatts, and only one in a hundred passes 24.

- There's a limit, though: the four-micrometre band saturates at 367 kelvin. Any pixel hotter than that reads the same, so for big fires the algorithm leans on other bands.

- Our downloader fetched one archive file per year, for all of India, from 2012 to 2025, then kept only vegetation fires inside Uttarakhand, with nominal or high confidence.

- The result: a hundred and seventy-three thousand, nine hundred and fifty-four rows. Each one is a place and a moment when this satellite saw something burning.

## 7 · the sun-synchronous orbit: side-by-side swaths, 1:30 crossings, and the two spikes in our real detection hours

- There's one more clever trick, in the orbit itself. Suomi N P P flies almost over the poles, while the Earth turns underneath it.

- Its view is about three thousand kilometres wide. And each lap, the Earth turns about twenty-five degrees, so the next pass lands further west, right beside the last one.

- Fourteen laps later, it has seen the whole planet in daylight, and the whole planet again, at night.

- And here's the clever part. The orbit is tilted just enough that it slowly turns, about one degree a day, keeping pace with the Earth's yearly trip around the Sun.

- So it always crosses the equator at the same local time: 1:30 in the afternoon going north, and 1:30 at night going south. That's called a sun-synchronous orbit.

- Our real data shows this perfectly. Here are all a hundred and seventy-four thousand detections, sorted by the hour they were seen, in Indian time.

- Two spikes, and nothing in between: around two at night, and around one-thirty in the afternoon.

- That's a real limit: a fire that starts at four in the afternoon and dies down before midnight may never be seen at all. Satellites take snapshots, not videos.

- And notice: more detections at night than by day. At night, no sunlight bounces off the ground at four micrometres, so small fires stand out.

## 8 · the other three sources, honestly: ERA5 reanalysis (via Open-Meteo), CWC river gauges, NASA's news-based landslide catalog

- Fire is the only data in this project that comes straight from a satellite. Our other three sources are different, and it's worth being honest about how.

- Weather, meaning rain, temperature, humidity, wind and soil moisture, comes from E R A five, made by the European weather centre, E C M W F.

- It's called a reanalysis: a modern weather model replayed over the past, constantly nudged towards millions of real observations: satellites, weather balloons, ground stations and aircraft.

- The result is a complete, gap-free record: every hour, since 1940, on a grid of squares about thirty kilometres across.

- We get it free, through a service called Open-Meteo, which also blends in a sharper land version, E R A five Land, with squares about nine kilometres across.

- An honest caveat: it's a model's best estimate, not a rain gauge on every hill. A storm smaller than a grid square can be smoothed away.

- River levels come from India's Central Water Commission. Beside the river, a sensor measures the height of the water surface, every fifteen minutes.

- Many such stations send their readings by satellite, or by mobile network. So even here, satellites carry the data, though they don't measure it.

- For this project, we downloaded seven gauges in Uttarakhand, from 2023 to 2026.

- And landslides come from NASA's Global Landslide Catalog. No satellite here at all.

- Since 2007, researchers at NASA have collected landslide reports from newspapers, websites and disaster databases, and placed each one on a map.

- So it only knows about landslides someone wrote about, and only ones triggered by rain. In Uttarakhand, that's a hundred and thirty-one landslides. We'll see in part four what that does to our model.

## 9 · summary: four real sources feeding three models, and what's next

- So that's our data: a satellite that spots fires, a weather model that replays the sky, gauges beside the rivers, and a catalog built from the news.

- Only the first is a satellite picture. But all four are real measurements of real places, and together they feed our three models.

- That's exactly what this project was missing before. In the next part, we'll open these files, put them on a map, and see why real data beats the made-up data this project started with.
