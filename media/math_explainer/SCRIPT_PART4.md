# Disaster Sentinel — Part4 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · the hub's question: Safe, Warning or Hazardous?

- The packet has arrived. The Jetson hub now holds a fresh reading from the river, and it has to answer one question.

- Is this river safe, does it need a warning, or is it hazardous?

- The hub uses two kinds of A I. A Random Forest, that judges this exact moment, and a neural network, that forecasts the next hour. Today: the forest.

## 2 · from packet to features: distance → level, rain → mm/h, and the six inputs

- First, a translation. The forest was trained on the water's level, but the node measures distance down to the water. So the hub converts one into the other, with a straight line.

- The line is chosen so the limits match: 4.5 metres of distance becomes a 6 metre level, and 3 metres becomes 10.

- Our reading, 4.73 metres, becomes a level of 5.38 metres.

- The forest takes six inputs. Three come straight from our packet: level, rain intensity and pressure. The other three, total rainfall, temperature and humidity, are the hub's latest stored values.

## 3 · one good question: toy data, Gini impurity, and a threshold scan

- A decision tree learns from examples. Here's a toy version with just two inputs, water level and total rainfall. Each dot is a past moment, coloured by what happened: safe, warning, or hazardous.

- A tree asks one question at a time, like: is the level below six metres? Each answer sends the dots to one side.

- But which question is best? We need a way to measure how mixed a group is. That's the Gini impurity: one, minus the sum of each colour's share, squared.

- A pure group scores zero. A fifty-fifty mix scores one half.

- Now slide the question along. For every threshold, compute the impurity on both sides, weighted by how many dots each side holds, and plot it.

- The best question is where the curve dips lowest. The tree tries this for every input, and keeps the winner.

- In the real flood forest, the very first question of tree number zero is: is total rainfall below 69.3 millimetres? On its 12,000 training examples, that one question cuts the impurity from 0.50 to 0.20.

## 4 · growing a tree: recursive splits on the toy plane, then our packet's real path through tree 0

- After the first question, the tree asks again inside each half, and again, each time choosing the question that best un-mixes the colours.

- With each level, the plane is cut into smaller boxes, and every box gets the colour most of its dots have.

- To classify a new reading, you just drop it in, and see which box it lands in.

- The real trees are much deeper. Here's our packet's actual path through tree number zero: thirteen questions, about rainfall, level, humidity and pressure, until it reaches a leaf, labelled safe.

## 5 · from one tree to a forest: overfitting, bootstrap samples (1 - 1/e), random features

- But a single deep tree has a problem. Grow it until every box is pure, and it starts memorising noise: tiny boxes, around single odd dots.

- A random forest fixes this with a crowd. Grow many trees, each a little different, and let them vote. The jitter averages out.

- How do the trees become different? First, each tree trains on a bootstrap sample: examples drawn at random, with replacement. Some get picked twice. Some, not at all.

- The chance one example is never drawn is one minus one over n, to the power n. For large n, that's one over e: about 37 percent. So each tree sees about 63 percent of the examples.

- In the real forest, tree zero saw 7,585 different examples, out of 12,000 draws: 63.2 percent. Exactly as the maths predicts.

- Second, at every split, a tree may only look at a random few inputs: the square root of six, about two. So the trees ask different first questions. Here's what the hundred real trees ask first.

## 6 · 100 real trees vote on our packet (97 Safe, 3 Warning), and the real feature importances

- Now the real thing: one hundred trees. Our packet drops into every one of them, all at once.

- Each tree follows its own questions down to a leaf, and casts one vote. Ninety-seven trees say safe. Three say warning: trees sixteen, fifty-eight and ninety-two.

- The forest's answer is the share of the votes: 97 percent safe, 3 percent warning, zero hazardous. Verdict: safe.

- Altogether, that took 1,028 yes or no questions, answered in the blink of an eye.

- Which inputs matter most? Add up how much each one reduced the impurity, across every split in every tree. Total rainfall wins, with 45 percent, then water level, 32, then rain intensity, 13. Pressure, temperature and humidity barely matter.

## 7 · the verdict and the twist: snapshot vs trend, what the forest learned, the hub's safety net

- So the forest says safe, 97 percent sure. But in part two, the node itself raised a priority alarm, with a score of 0.94. Who's right?

- They're answering different questions. The node compared the river with its own recent past: rising three centimetres a minute, far outside normal. The forest only sees this single moment, and at this moment, the water is still below its warning level.

- There's a second reason. The forest's most important input is total rainfall, and our packet doesn't carry it, so the hub uses its stored value: twelve millimetres.

- In the training data, floods came with heavy rain. So with only twelve millimetres, even a level of seven metres still looks safe to this forest.

- That's an important lesson about A I: a model only knows the patterns in its training data.

- That's why the hub never trusts a single judge. It has hard limits: if the water comes within 4.5 metres of the sensor, it's at least a warning. Within 3 metres, hazardous, whatever the forest says.

- And it has a forecaster that watches the trend, not just the moment. In part five: how a G R U network remembers the last readings, and predicts the next hour.
