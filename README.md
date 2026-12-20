<div align="center">

# MORE IS UP in a Spiking Neural Network

### Learning a height–quantity association without language

**HSE University · Introduction to Neurocognitive Computing · 2026**

Alexey Voronov & Daria Marysheva

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Icemist/hse-ai-2026-neuro/blob/main/Ene_Height_Experiment.ipynb)

[Project overview](OVERVIEW.md) · [Full research report](docs/PROJECT_REPORT.md) · [English slides](presentation/ene-height.pptx) · [Interactive demonstration](index.html)

</div>

> **Research question:** Can the timing of neural activity make the association between height and quantity stronger in one direction, without language?

When we stack blocks, their number and total height increase together. This recurring experience motivates the primary conceptual metaphor **MORE IS UP**, as in “prices go up”. We investigate a possible neural learning mechanism behind this association, not the spontaneous emergence of a linguistic metaphor.

| Motor calibration | Associative learning | Evaluation |
| :---: | :---: | :---: |
| 480 lift movements | 3,000 block presentations | 10 matched initial networks |

*Exploratory computational pilot · Initial draft: November 2026 · Results updated: December 2026*

## Start here

| Resource | What you will find |
| --- | --- |
| 📖 **[Project overview](OVERVIEW.md)** | A concise, non-technical introduction to the research question, hypotheses, methods and conclusions. Recommended for peer review. |
| 📄 **[Full project report](docs/PROJECT_REPORT.md)** | Research background, experimental design, evaluation, results, limitations, technical specification and future research. |
| **[Run the experiment in Google Colab](https://colab.research.google.com/github/Icemist/hse-ai-2026-neuro/blob/main/Ene_Height_Experiment.ipynb)** | Select **Runtime → Run all** on a CPU. Train all ten networks, verify the results and explore the figures. [View the executed notebook](Ene_Height_Experiment.ipynb) on GitHub. |
| 🖥️ **[Interactive demonstration](index.html)** | A visual replay of the lift, neural activity and learned responses. On GitHub, select **Download raw file** and open the saved HTML in a browser. The demo works offline without Python. |

[Пошаговое руководство на русском](docs/guide-ru.md)

## How the experiment works

```mermaid
flowchart TD
    CAL["1. Motor calibration<br/>480 lift movements<br/>Learn position → height"]:::cal
    EARLY["Early height cue<br/>V · 1–4 ms"]:::height
    PAIR["Correlated experience<br/>Height V + quantity Q<br/>20–49 ms"]:::pair
    LEARN["2. Associative learning<br/>3,000 block presentations<br/>STDP updates V ↔ Q"]:::learn
    TEST["3. Frozen-weight evaluation<br/>Early cue disabled"]:::test
    A["V → Q<br/>Predict number of blocks"]:::height
    B["Q → V<br/>Predict stack height"]:::qty

    CAL --> EARLY
    EARLY --> LEARN
    PAIR --> LEARN
    LEARN --> TEST
    TEST --> A
    TEST --> B

    classDef cal fill:#e0e7ff,stroke:#4f46e5,color:#312e81,stroke-width:2px
    classDef height fill:#dbeafe,stroke:#2563eb,color:#1e3a8a,stroke-width:2px
    classDef pair fill:#fef3c7,stroke:#d97706,color:#78350f,stroke-width:2px
    classDef learn fill:#ede9fe,stroke:#7c3aed,color:#4c1d95,stroke-width:2px
    classDef test fill:#dcfce7,stroke:#16a34a,color:#14532d,stroke-width:2px
    classDef qty fill:#ffedd5,stroke:#ea580c,color:#7c2d12,stroke-width:2px
```

- **V (verticality)** and **Q (quantity)** are predefined populations of 20 spiking neurons each.
- During training, the calibrated lift provides an early height cue. Height and quantity are then presented together; spike-timing-dependent plasticity (STDP) modifies both projections.
- During evaluation, learning and the early cue are switched off. Each prediction direction is tested separately.

## What we found

**The order of neural activation matters.** Earlier height activation favored predictions of quantity; earlier quantity activation reversed the advantage. Without an early cue, the directional index was close to zero.

| Experimental condition | Height → quantity MAE ↓ | Quantity → height MAE ↓ | Direction index |
| --- | ---: | ---: | ---: |
| Initial network | 2.83 | 2.51 | −0.005 |
| 🔵 **Early height (main)** | **1.44** | 4.47 | **+0.472** |
| No early cue | 3.79 | 3.70 | +0.005 |
| Early cue moved to joint input | 4.05 | 3.66 | +0.001 |
| 🟠 **Early quantity (reversed)** | 4.64 | **1.33** | **−0.502** |
| Direct early height (without lift) | 1.38 | 4.63 | +0.500 |

Values are medians across ten matched initial networks. Mean absolute error (MAE) is calculated on responding trials: blocks for quantity and standard block-height levels for height. Main-condition response coverage was 100% and 95%, respectively. The direction index measures relative effective connectivity (positive favors V → Q; negative favors Q → V), not prediction accuracy.

### Hypothesis outcomes

| Research hypothesis | Outcome | Key evidence |
| --- | --- | --- |
| H1 · Correlated experience | 🟡 Partially supported | Quantity error: 1.44 vs 2.53 blocks with shuffled pairs; the original connectivity criterion was not met. |
| H2 · Directionality | 🟢 Timing prediction supported | Reversing the early cue reversed the directional preference in all ten matched runs. |
| H3 · Stress-regulated learning | 🔴 Not supported as formulated | 0/10 dynamic-stress runs stabilized vs 8/10 low-rate baseline runs; shuffled stress and a constant high rate gave similar decoding errors. |
| H4 · Generalization | 🟢 Ordinal transfer supported | Rank correlation improved to 0.74 for thinner blocks and 0.89 for encoded liquid levels. Accurate counting of unfamiliar objects was not established. |

> **Interpretation.** Controlled timing can produce directional asymmetry in this model. A direct early height cue produces a similar effect, so motor calibration is not necessary in this setup. Height-to-quantity prediction improved while the reverse prediction deteriorated. The model does not autonomously choose the early cue or learn concepts from scratch.

See the [full report](docs/PROJECT_REPORT.md) for all control conditions, evaluation criteria, limitations and directions for further research, including IMPORTANT IS BIG and cross-modal transfer.

## Repository structure

```text
hse-ai-2026-neuro/
├── README.md              # Project entry point
├── OVERVIEW.md            # Peer-review overview
├── Ene_Height_Experiment.ipynb  # Executable experiment with figures
├── docs/
│   ├── PROJECT_REPORT.md  # Research report and technical specification
│   ├── methods.md         # Implementation notes
│   └── guide-ru.md        # Demo and reproduction guide in Russian
├── experiment/            # Model, experiment runner and audit
├── results/               # Recorded results and saved networks
├── presentation/          # Presentation materials
├── web/                   # Browser demo resources
├── index.html             # Interactive browser demonstration
└── requirements.txt       # Python dependencies
```

## Implementation and reproduction

The model is implemented in Python using Ene and NumPy. The browser demo plays recorded results; it does not train the network.

| Resource | Description |
| --- | --- |
| [Methods](docs/methods.md) | Detailed experimental procedures and controls |
| [Ene](experiment/ene.py) · [Model](experiment/model.py) · [Runner](experiment/run.py) · [Audit](experiment/audit.py) | Simulation, execution and validation code |
| [Summary](results/summary.csv) · [Individual runs](results/runs.csv) · [Paired comparisons](results/paired.csv) | Experimental results |
| [Learning history](results/epochs.csv) | Recorded learning curves |
| [Slides](presentation/ene-height.pdf) · [PowerPoint](presentation/ene-height.pptx) | 13 slides in English. PowerPoint includes four animations and speaking notes for both presenters. The PDF is a static copy. |
| [Projector demo](presentation/index.html) · [Speaking notes](presentation/talk.md) | Widescreen replay and draft script in Russian |
| [Defense FAQ](presentation/faq.md) · [Printable PDF](presentation/faq.pdf) | 24 questions and answers in Russian and English |

### Reproduce the experiment

**In Google Colab**

[Open the notebook](https://colab.research.google.com/github/Icemist/hse-ai-2026-neuro/blob/main/Ene_Height_Experiment.ipynb) and select **Runtime → Run all**. The notebook downloads the [versioned source](https://github.com/Icemist/hse-ai-2026-neuro/tree/af36f883e677ceb3e15ccf82aa2ab901aa63ee64/experiment) into a temporary directory, trains from scratch and compares the new results with the four reference tables. The last cell creates `Ene_results.zip` in the Colab Files pane. It contains the trained weights, tables, recorded traces and an offline HTML demo.

**On your computer**

We used Python 3.12 and NumPy 2.3.5. Run the commands from the repository root in a virtual environment. To check the saved results, install the [dependency](requirements.txt) and run the audit. It recalculates the paired comparisons in `results/paired.csv`.

```bash
python -m pip install -r requirements.txt
python experiment/audit.py
```

To repeat training, check the results and rebuild both demos, run the following commands. They overwrite the saved results, `experiment/demo.json` and both HTML pages.

```bash
python experiment/run.py --jobs 4
python experiment/audit.py
python web/build.py
python presentation/build_demo.py
```

Use `--jobs 1` to run on a single worker. The full run checks 19,200 spike traces against Ene. If you only edit the [browser template](web/page.html) or the [projector template](presentation/template.html), run the corresponding build script to reuse the recorded results.

## Team

| Author | Contribution |
| --- | --- |
| **Alexey Voronov** | Computational model, simulator integration, implementation, experiment execution, validation and interactive demonstration. |
| **Daria Marysheva** | Literature review, research design, hypothesis formalization, technical specification, evaluation methodology, interpretation and research documentation. |

Both authors contributed to the research project and its presentation.
