# Disaster Sentinel — Part5 narration script

voice: Kokoro `am_michael` · 1920×1080 @ 60 fps

## 1 · the forest saw a moment; the hub needs memory

- In part four, the forest judged a single moment, and called the river safe. But over the last ninety minutes, the river was rising, faster and faster.

- To see where it's heading, the hub needs memory: a model that reads the last readings in order, and asks: what comes next?

## 2 · the neuron: weighted sum, bias, sigmoid and tanh, and a layer as W x + b

- Neural networks are built from a tiny unit: the neuron. It takes numbers in, multiplies each one by a weight, and adds them up, plus a bias.

- For example: two times 0.27, plus 1.5 times 0.10, minus 0.59, plus a bias of 0.1, gives 0.20.

- Then the total passes through a squashing function, and that's the neuron's output: 0.55.

- Two squashers matter today. The sigmoid, which we met in part two, outputs between zero and one, like a dial. And tanh, which outputs between minus one and one.

- Put 64 neurons side by side, and the whole layer becomes one matrix multiplication: W times x, plus b. Every number in W and b is learned from data.

## 3 · recurrence: a hidden state carried through time, and why plain RNN memory fades

- A normal network sees one reading at a time. It has no idea what came before.

- A recurrent network adds a loop. At each step, it reads the new input, and also its own previous state: a list of 64 numbers called the hidden state, h.

- Unroll the loop through time, and you get a chain: ten steps, ten readings, and one memory, passed along from step to step.

- But plain recurrent networks forget. If each step keeps only half of an old signal, then after ten steps, only one part in a thousand is left.

- The fix is to let the network decide what to keep, and what to overwrite. That's the gated recurrent unit: the G R U.

## 4 · the GRU equations (PyTorch's form), the blend, real gate values and parameter count

- Here's one step of a G R U, written exactly as the project's PyTorch model computes it. First, the reset gate, r. It's a sigmoid, so each of its 64 values is between zero and one: it decides how much of the old memory to use, when imagining something new.

- Then the update gate, z. It decides how much of the old memory to keep.

- The candidate, n, is a fresh idea, built from the new input, and the reset part of the old memory, squashed by tanh.

- Finally, the new memory is a blend: one minus z of the new idea, plus z of the old memory.

- Picture it as a slider. When z is near one, the GRU remembers. Near zero, it rewrites its memory with the new idea.

- In the trained flood model, the first layer's update gate sits at about 0.4 on average. Each step keeps around forty percent of the old memory, and takes sixty percent new.

- The flood model stacks two GRU layers of 64 units. The first layer's input weights form a 192 by 6 matrix: three gates of 64. Counting everything, the model holds 45,382 numbers, all learned in training.

## 5 · our river through the real GRU: min-max scaling, the input matrix, the hidden state step by step

- First, every reading is scaled to between zero and one, using the range the model saw in training. Our level of 5.38 metres becomes 0.27.

- Our last ten readings, ten minutes apart, form a grid: ten rows, six columns. Watch the level column brighten, and the pressure column darken, as the storm builds.

- The rows go in one at a time, oldest first. After each one, the GRU updates its 64-number memory. Here's the real hidden state of the second layer, step by step.

- Nobody told it what each number means. It invented these features itself, during training.

## 6 · the GRU's memory as a path: real 64-D hidden states, projected to 3D (PCA), two storms

- Each hidden state is 64 numbers: a single point in 64-dimensional space. We can't draw that, but we can squash it down to three dimensions, keeping almost all of its shape.

- Here is our river's memory, step by step: a path through the space of everything the GRU has learned to notice.

- And here is a cloudburst version of the same rise, with heavy rain and falling pressure. The same river levels, but a different path through memory.

- Where the path ends, the model's memory sums up the whole last ninety minutes. The forecast is read from that final point.

## 7 · the forecast: five steps ahead, breach risk, lead time, and the cloudburst contrast (real model outputs)

- From the final memory, two small heads make the prediction. The first outputs five future levels: ten, twenty, thirty, forty and fifty minutes ahead, which the hub turns back into distances.

- For our river, the GRU expects the water to keep rising, reaching 4.53 metres in fifty minutes: just short of the warning line. Its first step even dips slightly. Forecasts are never perfect.

- The second head is a sigmoid: the chance the level passes eight metres, a distance of 3.75, within the next fifty minutes. It says five percent.

- Now the same rise, during a cloudburst: rain at 58 millimetres an hour, and pressure down at 985. This time the forecast falls faster, crossing the warning line in twenty minutes.

- The hub turns that into a lead time: the first predicted step past the line, times ten minutes. Surge projected in twenty minutes.

- Why so different? Its training storms all came with heavy rain and low pressure. Our storm is milder, so it expects a gentler rise. Once again: a model knows what its data taught it.

## 8 · how the GRU learned: windows from simulated storms, MSE + 2·BCE, gradient descent

- How did it learn? From 900 simulated storms and calm days. Each one is cut into windows: ten readings in, and the five that really came next.

- For every window, the error is measured two ways: the squared gap between predicted and true levels, and for the risk head, the cross-entropy, which punishes confident wrong answers the hardest. The two are added, with the risk counted twice.

- Then every one of the 45,382 numbers is nudged a little downhill: theta, minus a small step, times the slope of the loss.

- Ten passes over the data, and the network has learned the shape of a rising river.

## 9 · series finale: the whole chain, four judges, and the alert

- Let's put it all together. From a raindrop on a metal plate, through the chip, the statistics, the radio, the forest, and the forecaster.

- For our river at 4.73 metres: the node's maths raised a priority flag. The forest said safe. The G R U saw a rise, just short of the line. And at three centimetres a minute, within about eight minutes the water passes 4.5 metres, and the hard limit turns the hub to warning.

- No single judge is perfect. That's why the system layers them: simple rules, statistics, and two kinds of A I, each covering the others' blind spots.

- And when they agree that danger is coming, the hub sounds the siren, flashes the strobe, and sends text messages, minutes before anyone could have seen it coming.

- That's Disaster Sentinel: from a drop of rain on a metal plate, to a warning on a phone. Thanks for watching.
