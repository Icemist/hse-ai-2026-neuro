# MORE IS UP in a spiking neural network

*Introduction to Neurocognitive Computing, HSE, 2026*

## Research question

When we add blocks to a stack, both the number of blocks and the height of the stack increase. We asked whether the order in which a network receives these two signals affects which prediction it learns better. Can it estimate the number of blocks from height more accurately than it estimates height from the number of blocks?

## Experiment

We used Ene, a Python simulator of spiking neurons. First, a simulated lift made 480 movements to learn which motor commands led to which heights. Next, the network saw 3,000 examples of stacks containing one to ten blocks.

Two groups of 20 neurons represented height and quantity. In the main condition, the lift supplied an early height signal. After 20 ms, the network received height and quantity together. The relative timing of spikes affected connection weights through spike-timing-dependent plasticity (STDP). A running estimate of prediction error, which we call stress, controlled the learning rate.

We disabled learning and the lift signal for testing. Each trial supplied only one of the two measurements. We compared 12 conditions using the same ten initial networks and test inputs. We report medians across networks. Mean absolute errors exclude silent trials. In the main condition the network answered 100% of quantity probes and 95% of height probes.

## Findings

| Hypothesis | What we observed |
| --- | --- |
| H1. Learning depends on correctly paired examples. | Quantity error was 1.44 blocks for matched pairs and 2.53 for shuffled pairs. Shuffled pairs still elicited strong activity, so activity alone was a poor indicator of accuracy. |
| H2. The earlier signal determines which prediction improves. | With height first, quantity error was 1.44 blocks and height error was 4.47 block heights. All ten networks favored quantity prediction. Giving quantity first reversed the advantage in all ten. |
| H3. Error-dependent stress stabilizes learning. | None of the ten networks with dynamic stress met the stability criterion. Eight did with a constant low learning rate. Shuffling the learning rates barely changed quantity error (1.443 vs. 1.445 blocks). |
| H4. The association transfers to new examples. | Without retraining, Spearman’s correlation between measured height and the predicted amount rose from −0.033 in untrained networks to 0.737 after training for half-thickness blocks, and from 0.047 to 0.889 for simulated water levels. Count error on thin blocks reached 2.60 blocks. |

## What the experiment can tell us

The timing of the first signal shaped the direction of the association. An early height signal supplied directly produced a similar result (1.38 blocks), so the effect did not require the lift in this setup.

Four standard blocks and eight thin blocks can reach the same height. A network given height alone cannot distinguish them. The water test used the same numerical height input. It measures how well the network preserves ordering across levels. Recognizing new materials or learning a metaphor from language would require different tests.

[Summary of all conditions](results/summary.csv) · [Individual runs](results/runs.csv) · [Paired comparisons](results/paired.csv)
