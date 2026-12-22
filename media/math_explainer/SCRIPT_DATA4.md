# Disaster Sentinel — Real data · Part 4 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · cold open: the Opana radar on 7 December 1941 (the blip seen, the warning waved off),
the two kinds of warning mistake, the radar origin of the ROC curve, and the roadmap of Part 4.

Sources: NPS, "Opana Mobile Radar Site" and "Remembering Pearl Harbor: Minute by Minute" (contact at 7:02 about 130-137
miles north, the call at 7:06, a flight of B-17s expected from the mainland, the radar still experimental, 183 aircraft
in the first wave, attack from about 7:50); Wikipedia, "Radar warning of Pearl Harbor attack" (132 miles, Tyler's
"Don't worry about it"); Wikipedia, "Receiver operating characteristic", and National Academies (2005): the curve and
its name come from Second World War radar

- On the morning of the seventh of December, 1941, two privates were watching a radar screen on the northern tip of Oahu, in Hawaii.

- At two minutes past seven, a huge blip appeared: a large formation of aircraft, more than two hundred kilometres to the north.

- They phoned it in. But the radar was new, and a flight of American B-17 bombers was due from the mainland that morning.

- So the officer on duty, Lieutenant Kermit Tyler, told them: 'Don't worry about it.'

- Less than an hour later, the first wave of the attack on Pearl Harbor arrived: a hundred and eighty-three aircraft.

- The radar had done its job. What failed was the last step: deciding whether a blip deserves an alarm.

- Every warning system has to make that call. Set the bar low, and noise sets off alarm after alarm, until nobody listens.

- Set it high, and the alarms stop, along with the real one.

- There's no setting with no mistakes, only a trade between false alarms and misses.

- Radar engineers in the Second World War studied exactly this trade.

- The curve that shows it is still named after their receivers: the receiver operating characteristic, or R O C curve.

- Today the same curve scores medical tests and weather warnings, and in this video, our models.

- In this last part: how the models learned, how they did on years they never saw, and an honest list of what works and what doesn't.

## 2 · how the flood GRU learns: one window in, five level changes and a rise chance out,
44,806 weights that start random, guess / measure / nudge, 108 nudges a pass, and the 2025 check that picked 14 passes

- Start with the flood model. It reads one window: two and a half hours of river changes and rain, and passes it through a network called a G R U.

- A G R U reads the ten steps in order, carrying a memory of what it has seen from one step to the next.

- Out come two answers: how far the river will move at each of the next five steps, and the chance it rises half a metre or more.

- Inside, the model is forty-four thousand eight hundred and six numbers, called weights. They start out random, so its first answers are nonsense.

- Learning means: make a guess, and measure how wrong it was.

- Then nudge every weight a tiny step in the direction that makes the error smaller.

- It does that after every five hundred and twelve windows, a hundred and eight times in one pass through the training data.

- After each pass, it's checked on 2025, a year it isn't learning from.

- The error on moving water drops fast, then levels off: the lowest, about twenty centimetres, came after fourteen passes.

- More passes stopped helping, so the final model learned from all of 2023 to 2025, for exactly fourteen.

## 3 · the level forecast against two simple rules ("no change", "trend of the last hour") on
2026, the honest result (at best about 2 % better on moving water, no better over all windows), and the clean rise the
model worried about most: a 1.1 m rise forecast as ~10 cm, but a 12 % rise chance, above 99 windows in 100

- So, did it learn to forecast the river? To judge that, you need something to beat.

- The simplest forecast of all: the river stays exactly where it is. Call it 'no change'.

- A slightly smarter one: the river keeps moving the way it moved over the last hour. Call it 'trend'.

- On the 2026 test, counting only windows where the water was moving, here's the average error at each step ahead.

- The error grows from about ten centimetres, fifteen minutes ahead, to about thirty, seventy-five minutes ahead.

- The model's line sits just under 'no change': at best, about two percent better.

- Over all windows, calm ones included, it doesn't beat 'no change' at all.

- That's disappointing, but not unusual: over the next seventy-five minutes, a river mostly carries on as it was.

- Here's the clean, rapid rise in 2026 that worried the model most. In seventy-five minutes, the river at Lambagarh rose one point one metres.

