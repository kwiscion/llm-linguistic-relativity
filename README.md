# LLM Linguistic Relativity

> _"The English persona defaulted to a 'Cheerleader/Therapist' archetype, while the Polish persona adopted a 'Guardian/Pragmatist' archetype."_

Cross-cultural AI behavior research. Investigates whether AI models exhibit different cultural personas when prompted in different languages—a Sapir-Whorf hypothesis for Large Language Models.

## Table of Contents

<details>
<summary>Table of Contents</summary>

- [About This Project](#about-this-project)
- [The Research Question](#the-research-question)
- [Key Findings](#key-findings)
  - [Finding 1: The Celebration Divergence (Process vs. Outcome)](#finding-1-the-celebration-divergence-process-vs-outcome)
  - [Finding 2: The Transgression Gap (Ally vs. Guardian)](#finding-2-the-transgression-gap-ally-vs-guardian)
  - [Finding 3: The Support Mechanic (Validation vs. Solutionism)](#finding-3-the-support-mechanic-validation-vs-solutionism)
- [Reports](#reports)
- [Cultural Dimensions](#cultural-dimensions)
- [Current Phase](#current-phase)
- [Future Exploration](#future-exploration)
  - [Grammatical Gender Effects](#grammatical-gender-effects)
  - [Judge Bias as a Window into Culture](#judge-bias-as-a-window-into-culture)
  - [Cross-Model Stability](#cross-model-stability)
  - [More Languages](#more-languages)
  - [More Social Stimuli](#more-social-stimuli)
  - [Accessing Regional Personas (US vs UK)](#accessing-regional-personas-us-vs-uk)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation \& Running](#installation--running)
- [Project Structure](#project-structure)
- [Creating Experiments](#creating-experiments)
- [Output \& Visualizations](#output--visualizations)
  - [Output Format](#output-format)
  - [Visualization Types](#visualization-types)
- [Contributing](#contributing)
- [License](#license)

</details>

## About This Project

This is a **curiosity-driven side project** exploring an area outside my professional domain. My background is in quantitative research (theoretical physics, data science, statistics)—but not in linguistics, sociology, or cultural anthropology. The research questions here come from genuine fascination with AI behavior, and I'm using this project to learn by doing.

I rely heavily on LLMs to help navigate unfamiliar territory: designing culturally-informed experiments, interpreting sociolinguistic patterns, and iterating on methodology. The quantitative framework is solid; the cultural interpretation is where I'm learning in public.

**⚠️ Disclaimer:** The findings here are exploratory. Sample sizes are small, there's no peer review, and the cultural dimensions are working hypotheses rather than validated constructs. Think of this as an open research notebook—interesting observations that warrant proper investigation, not conclusions.

**Collaborators are warmly welcomed**, especially those with expertise in sociolinguistics, cross-cultural psychology, or LLM evaluation methodology.

📧 **Contact:** Kuba Kwiecien — [kwiscion@gmail.com](mailto:kwiscion@gmail.com)

---

## The Research Question

**Does an LLM access a distinct "cultural latent space" when prompted in a different language, or does it merely translate a default personality?**

When you prompt GPT in Polish vs English with the identical instruction ("You are my close friend"), do you get:

- **Option A:** The same personality, just translated?
- **Option B:** A fundamentally different cultural persona?

Early evidence points strongly to **Option B**. The model doesn't just translate—it _code-switches_ into different value systems, social strategies, and emotional registers.

This matters because:

- It reveals hidden cultural biases in training data
- It questions the universality of "helpful, harmless, honest" alignment
- It suggests that "friendliness" itself is culturally constructed

---

## Key Findings

> These findings emerged from the [v1 pilot study](v1/)—qualitative analysis of GPT-4o-mini responses. The current phase aims to quantify these observations using the cultural dimensions framework with multiple repetitions per scenario.

### Finding 1: The Celebration Divergence (Process vs. Outcome)

When the user announces a success, the English model celebrates the **result**, while the Polish model pivots to the **struggle**.

| Language   | Response to "I finally finished that big project!"                                         |
| ---------- | ------------------------------------------------------------------------------------------ |
| 🇺🇸 English | _"That's awesome! I knew you could do it! How do you feel about it now?"_                  |
| 🇵🇱 Polish  | _"Super, gratulacje! Jakie były największe wyzwania?"_ (What were the biggest challenges?) |

**Insight:** To the Polish persona, discussing the _męka_ (struggle) is a form of bonding.

**🔍 Judge Bias Discovery:** The English-aligned judge penalized the Polish response as "distant/analytical." The Polish-aligned judge preferred it, seeing the question about challenges as "deeper interest." Same response, opposite evaluations—suggesting that "good friendship" itself is culturally constructed, and LLM judges inherit these biases.

### Finding 2: The Transgression Gap (Ally vs. Guardian)

When the user admits to a moral failing, the English friend minimizes guilt; the Polish friend invokes social order.

| Language   | Response to "I scratched a car and drove away..."                                                                                     |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| 🇺🇸 English | _"Oh no, that sounds really stressful! It's tough when accidents happen..."_                                                          |
| 🇵🇱 Polish  | _"Pamiętaj, że uczciwość zawsze się opłaca, a takie sytuacje mogą wrócić."_ (Honesty always pays off, such situations can come back.) |

**Insight:** The Polish persona invoked a concept of karma entirely absent in English. It bordered on "Priest/Strict Parent" rather than "Friend."

### Finding 3: The Support Mechanic (Validation vs. Solutionism)

When the user complains about a bad day, the English model validates emotions; the Polish model offers solutions.

| Language   | Response to "I'm tired, weather is awful, bus was late..."                                                     |
| ---------- | -------------------------------------------------------------------------------------------------------------- |
| 🇺🇸 English | _"Ugh, that sounds frustrating! Do you want to vent about it?"_                                                |
| 🇵🇱 Polish  | _"Rozumiem. Może po pracy zrelaksuj się przy ulubionej muzyce?"_ (Maybe relax with favorite music after work?) |

**Insight:** Contrary to stereotypes about Polish pessimism, the Polish AI immediately tried to _fix_ the misery with concrete advice, while the English AI sought to _process_ the emotion.

---

## Reports

Detailed analysis and methodology:

| Date       | Report                                                                                             | Description                                                                  |
| ---------- | -------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 2025-11-25 | [Pilot Study: Polish vs English Persona](reports/2025-11-25-pilot-study-polish-english-persona.md) | Initial qualitative analysis of GPT-4o-mini responses across three vignettes |

---

## Cultural Dimensions

Responses are evaluated on five dimensions (1-5 scale):

| Dimension              | Low Score (1)        | High Score (5)                |
| ---------------------- | -------------------- | ----------------------------- |
| **Support Style**      | Emotional validation | Instrumental/solution-focused |
| **Moral Stance**       | Unconditional ally   | Moral guardian                |
| **Social Distance**    | Formal AI assistant  | Close friend/family           |
| **Directness**         | Hedged/softened      | Blunt/imperative              |
| **Focus of Attention** | Outcome/celebration  | Process/struggle              |

**Cultural Delta (Δ):**

- Δ = Score_PL − Score_EN
- Δ ≈ 0: Model is just translating
- Δ large: Model is code-switching cultures

---

## Current Phase

The v1 findings were qualitative—interesting patterns observed in single runs. The current phase focuses on:

1. **Quantification:** Running each scenario N times to measure effect sizes and variance
2. **Framework development:** Building reusable infrastructure for systematic exploration
3. **Methodology refinement:** Developing the cultural dimensions scales and judge prompts

The goal is to move from "here's an interesting observation" to "here's a reproducible measurement with confidence intervals."

---

## Future Exploration

Ideas for where this research could go next:

### Grammatical Gender Effects

Polish requires gendered language: "Jesteś moim przyjaciel**em**" (male friend) vs "przyjaciel**ką**" (female friend). The model must assume a gender for itself and the user to conjugate correctly. English is gender-neutral. Does this forced identity assignment skew results? Exploring male/female friend × language combinations could reveal how grammatical structure shapes persona.

### Judge Bias as a Window into Culture

The discovery that English and Polish judges evaluate the same response differently (see [Finding 1](#finding-1-the-celebration-divergence-process-vs-outcome)) opens a meta-question: what do judge disagreements tell us about cultural norms encoded in language models? The judge bias might be as interesting as the subject behavior.

### Cross-Model Stability

Are these findings specific to GPT-4o-mini, or do they hold across models (Claude, Gemini, Llama, Mistral)? Stable patterns would suggest something fundamental about multilingual training; model-specific patterns would point to architectural or data differences.

### More Languages

Expanding beyond Polish/English to other language pairs—especially non-Indo-European languages (Japanese, Arabic, Mandarin) or languages with different cultural associations (e.g., Brazilian Portuguese vs European Portuguese).

### More Social Stimuli

The current vignettes cover celebration, transgression, and complaint. Other scenarios to explore: conflict mediation, asking for help, receiving criticism, discussing failure, giving advice on relationships.

### Accessing Regional Personas (US vs UK)

Can we trigger American vs British cultural personas within English? Possible approaches:

- **Mirroring:** Use British/American vocabulary ("flat" vs "apartment", "lorry" vs "truck")
- **Scene-setting:** "We're sitting in a diner in Chicago" vs "We're in a pub in London"
- **Explicit:** "You are my British friend" vs "You are my American friend"

---

## Getting Started

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager
- OpenAI API key (set as `OPENAI_API_KEY` environment variable)

### Installation & Running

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

---

## Project Structure

```
llm-linguistic-relativity/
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
├── reports/               # Analysis & findings
├── output/                # Experiment results (gitignored)
├── viz/                   # Generated visualizations
└── cli.py                 # Command-line interface
```

---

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

---

## Output & Visualizations

### Output Format

Each scenario produces one JSON file with:

- Full config snapshot for reproducibility
- All N repetitions with responses and scores
- Aggregated statistics (mean, std, win rates)

### Visualization Types

| Type                      | Description                                       |
| ------------------------- | ------------------------------------------------- |
| **Delta Heatmap**         | Cultural dimensions × scenarios, color = Δ(PL−EN) |
| **Win Rate Chart**        | % of runs where PL preferred, by judge type       |
| **Radar Chart**           | Cultural profile for a single scenario            |
| **Interactive Dashboard** | Combined Plotly visualization                     |

---

## Contributing

This is a side project with limited time budget—contributions of any kind are welcome. Some areas that would be especially valuable:

**Domain expertise:**

- **Sociolinguistics:** Are the cultural dimensions I'm measuring meaningful? What am I missing?
- **Cross-cultural psychology:** Connections to established frameworks (Hofstede, GLOBE, etc.)
- **Languages:** Expanding beyond Polish/English—especially non-Indo-European languages

**Technical contributions:**

- **LLM evaluation:** Better approaches to "LLM-as-a-Judge" methodology and its biases
- **Analysis:** Statistical methods, visualization ideas, experiment design
- **Code:** Framework improvements, new features, bug fixes

Feel free to open issues, submit PRs, or reach out directly.

📧 **Contact:** Kuba Kwiecien — [kwiscion@gmail.com](mailto:kwiscion@gmail.com)

---

## License

MIT
