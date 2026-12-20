# MORE IS UP in a Spiking Neural Network

**Research proposal, technical specification and experimental report**

| Field | Details |
| --- | --- |
| Course | Introduction to Neurocognitive Computing, HSE Faculty of Computer Science, 2026 |
| Team | Alexey Voronov, Daria Marysheva |
| Initial draft | November 2026 |
| Last update | December 2026 — experimental results and conclusions |
| Study status | Exploratory computational pilot |

[Project home](../README.md) · [Peer-review overview](../OVERVIEW.md) · [Implementation notes](methods.md)

## Contents

- [Part I. Research proposal and results](#part-i-research-proposal-and-results)
  - [1. Terms and definitions](#1-terms-and-definitions)
  - [2. Technologies](#2-technologies)
  - [3. Summary](#3-summary)
  - [4. Background](#4-background)
  - [5. Hypotheses](#5-hypotheses)
  - [6. Model and experiment](#6-model-and-experiment)
  - [7. Evaluation](#7-evaluation)
  - [8. Timeline and tasks](#8-timeline-and-tasks)
  - [9. Results and limitations](#9-results-and-limitations)
  - [10. Future research](#10-future-research)
- [Part II. Technical specification](#part-ii-technical-specification)
  - [11. Episode](#11-episode)
  - [12. Worlds and encoding](#12-worlds-and-encoding)
  - [13. Stress and plasticity](#13-stress-and-plasticity)
  - [14. Metric definitions](#14-metric-definitions)
  - [15. Protocol and outputs](#15-protocol-and-outputs)
- [References](#references)

## Part I. Research proposal and results

### 1. Terms and definitions

| Term | Definition |
| --- | --- |
| MORE IS UP | Primary conceptual metaphor linking greater quantity with higher vertical position. |
| Spiking neural network (SNN) | Network of neurons communicating through discrete, timed impulses (spikes). |
| P / V / Q | Actuator-position, verticality (height) and quantity signals. V and Q are predefined neural populations of 20 neurons each. |
| Population coding | Representing a value through the activity of neurons with different preferred values. |
| Synaptic weight / axonal delay | Connection strength and time a spike takes to reach its target. |
| STDP | Spike-timing-dependent plasticity: a learning rule that changes synaptic weights according to relative spike timing. |
| Structural plasticity | Formation and removal of synaptic connections during learning. |
| Actuator / early cue | The actuator moves the simulated lift; an early cue activates a population before the paired feature inputs. |
| Stress signal | Global error-dependent modulation of the learning rate, not emotional stress. |
| Seed / epoch | Random-generator initialization value and a training interval (100 object presentations). |
| MAE / response coverage | Mean absolute error on responding trials and proportion of trials with a response. |
| EC / DI | Effective connectivity (evoked response) and direction index (relative asymmetry of two directions). |
| Spearman’s ρ | Rank correlation measuring whether greater input tends to produce greater output. |
| Stability / generalization | Small weight changes over successive epochs; retention of learned relationships on new encoded inputs. |

### 2. Technologies

| Technology | Role in the project |
| --- | --- |
| Python / NumPy | Computational model, experiment scripts and vectorized batch simulation. |
| [Google Colab](https://colab.research.google.com/github/Icemist/hse-ai-2026-neuro/blob/main/Ene_Height_Experiment.ipynb) | Run the experiment, compare new results with published tables and export the browser demo. |
| Ene | Spiking simulation engine used to reproduce and verify recorded responses. |
| HTML / CSS | Structure and styling of the browser demonstration. |
| JavaScript | Interactive controls and playback of recorded data. |
| Canvas API | Rendering the lift, network, spikes and results in the browser. |
| JSON / CSV / NPZ | Demo data, tabular results and saved network matrices. |

### 3. Summary

**Goal.** Investigate whether STDP can produce an asymmetric association between predefined representations of verticality and quantity in a small spiking network. Inspired by MORE IS UP and Lakoff and Narayanan (2025), the study tests how input timing affects the association, including a motor-calibration scenario. Spontaneous emergence of a linguistic metaphor is not tested.

**Approach.** Ene and NumPy implement a spiking model with STDP, axonal delays and error-dependent learning-rate modulation. First, a lift is calibrated through P→V learning. Its learned position signal then provides an early height cue during V↔Q learning. Controls vary cue timing, pairing, learning rate and network rewiring.

**Original expectation.** A V→Q association was expected to grow under dynamic stress, stabilize, and weaken or reverse in control conditions. These were research expectations; the observed outcomes are reported in Section 9.

**Roles.** Alexey Voronov: developer (computational model). Daria Marysheva: research analyst (research design, methodology and documentation).

### 4. Background

Primary metaphors such as MORE IS UP are hypothesized to develop through recurring correlated experiences: when objects are added to a pile, both quantity and height increase (Grady, 1997; Lakoff & Narayanan, 2025). This motivates a computational test of associative learning from non-linguistic inputs.

Conceptual metaphors often map a more concrete source domain onto a less concrete target domain. For example, we say “prices went up”. Directional asymmetry has also been studied for space and time (Casasanto & Boroditsky, 2008). Lakoff and Narayanan (2025) propose a timing-based neural explanation: under STDP, relative spike timing can favor connections in one direction (Bi & Poo, 1998). Our model tests this proposed mechanism using predefined height and quantity representations and controlled input timing. It does not test the autonomous acquisition of concepts or language.

The global stress signal is inspired by neuromodulation and three-factor learning rules (Frémaux & Gerstner, 2016), error-related signals (Dayan & Yu, 2002) and the use of unpredictability in DishBrain (Kagan et al., 2022). In the implemented pilot, recent errors modulate only the STDP learning rate. Whether this improves learning and stabilization is an empirical question.

Related resources include ImageSchemaNet (De Giorgis et al., 2024) and text-based metaphor detection approaches such as MelBERT (Choi et al., 2021). Unlike the latter, this model learns a mapping from non-linguistic, encoded experience.

### 5. Hypotheses

The proposal’s hypotheses and falsification criteria are retained. For H2, the implemented timing test is distinguished from the initial activity-based explanation.

| ID | Hypothesis | Refutation criterion |
| --- | --- | --- |
| H1 | A verticality–quantity link grows only from correlated experience. | A comparable link appears when height values are shuffled. |
| H2 | Original: the link goes from verticality to quantity because verticality is more active. Implemented test: an experimentally imposed early V cue should favor V→Q; an early Q cue should favor Q→V. | Originally: directionality persists under symmetric activity or does not reverse when activity is swapped. Implemented: the asymmetry is absent with early V, persists without an early cue, or fails to reverse with early Q. Timing and overall activity are not independently isolated. |
| H3 | Stress regulates learning: the link grows under errors and stabilizes after success. | Shuffled stress gives the same result as dynamic stress. |
| H4 | The link generalizes to new material. | It fails on liquid in a glass or objects of another size. The implemented test concerns numerical encodings of these scenarios. |

### 6. Model and experiment

#### Stage 1. Motor calibration

The simulated lift learns a projection from position (P) to height (V). Twenty commands map to fixed, randomly permuted stops, spaced by 0.05. In 24 series of 20 commands (480 movements), the position sensor fires before the camera reports height. The program chooses the command with predicted height nearest the target. Q is absent during this stage.

#### Stage 2. Associative learning

The network learns from 300 stacks of ten blocks, for 3,000 object presentations. The virtual position sensor selects a stop using the same noisy height as the camera. Its learned P→V response arrives after 1–4 ms. Encoded height and quantity spikes follow at 20–49 ms. Two predefined 20-neuron populations learn reciprocal connections. Errors in both directions regulate the STDP step.

#### Stage 3. Evaluation

The position cue and plasticity are disabled. Only V or Q is stimulated in an individual test; the reverse projection is isolated. The model is tested on its ability to predict quantity from height (A) or height from quantity (B).

#### Worlds and experimental conditions

W1 contains correlated height and quantity (training); W2 contains shuffled height–quantity pairs (control). W3a uses half-thickness blocks; W3b uses encoded liquid levels that include both familiar and intermediate values (test only). W3 examines numerical generalization, not recognition or manipulation of new materials.

The final pilot uses ten matched initial networks (seeds 2801–2810). The low-rate baseline retains STDP but does not dynamically modulate its step.

| Condition | What changes | Main purpose |
| --- | --- | --- |
| `body` | Calibrated early P→V cue; dynamic error-dependent step. | Main condition |
| `low` | Constant small STDP step; no dynamic stress modulation. | H3 baseline |
| `high` | Constant large STDP step. | H3 learning-rate control |
| `shuffled_stress` | Same recorded learning-rate steps in shuffled order. | H3 error-timing control |
| `none` | No early packet. | H2 |
| `sync` | Same early packet moved into the joint input window. | H2 |
| `direct` | Direct early V cue without the learned lift projection. | H2 motor-experience control |
| `mirror` | Early Q instead of V. | H2 reversal |
| `wrong` | Randomly reassigned actuator signals. | Cue-content control |
| `shuffled` | Shuffled height–quantity pairs. | H1 |
| `fixed` | Initial graph retained; weights still learn. | Structural plasticity control |

### 7. Evaluation

Frozen-weight evaluation uses 18 ms stimulation of one population, with the reverse projection isolated and activity reset between trials. There are ten levels, 40 trials per level and 400 trials per direction per seed. The two directions use comparable standard-block units, but their population encodings and tuning widths are not identical.

Original success criteria:

| Criterion | What is measured | Success criterion |
| --- | --- | --- |
| Direction | Response of each area to stimulation of the other | V→Q clearly stronger than Q→V |
| Inference | Quantity decoded from Q when only V is stimulated | Better than an untrained network |
| Experience | Link strength in W1 vs W2 | Stronger in W1 |
| Monotonicity | Higher stimulated level gives higher decoded quantity | Strong positive rank correlation |
| Generalization | Monotonicity in W3 | Better than an untrained network |
| Stabilization | Weight change during training | Stable under dynamic stress |

Metric definitions and numerical thresholds are specified in Section 14.

### 8. Timeline and tasks

The schedule below is the original project plan, not a record of actual time spent. The October preparation interval is estimated; the proposal handover was on 2 November 2026. The plan assumed a defense in the second half of December.

| Weeks | Alexey | Daria |
| --- | --- | --- |
| 19 Oct – 1 Nov | Hypothesis discussion and review of the proposal draft (brief involvement) | Literature review, research analysis, experiment design, proposal and technical specification |
| 2–8 Nov | Ene baseline: two input areas with population coding | Final experiment design and agreed parameters |
| 9–22 Nov | Environment, prediction task, stress signal and pilot runs | First check of results against criteria |
| 23 Nov – 6 Dec | Main runs: all conditions, ten seeds | Analysis scripts and plots |
| 7–13 Dec | Fixes and repeated runs if needed | Interpretation and limitations |
| 14–20 Dec | Prepare the Colab notebook | Slides, report and rehearsal |
November 2 is Milestone 1: Handover of the project vision to development.

```mermaid
gantt
    title Planned research timeline, 2026
    dateFormat YYYY-MM-DD
    axisFormat %d %b

    section Daria
    Proposal and specification     :d1, 2026-10-19, 2026-11-02
    Final experiment design        :d2, 2026-11-02, 2026-11-09
    Check pilot results            :d3, 2026-11-09, 2026-11-23
    Analysis and plots             :d4, 2026-11-23, 2026-12-07
    Interpretation and limitations :d5, 2026-12-07, 2026-12-14
    Slides, report and rehearsal   :d6, 2026-12-14, 2026-12-21

    section Alexey
    Review proposal (estimated)    :a1, 2026-10-29, 2026-11-02
    Ene baseline                   :a2, 2026-11-02, 2026-11-09
    Environment and pilot runs     :a3, 2026-11-09, 2026-11-23
    Main experiments               :a4, 2026-11-23, 2026-12-07
    Fixes and reruns                :a5, 2026-12-07, 2026-12-14
    Demo preparation               :a6, 2026-12-14, 2026-12-21

    section Milestones
    Proposal handover              :milestone, m1, 2026-11-02, 0d
```
### 9. Results and limitations

All reported aggregate results are medians across ten matched initial networks. A denotes V→Q (quantity error in blocks); B denotes Q→V (height error in standard block-height levels). MAE is conditional on a response.

#### 9.1. Main findings and control conditions

| Condition | A error | B error | DI | Response coverage A / B |
| --- | ---: | ---: | ---: | ---: |
| Initial weights | 2.83 | 2.51 | −0.005 | 98.4% / 99.4% |
| **Main: early height from lift** | **1.44** | **4.47** | **0.472** | **100% / 95%** |
| Early V without lift (`direct`) | 1.38 | 4.63 | 0.500 | 100% / 93.8% |
| No early packet (`none`) | 3.79 | 3.70 | 0.005 | 96.3% / 97.5% |
| Early packet shifted to joint input (`sync`) | 4.05 | 3.66 | 0.001 | 94.3% / 97.2% |
| Early Q (`mirror`) | 4.64 | 1.33 | −0.502 | 90% / 100% |
| Wrong actuator signal (`wrong`) | 3.09 | 3.96 | 0.79 | 100% / 37% |
| Shuffled pairs (`shuffled`) | 2.53 | 3.22 | 0.79 | 100% / 40% |
| Low-rate baseline (`low`) | 2.14 | 3.15 | 0.14 | 100% / 99% |
| Constant high step (`high`) | 1.40 | 4.56 | 0.53 | 100% / 94% |
| Fixed graph (`fixed`) | 1.65 | 4.56 | 0.42 | 100% / 95% |
| Shuffled stress | 1.45 | 4.47 | 0.48 | 100% / 95% |

During calibration, the reported median mean height error across ten familiar stops decreased from 0.2975 of the full scale to 0. The evaluation concerns known stops, not an unseen mechanism.

Precision follows the reported summary and demo. For the main condition, A improved and B worsened in all ten runs; reverse rank correlation was −0.686. The median error gap on trials with responses in both directions was 3.01 levels. Penalizing omissions (normalized error, missing response = 1) gives losses of 0.144 (A) and 0.483 (B).

#### 9.2. Hypothesis evaluation

| Hypothesis | Observed results | Interpretation |
| --- | --- | --- |
| H1. Correlated experience | V→Q MAE: 1.443 (correlated) vs 2.529 (shuffled); ρ = 0.876 vs 0.104. EC: 75.475 vs 82.477. All ten main runs met ρ ≥ 0.70. | **Partially supported.** Correlation improves decoding; the original EC criterion is not met. A strong response does not imply a meaningful association. |
| H2. Directionality | DI: +0.472 (body), +0.005 (none), +0.001 (sync), −0.502 (mirror). All ten body runs exceeded 0.2; nine of ten none runs had absolute DI below 0.1; all ten mirror runs were below −0.2. Direct early V: MAE 1.38. | **Timing prediction supported.** Cue order affects the directional advantage, but is prescribed by the experiment. Motor calibration is not necessary in this setup; the greater-overall-activity hypothesis was not isolated. |
| H3. Stress | V→Q MAE: 2.145 (low baseline), 1.443 (dynamic), 1.445 (shuffled stress), 1.402 (high). Stable runs: 8/10 (low), 0/10 (dynamic). | **Not supported as formulated.** Dynamic stress did not stabilize learning, and its error-linked schedule showed no clear advantage over shuffled or constant-high steps. |
| H4. Generalization | Half-thickness blocks: ρ rose from −0.033 (initial) to 0.737; MAE 2.60. Encoded liquid levels: ρ rose from 0.047 to 0.889. Both correlations improved in all ten matched runs. | **Supported for ordinal transfer.** The original rank-correlation criterion is met relative to the untrained network. Accurate counting of unknown-size objects and cross-modal material recognition remain untested. |

#### 9.3. Discussion

Early-cue timing shapes directionality in this model, but the advantage partly reflects deterioration in Q→V, not just improvement in V→Q. Shuffled pairs and wrong actuator signals can produce a high DI despite poor predictions. Directionality and accuracy must therefore be interpreted separately.

The fixed-graph control gives MAE 1.65 versus 1.44 with rewiring; A is more accurate with rewiring in all ten matched runs. In the illustrated network (seed 2801), the two directions started with 210 connections each and finished with 256 V→Q and 164 Q→V. Across training, 101 connections were added and 101 removed. The total is unchanged at the endpoint, but the distribution changes. This does not isolate the individual contributions of growth and pruning.

#### 9.4. Limitations

- The model uses predefined height and quantity representations and experimentally prescribed cue timing. It does not acquire concepts or language from scratch, autonomously choose which cue to process first, or recognize physical materials.
- Motor calibration is not necessary to reproduce the directional effect: a direct early cue gives similar results. The exploratory comparison does not establish statistical equivalence of the two conditions.
- Prediction errors exclude missing responses; coverage and the omission-penalized loss should be considered alongside MAE.
- The experiment tests numerical transfer, not full sensorimotor transfer. Unknown object thickness makes exact counting from height alone ambiguous.
- Matched statistical tests are exploratory, without correction for multiple comparisons. Results and audit claims come from the implementation report; independent code reproduction has not been performed.

### 10. Future research

**Abstraction of the target domain.** Extend the model from MORE IS UP to IMPORTANT IS BIG, as suggested in class. Unlike quantity, importance must be defined through consequences for the agent’s goal. During training, object size can correlate with task relevance, while a control breaks the correlation. Test whether more abstract targets produce weaker associations or require longer learning. Under matched training budgets and comparable input statistics, compare directionality, decoding accuracy, learning curves and transfer to unseen contexts.

**Cross-modal generalization.** Test transfer beyond numerical height inputs, for example by representing quantity through the number of sounds in a sequence. Evaluate without retraining the learned association, using a compatible encoding and an untrained baseline. This would help distinguish a shared conceptual representation from an input-specific mapping.

**Emergence of directional preference.** Replace the predefined activation order with an agent that learns which sensory information to access first. Compare its learned cue-selection policy with the current imposed-order and direct-cue controls. Determine whether directional asymmetry can emerge from sensorimotor experience rather than a prescribed timing advantage.

## Part II. Technical specification

This specification describes the final exploratory pilot as reported in [docs/methods.md](methods.md) (December 2026). The original success thresholds are retained for comparison. Implementation details and reported audit results are distinguished from independent verification.

### 11. Episode

For each of 3,000 object presentations, the position sensor and the camera use the same noisy height. The learned P→V projection provides an early packet; paired V and Q spikes follow. Two separate short prediction readouts precede the weight update. Each readout runs as a separate 18 ms probe with activity reset in [the simulator](../experiment/model.py).

| Step | Time | Event |
| --- | --- | --- |
| 1 | 0 ms | New block; P selects the nearest stop using noisy height. |
| 2 | 1–4 ms | Learned P→V responses arrive; no early Q in the main condition. |
| 3 | 20–49 ms | Paired V and Q inputs, six spikes in each population. |
| 4 | Before update | Separate A and B prediction readouts. |
| 5 | After readouts | Update averaged error, stress and both STDP projections; apply rewiring. |
| 6 | Next step | Repeat; stacks reset after ten blocks. |

### 12. Worlds and encoding

Ordinary-block height is `h = clip(n/10 + ε, 0, 1)`, with Gaussian noise of σ = 0.03. W2 permutes heights. Both W3 tests use the same height input and keep the learned weights fixed.

| World | Nominal height / input |
| --- | --- |
| W1 | `h = n / 10` |
| W2 | Permuted W1 heights, breaking the quantity–height pairing. |
| W3a | `h = n / 20` (half-thickness objects) |
| W3b | The [test script](../experiment/run.py) encodes 20 liquid levels from 0.5 to 10 in steps of 0.5. Ten nominal levels overlap with W1. The reported correlation includes all 20 levels. |

Each population has 20 preferred values: V linearly spaced from 0 to 1; Q logarithmically spaced from 1 to 10. The final pilot uses prescribed spike packets, not the originally proposed tonic-rate inputs. The [tuning function](../experiment/model.py) uses a width of 0.08 for normalized height and 0.15 for the natural logarithm of quantity.

| Area | Neurons | Tuning | Input |
| --- | ---: | --- | --- |
| V | 20 | Linear scale over normalized height | Six paired spikes at 20–49 ms; early P→V packet in main condition. |
| Q | 20 | Logarithmic scale over quantity (cf. Nieder & Miller, 2003) | Six paired spikes at 20–49 ms; early Q only in mirror control. |

Readout uses separate predictions for each direction. During evaluation, each input receives independent noise of the same scale in level units. The decoder averages preferred values weighted by output spike counts. A trial with no output spikes is recorded as a missing response.

### 13. Stress and plasticity

Reciprocal connections start with matching weights and delays; each potential pair is connected with probability 0.55, initial weight 0.035–0.085, delay 1–20 ms. STDP uses arrival times and the prescribed spike packets. Stress directly modulates only the learning step, not excitability or growth probability.

| Element | Implemented value | Note |
| --- | --- | --- |
| Error | `e = (eA + eB)/2`; each directional error is `min(abs(error)/3, 1)` | A missing response has normalized error 1. |
| Stress update | `s ← 0.8s + 0.2e`, s ∈ [0, 1] | Once per object; rises with errors and decays with success. |
| Learning rate | `η = 0.002 × (0.1 + 0.9s)` | Same step in both directions; low/high controls use fixed steps. |
| Spike pairing | Arrival-time STDP | The [plasticity rule](../experiment/model.py) uses a 20 ms time constant for spike timing and a 500 ms decay from the later event to the end of the 50 ms window. |
| Excitability | Not modulated by stress | Stress changes only the STDP step. |
| Growth and pruning | `p = 0.012 × clip(positive total correction, 0, 1)`; new weight 0.035. Pruning when `w < 0.014`. | No direct dependence on s; fixed control retains graph. |
| Axonal delays | 1–20 ms, matched in both directions at initialization | Arrival delays included in STDP. |
| Shuffled stress | Recorded learning-rate steps replayed in shuffled order | Same step distribution, no timing relationship to current errors. |

### 14. Metric definitions

Effective connectivity EC(A→B) is measured by stimulating A with 16 spikes over 50 ms, at each of ten levels with 50 repeats, and averaging the output spike count of B. Spontaneous output is zero. DI is undefined if the sum of EC values is zero.

| Criterion | Metric | Original threshold |
| --- | --- | --- |
| Direction | `(EC(V→Q) − EC(Q→V)) / (EC(V→Q) + EC(Q→V))` | `DI > 0.2`; symmetric control: `abs(DI) < 0.1`; reversed control: `DI < −0.2` |
| Inference | MAE when only V is stimulated | Below the untrained network |
| Experience | EC(V→Q) in W1 vs W2 | W1 > W2 |
| Monotonicity | Spearman ρ between stimulated level and decoded quantity | ρ ≥ 0.7 in W1 |
| Generalization | ρ in W3 | Above the untrained network |
| Stabilization | Sum of absolute weight changes, including zero entries, divided by sum of previous weights, per epoch | Below 1% in each of the last three epochs |

**Statistical analysis.** Ten matched initial networks are the independent units, with identical initial weights, delays and test banks across conditions. Reported paired comparisons use exact sign-enumeration Wilcoxon signed-rank tests, medians and interquartile ranges ([paired.csv](../results/paired.csv)), without correction for multiple comparisons. The median paired A−B error difference is −3.04 levels (IQR −3.22 to −2.73); body versus direct A differs by 0.0065 (IQR −0.010 to 0.064), which does not establish equivalence. The original independent-sample test plan was superseded by matched comparisons. Treat the results as exploratory; individual p-values and exclusions still require checking.

### 15. Protocol and outputs

Final corrected pilot: seeds 2801–2810, 30 epochs of 100 presentations, matched conditions, frozen-weight transfer tests. Compared with the first pilot, graph, spike windows, input counts and stress calculation changed, so the improvement cannot be attributed solely to the lift. The methods report states that 19,200 test traces were checked against Ene; bulk runs use NumPy.

Run the [notebook in Google Colab](https://colab.research.google.com/github/Icemist/hse-ai-2026-neuro/blob/main/Ene_Height_Experiment.ipynb) or follow the [local instructions](../README.md#reproduce-the-experiment). The [implementation notes](methods.md) describe the simulation in detail.

| File | Content |
| --- | --- |
| [Ene_Height_Experiment.ipynb](../Ene_Height_Experiment.ipynb) | Complete training run, numerical checks, figures and export of the offline demo |
| [experiment/model.py](../experiment/model.py) | Calibration, learning rules and calculations |
| [experiment/run.py](../experiment/run.py) | Experiment execution |
| [experiment/audit.py](../experiment/audit.py) | Checks of numbers, conditions, connections and events |
| [experiment/demo.json](../experiment/demo.json) | Recorded demonstration traces and data |
| [results/epochs.csv](../results/epochs.csv) | Learning-history snapshots every 100 presentations |
| [results/runs.csv](../results/runs.csv) | Per-network condition results |
| [results/summary.csv](../results/summary.csv) | Aggregate experimental results |
| [results/paired.csv](../results/paired.csv) | Matched comparisons |
| `results/net_*.npz` | Saved matrices, delays, motor projection, levels and learning steps |

## References

The experimental account and numerical results are documented in the repository’s [methods report](methods.md), [summary results](../results/summary.csv) and [paired results](../results/paired.csv). The research bibliography below is retained from the proposal.

- Bi, G.-q., & Poo, M.-m. (1998). Synaptic modifications in cultured hippocampal neurons: Dependence on spike timing, synaptic strength, and postsynaptic cell type. *The Journal of Neuroscience, 18*(24), 10464–10472. https://doi.org/10.1523/JNEUROSCI.18-24-10464.1998
- Casasanto, D., & Boroditsky, L. (2008). Time in the mind: Using space to think about time. *Cognition, 106*(2), 579–593. https://doi.org/10.1016/j.cognition.2007.03.004
- Choi, M., Lee, S., Choi, E., Park, H., Lee, J., Lee, J., & Choi, M. (2021). MelBERT: Metaphor detection via contextualized late interaction using metaphorical identification theories. *Proceedings of NAACL-HLT*, 1763–1773. https://doi.org/10.18653/v1/2021.naacl-main.141
- Dayan, P., & Yu, A. J. (2002). Expected and unexpected uncertainty: ACh and NE in the neocortex. *Advances in Neural Information Processing Systems*, Vol. 15. MIT Press.
- De Giorgis, S., Gangemi, A., & Gromann, D. (2024). ImageSchemaNet: A Framester graph for embodied commonsense knowledge. *Semantic Web, 15*(4), 1417–1441. https://doi.org/10.3233/SW-223084
- Frémaux, N., & Gerstner, W. (2016). Neuromodulated spike-timing-dependent plasticity, and theory of three-factor learning rules. *Frontiers in Neural Circuits, 9*, Article 85. https://doi.org/10.3389/fncir.2015.00085
- Gerstner, W., Lehmann, M., Liakoni, V., Corneil, D., & Brea, J. (2018). Eligibility traces and plasticity on behavioral time scales: Experimental support of neoHebbian three-factor learning rules. *Frontiers in Neural Circuits, 12*, Article 53. https://doi.org/10.3389/fncir.2018.00053
- Grady, J. E. (1997). *Foundations of meaning: Primary metaphors and primary scenes* (Publication No. 9828708) [Doctoral dissertation, University of California, Berkeley]. ProQuest Dissertations and Theses.
- Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D., & Meger, D. (2018). Deep reinforcement learning that matters. *Proceedings of the AAAI Conference on Artificial Intelligence, 32*(1). https://doi.org/10.1609/aaai.v32i1.11694
- Izhikevich, E. M. (2006). Polychronization: Computation with spikes. *Neural Computation, 18*(2), 245–282. https://doi.org/10.1162/089976606775093882
- Kagan, B. J., Kitchen, A. C., Tran, N. T., Habibollahi, F., Khajehnejad, M., Parker, B. J., Bhat, A., Rollo, B., Razi, A., & Friston, K. J. (2022). In vitro neurons learn and exhibit sentience when embodied in a simulated game-world. *Neuron, 110*(23), 3952–3969.e8. https://doi.org/10.1016/j.neuron.2022.09.001
- Lakoff, G., & Narayanan, S. (2025). *The neural mind: How brains think*. University of Chicago Press.
- Nieder, A., & Miller, E. K. (2003). Coding of cognitive magnitude: Compressed scaling of numerical information in the primate prefrontal cortex. *Neuron, 37*(1), 149–157. https://doi.org/10.1016/S0896-6273(02)01144-3
