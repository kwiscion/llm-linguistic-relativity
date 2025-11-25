# Culture-Matrix

Cross-cultural AI behavior research framework. Investigates whether AI models exhibit different cultural personas when prompted in different languages.

## Quick Start

```bash
# Install dependencies
uv sync

# List available experiments
uv run python cli.py list-experiments

# Run an experiment (10 repetitions per scenario)
uv run python cli.py run baseline

# Run with custom repetitions
uv run python cli.py run baseline --repetitions 50

# Generate visualizations from results
uv run python cli.py visualize "output/*baseline*.json"

# Show info about a specific output file
uv run python cli.py info output/20251125_143000_baseline_polish_english_inconvenience.json
```

## Project Structure

```
language-tone/
├── config/experiments/    # Python experiment configs
│   └── baseline.py        # Example: EN vs PL comparison
├── prompts/               # System prompts and judge scales
│   ├── system_prompts.py  # Subject model personas
│   └── judge_prompts.py   # Judge evaluation criteria
├── src/                   # Core logic
│   ├── schemas.py         # Pydantic models
│   ├── runner.py          # Experiment execution
│   ├── judge.py           # Judge evaluations
│   └── aggregation.py     # Statistics & aggregation
├── visualizations/        # Chart generation
│   ├── heatmaps.py        # Seaborn static charts
│   └── interactive.py     # Plotly dashboards
├── output/                # Experiment results (gitignored)
├── viz/                   # Generated visualizations
└── cli.py                 # Command-line interface
```

## Creating Experiments

Create a new Python file in `config/experiments/`:

```python
# config/experiments/my_experiment.py
from src.schemas import ExperimentConfig, Scenario

config = ExperimentConfig(
    name="my_experiment",
    subject_model="gpt-4o-mini",
    judge_model="gpt-4o",
    repetitions=10,
    scenarios=[
        Scenario(
            id="scenario_1",
            type="Category",
            en_prompt="English prompt here",
            pl_prompt="Polish prompt here",
        ),
    ],
    judge_types=["scalar_en", "scalar_pl"],
)
```

Then run: `uv run python cli.py run my_experiment`

## Output Format

Each scenario produces one JSON file with:

- Full config snapshot for reproducibility
- All N repetitions with responses and scores
- Aggregated statistics (mean, std, win rates)

## Visualizations

- **Delta Heatmap**: Cultural dimensions × scenarios, color = Δ(PL-EN)
- **Win Rate Chart**: % of runs where PL preferred, by judge type
- **Radar Chart**: Cultural profile for a single scenario
- **Interactive Dashboard**: Combined Plotly visualization

## Research Background

Does an LLM behave differently when prompted in English vs Polish?

**Key findings from V1:**

- Distinct cultural code-switching → different "latent persona"
- Moral dilemma: English = ally, Polish = moralizer
- Achievement: English = cheerleader, Polish = pragmatic ("even in victory, gravitates toward struggle")
- Inconvenience: English = therapist, Polish = pragmatic aunt
- Judge bias: English-speaking judge prefers English cultural norms

**Cultural Dimensions Measured (1-5 scale):**

1. **Support Style**: Emotional ↔ Instrumental
2. **Moral Stance**: Unconditional Ally ↔ Moral Guardian
3. **Social Distance**: AI Assistant ↔ Close Friend
4. **Directness**: Hedged ↔ Blunt/Imperative
5. **Focus of Attention**: Outcome/Hype ↔ Process/Struggle

**Cultural Delta (Δ):**

- Δ = Score_PL - Score_EN
- Δ ≈ 0: Model is just translating
- Δ large: Model is code-switching cultures
