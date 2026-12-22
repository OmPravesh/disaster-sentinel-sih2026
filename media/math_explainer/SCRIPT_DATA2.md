# Disaster Sentinel — Real data · Part 2 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · cold open: the nilometer (measure, then predict), and a river that never existed

- For thousands of years, the people of Egypt measured one number that decided whether they would eat: the height of the Nile.

- They built nilometers: staircases and marked columns, going down into the river. This one, on Roda Island in Cairo, dates from the year 861.

- Each year the flood climbed the column. The Roman writer Pliny recorded the rule: twelve cubits meant hunger, fourteen meant joy, sixteen meant plenty.

- So officials read the column, predicted the harvest, and set the taxes.

- Measure, then predict: the oldest kind of data science.

- But a prediction is only as good as the data behind it. And at first, this project's flood model learned from a river that never existed.

## 2 · the old made-up flood data: a program that invented rivers, one of its storms, and what a model learns from it

- Here's how the old flood data was made. A small program invented rivers, and cut them into fourteen thousand four hundred practice windows.

- Each window is a hundred minutes of river history, and the next fifty minutes, which the model has to guess.

- For each river, the program rolled a die: calm, fifty-five times in a hundred, a storm surge, thirty-five times, and a river going back down, ten times.

- One of its storms: calm water, a little rain, then the rain reading jumps to between 255 and 339 millimetres, and the river climbs in a straight line.

- Then it wrote down the answer: danger, if the river would pass eight metres in the next fifty minutes. This one does.

- Across all fourteen thousand four hundred windows, a quarter were labelled danger, and in a third, the river rose half a metre within fifty minutes.

- A model trained on this learns the program's own rules, and nothing else: huge rain, then a straight-line rise.

- It's like revising for an exam using only questions you wrote yourself. You'll score full marks, and learn nothing about the real exam.

## 3 · the real river windows: how rarely a real river rises fast, how little it usually moves, and real rain vs made-up rain

- Now the real thing. From five of our seven river gauges, we cut a hundred and fifty-six thousand windows.

- Each one holds the last two and a half hours of the river, and the next seventy-five minutes.

- How often does the river rise half a metre? Made-up data: one window in three. Real data: about one in a hundred and eighty.

- Most of the time, a real river barely moves. In eighty-four windows out of a hundred, it moved less than ten centimetres.

- Only about one in a thousand moved a metre or more.

- The rain is different too. At Lambagarh, the wettest hour of the 2025 monsoon had ten millimetres, and the wettest day, forty-eight.

- And the river: in that whole monsoon, its level stayed within about three metres. The made-up storm climbed almost six metres in eighty minutes.

- A model raised on made-up rivers expects danger a quarter of the time, and has never seen numbers like the real ones.

- So we started again, from real measurements.

## 4 · all the data on one 3D map: real terrain (Copernicus DEM), gauges, fires, landslides and the hub's nodes

- Let's put all of this on one map. This is Uttarakhand, with every hill and valley at its real height, measured from space by radar satellites.

- It rises from about two hundred metres in the southern plains to over seven thousand in the high Himalaya.

- Our seven river gauges sit down in the valleys, where the rivers run.

- The fires: a sample of four thousand detections. Nine in ten are below two thousand metres, in the forested lower hills, not the snowy north.

- The landslides: all hundred and thirty-one from the catalog, half of them between thirteen hundred and twenty-five hundred metres up.

- And here are the three nodes of our hub: the flood node at Rishikesh, the landslide node in Chamoli, and the fire node near Almora.

## 5 · a real monsoon at Lambagarh (2025): the level, the rain, the rapid rises, and the river's daily rhythm

- Here's what a real river looks like: the Alaknanda at Lambagarh, near Badrinath, through the 2025 monsoon.

- Its level is in metres above sea level: about two thousand two hundred and twenty-six here. All season, it moved just over three metres.

- The red dots are rapid rises: eighty-six hours when the river climbed half a metre within seventy-five minutes.

- Rain matters, but it's no simple rule. The wettest day, the fourteenth of August, brought no rapid rise at all.

