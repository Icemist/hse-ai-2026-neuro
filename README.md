# MORE IS UP in a Spiking Neural Network

**HSE University · Introduction to Neurocognitive Computing · 2026**  
Alexey Voronov and Daria Marysheva

When objects are stacked, both their number and the height of the pile increase. A similar association appears in expressions such as “prices go up”. Our project explores whether the timing of neural signals can make a learned association between height and quantity stronger in one direction than the other.

## Start here

| Resource | What you will find |
| --- | --- |
| **[Project overview](OVERVIEW.md)** | A short, accessible introduction for peer review: research problem, hypotheses, methods, results and limitations. Start here if you are new to the project. |
| **[Full project report](docs/PROJECT_REPORT.md)** | Research background, experimental design, evaluation, analysis, technical specification and future research. |
| **[Interactive demonstration](index.html)** | A browser-based illustration of the recorded experiment. Download and open the HTML file locally to interact with it; no Python installation is required. GitHub's file viewer itself displays the source. |

## Main result

In ten matched initial networks, an early height signal produced more accurate quantity predictions from height than height predictions from quantity. Reversing the cue order reversed the advantage. A direct early height signal without the simulated lift produced a similar effect.

This supports a timing-based explanation of directional asymmetry in the model. It does **not** establish that the agent independently learns which concept to process first, that motor experience is necessary, or that a conceptual metaphor emerges from scratch.

## Repository structure

```text
hse-ai-2026-neuro/
├── README.md                 # Project entry point
├── OVERVIEW.md               # Peer-review overview
├── docs/
│   ├── PROJECT_REPORT.md     # Research report and technical specification
│   └── methods.md            # Detailed implementation notes
├── experiment/               # Model, simulator, experiment runner and audit
├── results/                  # Recorded results and saved networks
├── presentation/             # Presentation and demonstration materials
├── web/                      # Browser demo resources
├── index.html                # Standalone browser demonstration
└── requirements.txt          # Python dependencies
```

## Branches

| Branch | Purpose |
| --- | --- |
| `main` | Intended stable, consolidated version for the instructor and peer reviewers after integration. |
| `feature/ene-height` | Implementation and experimental materials for the final height-experience pilot, including the simulation, results and demo. |
| `docs/research-report` (proposed, temporary) | Research documentation, peer-review overview and README updates, based on `feature/ene-height`. |

Documentation changes should be developed on a short-lived branch based on `feature/ene-height` and merged into it before the complete project is integrated into `main`. Until integration, use the implementation branch to access the complete project. Readers do not need to switch branches after the final merge.

## Technical resources

For readers interested in the implementation and reproducibility:

- [Methods and implementation notes](docs/methods.md)
- [Computational model](experiment/model.py), [experiment runner](experiment/run.py), [audit script](experiment/audit.py)
- [Aggregate results](results/summary.csv), [per-network results](results/runs.csv), [paired comparisons](results/paired.csv)
- [Learning history](results/epochs.csv)
- [Presentation materials](presentation/)

### Reproduction

The model is implemented in Python using Ene and NumPy. The browser demo plays recorded results; it does not train the network. The dependencies are listed in [requirements.txt](requirements.txt).

<!-- Integration note: insert the original README reproduction commands here, preserving their headings and links, before committing. The existing commands have not been independently retrieved or verified. -->

## Team and contributions

| Author | Contribution |
| --- | --- |
| Alexey Voronov | Computational model, simulator integration, implementation, experiment execution, validation and interactive demonstration. |
| Daria Marysheva | Literature review, research design, hypothesis formalization, technical specification, evaluation methodology, interpretation and research documentation. |

Both authors contributed to the research project and its presentation.
