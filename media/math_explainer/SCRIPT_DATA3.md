# Disaster Sentinel — Real data · Part 3 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · cold open: Richardson's 1922 hand forecast, its absurd 145 hPa answer, and
Peter Lynch's finding that unbalanced starting data, not the method, was to blame.
Sources: Lynch, The Emergence of Numerical Weather Prediction (2006); maths.ucd.ie/~plynch; Met Office history pages

- In 1916, in the middle of the First World War, an English scientist named Lewis Fry Richardson refused to fight.

- He was a Quaker, so instead he drove an ambulance in France, carrying wounded soldiers back from the front.

- Between trips, he worked on a wild idea: could you predict the weather with arithmetic?

- Measure the air today, apply the laws of physics, and calculate what it will do next.

- He tested it on one real day: the twentieth of May, 1910, when unusually detailed measurements of the air over Europe had been made.

- Working by hand, it took him about six weeks to forecast just six hours ahead.

- And the answer was absurd: the air pressure would rise by a hundred and forty-five hectopascals in six hours.

- That's more than the gap between normal air and the strongest typhoon ever measured. In reality, the pressure barely moved.

- For decades, it looked as if the method itself had failed. Then the meteorologist Peter Lynch rebuilt the whole calculation.

- The method was sound. The trouble was the starting data: small errors that knocked it out of balance.

- Smooth the starting data first, and the same calculation gives a change of less than one hectopascal: just what the barometers showed.

- The lesson still holds: a good model fed messy data gives nonsense. So before training anything, we cleaned our data.

## 2 · where the river data comes from, the 5,000-row download trap, and a gallery of
real faults in the raw feed (every snippet is a real stretch of readings from realdata.json)

- Our river data comes from seven Central Water Commission gauges in Uttarakhand, published on the India-WRIS website.

- Each one reports every fifteen minutes through the monsoon months. From 2023 to 2026, that's nearly two hundred and seventy-seven thousand rows.

- Downloading had its first trap: the website sends at most five thousand rows per request, and quietly drops the rest.

- So whenever a reply came back exactly full, we split the request in two and asked again, until every reply had room.

- Then we plotted the readings themselves. A river ninety-nine thousand metres high. A river at exactly zero.

- A reading of thirteen point eight in a river two thousand metres up: very likely the battery's voltage. Days logged only in whole metres.

- A sensor stuck on one number for a day. Levels leaping two hundred metres. And a river that rises and falls on a dam's timetable.

- None of these is a real river. Each one needs its own rule to catch it, and that's what the rest of this video is about.

## 3 · impossible values (0, 99,999.99, empty rows), then readings that only look like
river levels (a 12 V battery's 13.8, two scales mixed at Marchula) and the rolling-median rule that catches them

- The first rule is easy. A river at zero, or at ninety-nine thousand metres, is the feed's way of saying 'no reading'. So we drop them.

- That catches nineteen readings, plus five and a half thousand rows that arrived with no number at all.

- Harder are readings that look like numbers. Here, one reading of thirteen point eight, in a river two thousand metres up.

- Values between twelve and fourteen and a half turn up a hundred times, at six gauges: the voltage range of a twelve-volt battery.

- How do you catch it? Take the five readings around it. Their average is one thousand seven hundred and eighty-one: one bad value drags it down.

- Their median, the middle value once they're sorted, is two thousand two hundred and twenty-three: the bad value can't move it.

- So the second rule: drop any reading more than twenty metres from the median of the day around it.

- It dropped nine hundred and sixty-two readings, eight hundred and eighty-nine of them at one gauge: Marchula.

- There, the readings kept flipping between two scales two hundred metres apart. The median rule keeps the scale most readings agree on.

## 4 · the other four cleaning rules (whole-metre days, spikes, stuck sensors, jumps),
the 15-minute grid, what the jump rule cost (two real floods), and the whole clean-up as a receipt

- Next come the days logged in whole metres. Here the river reads two thousand two hundred and twenty-four or twenty-five, and nothing in between.

- A real river moves by the centimetre, so if half a day's readings are whole numbers, we drop the whole day.

- That removed fifty thousand readings, including every reading from 2023 at four of the seven gauges.

- Then every reading goes onto a fifteen-minute grid. A missing reading leaves a gap you can see, instead of a line quietly joining the dots.

- Rule four is for spikes. Here the river drops exactly two metres for fifteen minutes, then comes straight back.

- If one step is more than a metre out and straight back, it's a spike. We found six, all at Lambagarh.

- Rule five is for stuck sensors. At Karnaprayag the level froze for a whole day, three times that autumn.

- The same value for more than a day, ninety-six steps in a row, means stuck. That's two hundred and ninety-two steps gone.

- The last rule: a change of more than two metres in fifteen minutes breaks the series at that point.

- It caught thirty-four jumps. Thirty at a dam we set aside anyway, one where Marchula switched scales, and one two-metre step at Lambagarh.

- The other two look like real floods. The river leapt, then stayed high for hours, the way a flood does.

- The rule cut the moment each one began. Without it, we'd have eight hundred and ninety rapid rises to learn from, not eight hundred and seventy-nine.

- Every rule has a price: here, eleven real examples, to keep a fake two-hundred-metre drop out of the data.

- Here's the whole clean-up, rule by rule. Of two hundred and seventy-seven thousand rows, about four in five survived as clean fifteen-minute steps.

## 5 · gauges that don't fit (a dam, an hourly gauge with two kinds of numbers, one place
under two codes with different zeros), and which map points lie inside Uttarakhand (even-odd ray casting)