- The model's level forecast: about ten centimetres. Far too low.

- But its rise chance read twelve percent: higher than ninety-nine windows in a hundred.

- So the level line is weak, but the warning might not be. That's what we test next.

## 4 · the ROC curve built from scratch (a sketch: 16 windows, a sliding threshold, one point per
step), what the diagonal, the perfect corner and the area mean, then the real 2026 curves: trend 0.63, the model 0.86

- The warning is the model's real job. For every window, it gives a score: how likely a rapid rise is.

- Some windows really were followed by a rapid rise; most were not.

- Pick a threshold, and every window scoring above it raises an alarm.

- Now slide it down, one window at a time, and after each step, plot two things:

- the share of real rises that got an alarm, against the share of calm windows that got one by mistake.

- Keep sliding until every window alarms, and the points trace out the R O C curve.

- A coin toss would follow the diagonal. A perfect model would climb straight up the left side, then go across.

- The area under the curve sums it up in one number: one for perfect, a half for a coin toss.

- It's also the chance that a real rise scores higher than a calm window picked at random.

- Now the real test, 2026: a hundred and seventy-five rapid rises among nearly forty-three thousand windows.

- 'Trend' manages zero point six three. The model reaches zero point eight six.

- On the warning, the model really is far better than a simple rule.

## 5 · choosing an alarm threshold on 2026 (alarms raised against rises caught), the
calibration that turns raw scores into chances (fitted on 2026 itself, the honest catch), and how small the chances are

- But a curve doesn't warn anyone. An alarm needs one threshold, and every choice has a price.

- In 2026, a hundred and seventy-five windows held a rapid rise. Here's what each threshold would have done.

- Raise the alarm at a one percent chance: a hundred and five rises caught, and three and a half thousand alarms.

- At five percent: thirty-five caught, and three hundred and sixty-four alarms.

- At twenty percent: thirty-one alarms, and only five rises caught.

- It's the Pearl Harbor trade again, now in real numbers.

- And what do these percentages mean? Training was tilted toward the rare rises, so the raw scores came out far too high.

- A small correction maps each raw score to how often rises really followed.

- It never changes which windows rank highest, so the R O C curve stays the same.

- But that correction was fitted on 2026 itself, so the percentages still need checking on a monsoon the model hasn't seen.

- And they're small numbers. Half of all windows score below one in eight hundred; only one in a thousand scores above sixteen percent.

- So on the dashboard, ten percent is a loud warning, not a quiet one.

## 6 · a common-sense test of the app's flood model: made-up windows (calm / rising / fast-rising
river, no to heavy rain). More rain raises the chance on a calm river but lowers it on a fast-rising one; the training data
never held that combination, and the drill's inputs lie beyond anything it saw

- Now a common-sense test. We fed the app's model made-up windows: a calm river, a rising one, a fast-rising one, with rain from none to heavy.

- With a calm river, more rain raises the chance, as it should: from a tenth of a percent to five and a half.

- But when the river has already risen eighty centimetres, heavy rain makes the model less worried: seven point seven percent falls to one point three.

- Why? Look at the hundred and thirteen thousand windows from the training years.

- Not one had twenty millimetres of rain in an hour on a river that had already risen that far.

- The most rain in any twenty-four hours of training data was a hundred and twenty-five millimetres; our test went up to two hundred.

- A model only knows the world it was shown. Outside it, its answers are guesses.

- The app's flood drill goes much further: three and a half metres of rise, and forty-nine millimetres of rain in an hour.

- The model's answer: a one point seven percent chance of a rapid rise.

- The fix is easy to say: keep inputs inside the range it learned, and teach it that more rain never lowers the danger.

## 7 · the fire model: 11 weather numbers per forest square and day, 200 small boosted trees,
tested on 2022-2025 against the fire calendar (0.81 vs 0.71; ~8 in 10 of its top-tenth days burned vs ~half), what it
leans on (shuffle test), and its limits: yesterday's fires would help but there is no live feed; Feb-June only

- Now the fire model. For one forest square on one day, it reads eleven numbers: heat, humidity, wind, rain, soil and the time of year.

- Out comes the chance that a satellite sees a fire there that day.

