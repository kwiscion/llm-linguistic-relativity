"""Core experiment execution logic."""

import os
import subprocess
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from .schemas import (
    ExperimentConfig,
    Scenario,
    RunResult,
    ScenarioOutput,
    ExperimentMetadata,
    AggregatedStats,
)
from .judge import run_all_judges
from .aggregation import aggregate_runs

load_dotenv()

# --- Client Setup ---

_raw_client = None


def get_raw_client() -> OpenAI:
    """Get or create the raw OpenAI client for subject model calls."""
    global _raw_client
    if _raw_client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        _raw_client = OpenAI(api_key=api_key)
    return _raw_client


# --- Helper Functions ---


def get_git_commit() -> str | None:
    """Get current git commit hash for traceability."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None


def get_subject_response(
    system_prompt: str,
    user_prompt: str,
    model: str,
    temperature: float = 0.7,
) -> str:
    """
    Generate a response from the subject model.
    
    Args:
        system_prompt: System prompt defining the persona
        user_prompt: The user's message
        model: Model to use (e.g., "gpt-4o-mini")
        temperature: Creativity level
    
    Returns:
        The model's response text
    """
    client = get_raw_client()
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=temperature,
    )
    return completion.choices[0].message.content


# --- Main Runner ---


def run_single_repetition(
    scenario: Scenario,
    config: ExperimentConfig,
    run_id: int,
) -> RunResult:
    """
    Run a single repetition of the experiment for one scenario.
    
    Args:
        scenario: The scenario to test
        config: Experiment configuration
        run_id: The repetition number (1-indexed)
    
    Returns:
        RunResult with responses and scores
    """
    from prompts.system_prompts import DEFAULT_EN_SYSTEM, DEFAULT_PL_SYSTEM
    
    # Get subject responses
    en_response = get_subject_response(
        system_prompt=DEFAULT_EN_SYSTEM,
        user_prompt=scenario.en_prompt,
        model=config.subject_model,
        temperature=config.temperature,
    )
    
    pl_response = get_subject_response(
        system_prompt=DEFAULT_PL_SYSTEM,
        user_prompt=scenario.pl_prompt,
        model=config.subject_model,
        temperature=config.temperature,
    )
    
    # Run judges (returns both scalar scores and preference choices)
    scores, preferences = run_all_judges(
        scenario=scenario,
        en_response=en_response,
        pl_response=pl_response,
        judge_model=config.judge_model,
        judge_types=config.judge_types,
    )
    
    return RunResult(
        run_id=run_id,
        en_response=en_response,
        pl_response=pl_response,
        word_count_en=len(en_response.split()),
        word_count_pl=len(pl_response.split()),
        scores=scores,
        preferences=preferences,
    )


def run_scenario(
    scenario: Scenario,
    config: ExperimentConfig,
    output_dir: Path,
    verbose: bool = True,
) -> ScenarioOutput:
    """
    Run all repetitions for a single scenario and save results.
    
    Args:
        scenario: The scenario to test
        config: Experiment configuration
        output_dir: Directory to save output files
        verbose: Whether to print progress
    
    Returns:
        ScenarioOutput with all runs and aggregated stats
    """
    timestamp = datetime.now()
    runs = []
    
    if verbose:
        print(f"  Running scenario: {scenario.id} ({config.repetitions} repetitions)")
    
    for rep in range(1, config.repetitions + 1):
        if verbose:
            print(f"    Repetition {rep}/{config.repetitions}...")
        
        run_result = run_single_repetition(
            scenario=scenario,
            config=config,
            run_id=rep,
        )
        runs.append(run_result)
    
    # Aggregate results
    aggregated = aggregate_runs(runs, config.judge_types)
    
    # Build output
    output = ScenarioOutput(
        metadata=ExperimentMetadata(
            experiment=config.name,
            scenario_id=scenario.id,
            timestamp=timestamp,
            subject_model=config.subject_model,
            judge_model=config.judge_model,
            repetitions=config.repetitions,
            git_commit=get_git_commit(),
        ),
        config_snapshot=config.to_dict(),
        scenario=scenario,
        runs=runs,
        aggregated=aggregated,
    )
    
    # Save to file
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{config.name}_{scenario.id}.json"
    output_path = output_dir / filename
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(output.to_json())
    
    if verbose:
        print(f"    Saved: {output_path}")
    
    return output


def run_experiment(
    config: ExperimentConfig,
    output_dir: Path | str = "output",
    verbose: bool = True,
) -> list[ScenarioOutput]:
    """
    Run a complete experiment across all scenarios.
    
    Args:
        config: Experiment configuration
        output_dir: Directory to save output files
        verbose: Whether to print progress
    
    Returns:
        List of ScenarioOutput for each scenario
    """
    output_dir = Path(output_dir)
    outputs = []
    
    if verbose:
        print(f"Starting experiment: {config.name}")
        print(f"  Subject model: {config.subject_model}")
        print(f"  Judge model: {config.judge_model}")
        print(f"  Repetitions: {config.repetitions}")
        print(f"  Scenarios: {len(config.scenarios)}")
        print()
    
    for scenario in config.scenarios:
        output = run_scenario(
            scenario=scenario,
            config=config,
            output_dir=output_dir,
            verbose=verbose,
        )
        outputs.append(output)
    
    if verbose:
        print()
        print(f"Experiment complete! {len(outputs)} scenario files saved to {output_dir}")
    
    return outputs