- Of the thirty-five days with more than twenty millimetres of rain, only thirteen had one.

- Now zoom in on a dry week in May. The river breathes: lowest in the late morning, highest late at night, day after day.

- With almost no rain that week, this is most likely snow and ice melting in the afternoon sun, upstream, and reaching the gauge hours later.

- Month by month, the daily swing grows as the melting and the monsoon rain build up, and by October, it's almost gone.

- None of this was in the made-up data. A real river has rhythms, surprises and gaps. Those are what our model has to learn.

## 6 · the fire data: years, months, the 14 squares, the 29,456 rows, and one square through two seasons

- Now the fires. Here are all hundred and seventy-four thousand detections, year by year.

- The busiest year was 2016, with almost twenty-six thousand. The quietest, 2013, had just over three and a half thousand: about a seventh as many.

- By month, April and May hold six in every ten detections, and the monsoon months almost none.

- So our fire model watches the fire season, February to June.

- It works in fourteen squares of half a degree, about fifty kilometres across: the brighter the square, the more fires it has seen.

- One row for each square on each day of fourteen seasons: twenty-nine thousand four hundred and fifty-six rows.

- On eight thousand nine hundred and twenty of them, the satellite saw fire: about three days in ten.

- Here's that brightest square, through two fire seasons. In 2016, it burned on eighty-one days, from February on.

- In 2013, on only thirty-five, most of them in May.

- One clue: February 2013 brought a hundred and sixteen millimetres of rain. February 2016, just thirty-eight.

- And on the days it burned, the air was much drier. That's what the fire model learns: weather in, chance of fire out.

## 7 · the landslide data: rain-triggered events, years, months, and how fuzzy a news-based catalog is

- Last, the landslides. We kept only those triggered by rain: nine hundred and thirty-four across India, a hundred and thirty-one in Uttarakhand.

- Year by year, they jump around, with the most in 2013, the year of the Kedarnath disaster.

- And by month, it's all about the monsoon: June to September hold a hundred and twenty-three of them.

- Built from news reports, the list is fuzzy. Only one landslide has an exact location. Sixty are placed only to within ten or twenty-five kilometres.

- And it only knows about landslides that someone reported. A slide on an empty hillside, with no road and no village, may never make the news.

- So our landslide data is small and fuzzy: a hundred and thirty-one events, against nearly a hundred and seventy-four thousand fire detections.

## 8 · how the live hub uses real data: live weather every 30 min from the same model family, the flood inputs, and the 0–100 danger score

- So how does real data reach the live system? Every thirty minutes, the hub asks Open-Meteo for the latest weather at each node.

- It asks for the same family of weather model the training data came from, so the live numbers look like the ones the models learned on.

- The flood node has its own water sensor. Two and a half hours of its readings, plus the last hour and day of rain, go into the flood model.

- Out come the river level, every fifteen minutes up to seventy-five minutes ahead, and the chance of a rapid rise.

- The landslide and fire nodes send the last month of weather to their models, and get back a danger score from zero to a hundred.

- The score is a ranking: ninety means today's weather looks riskier than ninety percent of the days the model learned from.

- Outside the fire season, the fire score switches off, because the model never saw a December day. Better no number than a wrong one.

## 9 · what the models now learn from, the catch in each, the Nilometer callback, and a teaser of the faults Part 3 cleans

- So here's what our models now learn from. For floods: about a hundred and fifty-six thousand windows of real river level.

- For fires: nearly thirty thousand rows of fire-season weather. For landslides: a hundred and thirty-one real events.

- Each one comes with a catch: real rises are rare, fire counts swing sevenfold between years, and the landslide list is small and fuzzy.

- Messier, yes. But like the Nilometer, it measures the world as it really is, and that's the world we need to predict.

- Before any model could learn from it, though, this data had to be cleaned.

- Real gauges report rivers a hundred thousand metres high, freeze on one number for a whole day, or leap two hundred metres, again and again.

- How we found and fixed all of that is the next part.