- Clean readings still weren't enough. Two of the seven gauges didn't fit the model at all.

- Koteshwar sits at a dam. Its river rises and falls by five metres a day, on the dam's timetable, not the rain's.

- A model learning how rain moves rivers would only learn a timetable, so nearly forty-nine thousand clean steps were set aside.

- Ukhimath reports only once an hour, and in two kinds of numbers: around three, and around a thousand.

- The model needs fifteen readings in a row, fifteen minutes apart. Ukhimath never gives one, so it adds no windows at all.

- Marchula appears twice, under two codes thirty-three metres apart. For a while their readings sat two hundred metres apart: different zeros.

- So the model is never shown a raw height, only how far the river moved in the last two and a half hours.

- Fires and landslides arrive as points, each with a latitude and a longitude. Which ones are in Uttarakhand?

- A box around the state is a quick first cut, but the border isn't a box: nine landslides in this box are not in Uttarakhand.

- To test a point, draw a line from it, due east, and count how many times it crosses the border.

- An odd number means inside; an even number means outside, because every way in is matched by a way out.

- That kept a hundred and thirty-one of India's nine hundred and thirty-four landslides, and a hundred and seventy-four thousand fire detections.

## 6 · from a clean record to training examples: windows of 10 + 5 steps, levels measured
from "now", rain from the last finished hour only, a common 0-to-1 scale, and 155,992 overlapping windows

- To learn, the model reads short slices of the river's record, called windows.

- Each window holds two and a half hours of readings, plus the next seventy-five minutes: the answer it must learn to give.

- Every level is measured from the latest reading, called now, so the model sees changes, never heights.

- Rain comes as two numbers for every step: the rain in the last finished hour, and the rain over the last twenty-four hours.

- An hour's rain is only known once the hour ends, so each step uses the last finished hour: no peeking at the future.

- Then all three are put on one common scale, from zero to one, so metres and millimetres speak at the same volume.

- Slide the window on by fifteen minutes, and there's the next example.

- Across five gauges and four seasons, that made a hundred and fifty-six thousand windows.

- Two neighbouring windows share fourteen of their fifteen steps, which will matter when we test the model.

## 7 · the rare-event problem: 879 rapid rises in 155,992 windows, the 99.4 % "always no"
trap, and the three ways training was tilted toward the rare windows (numbers replayed from the seeded trainer)

- Here's a catch. Of a hundred and fifty-six thousand windows, just eight hundred and seventy-nine hold a rapid rise: about one in a hundred and eighty.

- A lazy model that always answers 'no rise' would be right ninety-nine point four percent of the time, and would never warn anyone.

- So training was tilted toward the rare windows, in three ways.

- First, it kept every window where the river moved at least ten centimetres, but only a random quarter of the calm ones.

- Second, each calm window kept counts four times when it learns levels, so the model doesn't start expecting movement that isn't there.

- Third, when it learns to raise the alarm, each rapid rise counts almost nine times as much.

- Now, ignoring the floods no longer pays.

## 8 · preparing the fire and landslide rows: UTC → IST (more than half of all detections
sit on the night pass), half-degree forest squares, one row per square per day; landslides on quarter-degree squares,
a month of rain behind every row, and no "no" day within three days of a catalogued landslide

- Fires first. Here is when the satellite saw them, by Indian time: two passes a day, around half past one at night and half past one in the afternoon.

- But the satellite stamps its times in universal time, five and a half hours behind India. So one real night-time fire is logged on the day before.

- Without converting the clock, more than half of all detections, ninety-three thousand, would land on the wrong day.

- Next, the map was cut into half-degree squares, about fifty kilometres across.

- We kept the squares six hundred to three and a half thousand metres up that burned at least twenty times: fourteen of them.

- Then one row for every square and every day from February to June, answering one question: did the satellite see fire there that day?

- Landslides use smaller squares, a quarter of a degree across.

- A hundred and thirty-one landslides became a hundred and twenty-five landslide days, since some hit the same square on the same day.

- Every row looks back a whole month, because a hillside remembers weeks of rain, not just today's.

- A day counts as 'no landslide' only if none was catalogued in that square within three days, because catalogue dates can be off.

- That left three thousand and thirty-two rows, a hundred and twenty-five with a landslide: about one in twenty-four.

## 9 · why the test must be the future (overlapping windows leak), the time splits of all
three models (flood: choose epochs on 2025, refit 2023-2025, test 2026), the recipe so far, and the end card

- One last step before training: deciding what the model must never see while it learns.

- If we shuffled the windows and held back a random few for testing, nearly every test window would have a near-twin the model learned from.

- The model would ace that test by remembering, not understanding: like seeing the answers the night before the exam.

- So the split is by time. The flood model's exam is the 2026 monsoon, which it never sees while learning.

- First it learned from 2023 and 2024, and was checked on 2025 after every pass through the data, to find how long to train: fourteen passes.

- Then it learned again from 2023 to 2025, for fourteen passes, and only then sat the 2026 exam.

- Fires and landslides were split the same way: learn from the earlier years, and test on the later ones.

- That's the whole preparation: toss the impossible, catch the faults, keep what fits, cut windows, weigh the rare, and lock away the future.

- Next time: we train the models, and take an honest look at what they got right, and wrong.
