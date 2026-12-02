# Disaster Sentinel — Part2 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · why fixed thresholds fail, and the five-step recipe

- In part one, the flood node turned the world into five numbers: distance to the water, rain, pressure, humidity and temperature.

- Now it has to decide: is something wrong?

- The simplest idea is a fixed rule: warn when the water is closer than 4.5 metres. But rivers are different.

- In this valley, the water normally sits six metres down, so the rule stays silent until it's almost too late. In a deep gorge, it normally sits at four metres, so the same rule would cry wolf, every single day.

- So instead, each node learns what normal looks like, for its own river, and asks one question: how surprising is this reading?

- Here's the recipe, in five steps.

## 2 · learning normal: 48 hours of readings, the bell curve, mean and sigma

- For its first 48 hours, the node only listens. It records every reading, and builds a picture of normal.

- Stack those readings up, and a shape appears: a bell curve. Most readings sit near the middle. Big departures are rare.

- The middle is the mean, mu: add all the readings, and divide by how many there are. Here, 520 centimetres.

- The spread is the standard deviation, sigma. Roughly, the typical distance of a reading from the mean. Here, 30 centimetres.

- For a bell curve, about 68 percent of readings fall within one sigma of the mean, 95 percent within two, and 99.7 percent within three.

- So sigma becomes a ruler for surprise. Two sigmas away happens about one time in twenty. Three sigmas, about three times in a thousand.

## 3 · Welford's online algorithm: mean and sigma with three numbers of memory

- But there's a problem. In 48 hours, at one reading every 3.5 seconds, that's almost 50,000 readings, for each of five channels.

- Stored as numbers, that's about 960 kilobytes. The E S P thirty two has only 520 kilobytes of memory, for everything.

- The trick is Welford's algorithm. Instead of keeping every reading, it keeps just three numbers: how many readings so far, the running mean, and a running sum of squared differences, called M two.

- When a new reading x arrives: first, count it. Then, nudge the mean toward x, by the difference, divided by n.

- Then update M two, using the difference before, and after, the nudge.

- Let's try it with three readings: 520, 530, and 510.

- At the end, the variance is M two over n minus one: 200 over 2, which is 100. And sigma is the square root: 10. Exactly what we'd get by storing every reading, but using only three numbers of memory.

- The node keeps these for every channel, and also for how fast each one changes. We'll need that in a moment.

## 4 · the z-score: level, rate of change, and rain, on one unitless ruler

- Now the learning is done. A new reading arrives: 473.2 centimetres.

- How surprising is it? Measure its distance from the mean, in sigmas. That's the z-score.

- 473.2 minus 520 is minus 46.8. Ignore the sign: the firmware takes the absolute value, because surprise in either direction counts. Divide by 30: z equals 1.56.

- One and a half sigmas. Unusual, but not alarming. Readings like that happen about one time in eight.

- But the node watches more than the level. It also watches how fast the water is moving. Normally, the distance changes by about zero, give or take 0.9 centimetres a minute. Right now, it's shrinking by 3 centimetres a minute.

- That's 3.3 sigmas: something that happens less than one time in a thousand.

- And the rain sensor? Normal intensity is 0.08, give or take 0.12. Today it reads 0.62. That's 4.5 sigmas away.

- Notice what happened. Centimetres, centimetres per minute, and rain intensity all became the same kind of number. Z-scores have no units, and that's what lets us compare them.

## 5 · from z to a 0–1 score: hard switch vs the sigmoid, then the layer scores

- Next, the node needs a score between zero and one. The obvious way is a hard switch: zero below two sigmas, one above.

- But hard switches are jumpy. A reading that wobbles around two, 1.99, 2.01, 1.98, would flick the alarm on and off, again and again.

- So the firmware uses a smooth switch: the sigmoid. One, over one plus e to the minus k, times z minus two.

- At z equals two, it gives exactly one half. Far below, it fades to zero. Far above, it rises to one.

- The number k sets how steep the switch is. The firmware uses k equals 2.

- Now feed in our z-scores. The level: 1.56 gives 0.29. The rate: 3.33 gives 0.94. The rain: 4.5 gives 0.99.

- For the water layer, the node keeps the larger of the two, level or rate. So layer one scores 0.94. The river isn't high yet, but it's rising fast.

- The rain layer is simply its own score, 0.99. The weather layer does the same as the water layer, with pressure and humidity. Pressure has dropped three sigmas, which gives 0.88.

## 6 · three layer scores as a point in a cube; the weighted vote as a plane

- Now we have three layer scores: water, 0.94, rain, 0.99, and weather, 0.88. Think of them as a point in a cube, one axis per layer.

- The node combines them with a weighted vote: half for the water, which is the most direct evidence, thirty percent for the rain, and twenty percent for the weather.

- Every point with the same score lies on a flat plane, tilted through the cube. The alarm line, S equals 0.7, is one such plane.

- Our point: 0.5 times 0.94, plus 0.3 times 0.99, plus 0.2 times 0.88, which is 0.94. Well past the plane.

- Now imagine a false alarm: someone splashes the rain sensor. Rain jumps to 0.99, but the river and the weather are calm. The score is only 0.35. Below the plane. No alarm.

- That's the point of three layers. Even a perfect score from one sensor alone, can't reach the line. The layers have to agree.

- The firmware also counts how many layers are above one half. All three, with a score above 0.75, is labelled a high-confidence event.

## 7 · decide and send: the priority packet, faster reports, and why the maths beats a fixed rule

- Last step: decide. If the combined score reaches 0.7, the packet becomes a priority packet. Its first byte changes from hex double A, to hex double F.

- The scores travel as whole numbers from 0 to 100: 94, 99, 88, and 94 combined. The raw readings ride along too, so the hub can do its own maths later.

- At the end comes a checksum, so the hub can tell if anything was garbled on the way. We'll open that up in part three.

- And the node speeds up. Instead of every 3.5 seconds, it now reports every 1.5 seconds.

- Notice: the river is still 4.7 metres down, above the fixed warning line. A simple threshold would say everything's fine. But the maths has already noticed: the river is rising fast, it's pouring, and the pressure is falling.

- At three centimetres a minute, the fixed rule would only fire in about eight minutes. That's eight minutes of extra warning.

- The other nodes share the same final step, a weighted vote with an alarm line at 0.7, using layers that suit their sensors: flame, smoke and heat in the forest; tilt and soil moisture on the slopes.

- In part three, these 29 bytes leave the node. How do they cross kilometres of mountains, on just fifty milliwatts of radio power?
