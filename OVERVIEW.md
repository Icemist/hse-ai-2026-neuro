# MORE IS UP in a spiking neural network

**Authors:** Alexey Voronov, Daria Marysheva  
*Introduction to Neurocognitive Computing, HSE, 2026*

## Research question

When we add blocks to a stack, both the number of blocks and the height of the stack increase. A similar association appears in everyday language when we say that prices go up or incomes rise. In cognitive science, this association is described by the primary conceptual metaphor **MORE IS UP**.

We asked whether the order in which a network receives these two signals affects which prediction it learns better. Can it estimate the number of blocks from height more accurately than it estimates height from the number of blocks? The experiment tests a possible neural mechanism underlying this association through non-linguistic experience, rather than metaphor comprehension itself.

## Experiment

We used Ene, a Python simulator of spiking neurons. First, a simulated lift made 480 movements to learn which motor commands led to which heights. Next, the network saw 3,000 examples of stacks containing one to ten blocks.

Two groups of 20 neurons represented height and quantity. In the main condition, the lift supplied an early height signal. After 20 ms, the network received height and quantity together. The relative timing of spikes affected connection weights through spike-timing-dependent plasticity (STDP). A running estimate of prediction error, which we call stress, controlled the learning rate.

The baseline retained STDP but used a constant low learning rate without dynamic stress modulation. Additional controls shuffled paired inputs, varied cue timing and source, and tested shuffled or constant-high learning rates.

We disabled learning and the lift signal for testing. Each trial supplied only one of the two measurements. We compared 12 conditions using the same ten initial networks and test inputs. We report medians across networks. Mean absolute errors exclude silent trials. In the main condition the network answered 100% of quantity probes and 95% of height probes.

## Findings

| Hypothesis | What we observed | Interpretation |
| --- | --- | --- |
| H1. Learning depends on correctly paired examples. | Quantity error was 1.44 blocks for matched pairs and 2.53 for shuffled pairs. Spearman’s correlation was 0.876 and 0.104, respectively. Shuffled pairs still elicited strong activity. | Partially supported. Correct pairing improved prediction, but the expected difference in response strength was not observed. |
| H2. The earlier signal determines which prediction improves. | With height first, quantity error was 1.44 blocks and height error was 4.47 block heights. All ten networks favored quantity prediction. Giving quantity first reversed the advantage in all ten. | Timing prediction supported. The advantage reflects both improved quantity prediction and deteriorated height prediction relative to the initial networks. |
| H3. Error-dependent stress stabilizes learning. | None of the ten networks with dynamic stress met the stability criterion (less than 1% relative weight change in each of the last three epochs). Eight did in the low-rate baseline. Quantity error was 2.145 blocks in the baseline, 1.443 with dynamic stress, 1.445 with shuffled learning rates and 1.402 with a constant high learning rate. | Not supported. Dynamic stress did not stabilize learning, and linking its schedule to current errors showed no clear advantage. |
| H4. The association transfers to new examples. | Without retraining, Spearman’s correlation between measured height and the predicted amount rose from −0.033 in untrained networks to 0.737 after training for half-thickness blocks, and from 0.047 to 0.889 for simulated water levels. Count error on thin blocks reached 2.60 blocks. | Supported for ordinal transfer (preserving the order of values), but accurate counting across materials and material recognition were not demonstrated. |

## Conclusion and limitations

The timing of the first signal shaped the direction of the association. An early height signal supplied directly produced a similar result (1.38 blocks), so the effect did not require the lift in this setup. The finding illustrates a possible mechanism underlying MORE IS UP, rather than the spontaneous emergence of a conceptual metaphor.

The height and quantity representations and the early cue order were predefined. Four standard blocks and eight thin blocks can reach the same height. A network given height alone cannot distinguish them. The water test used the same numerical height input. It measures how well the network preserves ordering across levels. Recognizing new materials or learning a metaphor from language would require different tests.

## Future research

A natural extension is **IMPORTANT IS BIG**. Unlike quantity, importance would need to be defined through consequences for the agent’s goal. Training could correlate object size with task relevance and compare the results with a control in which this correlation is broken. This would test whether a more abstract target concept requires more learning or produces a weaker association under comparable conditions.

[Summary of all conditions](results/summary.csv) · [Individual runs](results/runs.csv) · [Paired comparisons](results/paired.csv)