- It's built from two hundred small decision trees. Each asks a few yes-or-no questions, like: is the air drier than thirty percent?

- The first tree makes a rough guess. Each new tree is trained to fix the mistakes the earlier ones still make.

- Add all two hundred together, and you get the score.

- Tested on 2022 to 2025, years it never saw: eight thousand four hundred square-days, with a fire on about a third of them.

- The rule to beat is the fire calendar: how often this square burned on this date in earlier years.

- On the R O C score, the calendar gets zero point seven one; the trees, zero point eight one.

- Or ask each for its most dangerous tenth of square-days. About eight in ten of the trees' picks really burned; for the calendar, about half.

- What does it lean on? Shuffle one input at a time, and watch how far the score drops.

- Most of all: low humidity, and how thirsty the air is, meaning how hard it pulls water out of leaves and dead grass.

- Temperature on its own adds little, once the model knows those two.

- One more number would help a lot: yesterday's fires. With it, the score climbs to zero point eight six.

- But the app has no live fire feed, so it runs the weather-only model.

- A feed could come from the two satellites that replaced Suomi N P P, which carry the same instrument.

- And it only knows the fire season, February to June. Outside it, the app shows no fire danger at all, rather than a guess.

## 8 · the landslide model: a weighted sum of 9 numbers squeezed into a chance (the real
weights), tested on 2014-2016 against the 3-day rain rule (0.71 vs 0.64; trees 0.67), 10 of 36 landslides caught vs 7,
and the honest problems: a news-based catalogue with rough locations, almost no dry-season rows, overlapping totals

- The landslide model is the simplest of the three. It multiplies nine numbers by a weight each, and adds them up.

- Then an S-shaped curve squeezes the total into a chance between zero and one.

- These are its real weights, for rain and soil numbers rescaled to a common size.

- Trained on 2007 to 2013, it was tested on 2014 to 2016: nine hundred and fifty-eight place-days, thirty-six with a landslide.

- The rule to beat: the rain over the last three days. It scores zero point six four.

- The weighted sum: zero point seven one. The boosted trees that won for fire: only zero point six seven.

- With only a hundred and twenty-five landslide days to learn from, the simpler model won.

- Warn on the riskiest five percent of days, and it catches ten of the thirty-six landslides; the rain rule catches seven.

- A real gain, but it's three landslides, so it should be treated with care.

- The biggest problem is the list of landslides itself. It's built largely from news reports.

- Of a hundred and thirty-one Uttarakhand landslides, a hundred and nine are placed only to within five to twenty-five kilometres.

- And landslides that hit no road or town rarely make the news at all.

- Second: almost all its rows come from the monsoon. January to April give it just forty-two, so it has barely seen the dry months.

- Third: some weights look odd. Rain over the last seven and thirty days gets a negative weight.

- That's because the totals overlap: the last seven days include the last three. So the weights trade off, and no single one means much on its own.

## 9 · what real data changed (a rapid rise in a third of the made-up windows vs about 4 in
1,000 real ones), the scorecard on unseen years, an honest "not yet" list, what would help, and the radar callback

- So, what did real data change?

- In the old made-up data, a third of all windows held a rapid rise. In the real river in 2026: about four in a thousand.

- A model trained on a made-up world learns a made-up world. These learned the real one, rare rises and all.

- Here's the scorecard. All three warnings beat the simple rules, on years they never saw.

- The river-level forecast is the weak spot: it barely beats 'no change'.

- Now what's not done yet. In the app, the alarm still comes from the old tripwires and the level forecast,

- while the rise chance and the danger scores, the strongest parts, are only displayed.

- The slope, gas and pollution forecasts still learn from made-up data.

- On a fast-rising river, more rain can lower the flood chance.

- 2026 helped choose and correct the flood model, so it's no longer a clean test. And the landslide list is weak.

- What would help most? Another monsoon to test on, and gauges further upstream, so a rise is seen before it arrives.

- A live fire feed, and the rise chance wired into the alarm, with its inputs kept in range.

- In 1941, the radar saw the planes coming nearly an hour early. The warning was lost in a judgement about how far to trust it.

- A warning only helps if you know how far to trust it.

- That's why every model here was tested on years it never saw, and why we've shown you exactly where each one falls short.

- Thanks for watching.
