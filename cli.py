"""CLI interface for the Culture-Matrix experiment framework."""

import glob
import importlib.util
import sys
from pathlib import Path
from typing import Optional

import typer

app = typer.Typer(
    name="culture-matrix",
    help="Culture-Matrix: Cross-cultural AI behavior research framework",
    add_completion=False,
)


def load_experiment_config(experiment_name: str):
    """
    Dynamically load an experiment configuration from config/experiments/.
    
    Args:
        experiment_name: Name of the experiment (without .py extension)
    
    Returns:
        ExperimentConfig object
    """
    config_path = Path("config/experiments") / f"{experiment_name}.py"
    
    if not config_path.exists():
        typer.echo(f"Error: Experiment config not found: {config_path}", err=True)
        raise typer.Exit(1)
    
    # Dynamically import the module
    spec = importlib.util.spec_from_file_location(experiment_name, config_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[experiment_name] = module
    spec.loader.exec_module(module)
    
    if not hasattr(module, "config"):
        typer.echo(f"Error: {config_path} must define a 'config' variable", err=True)
        raise typer.Exit(1)
    
    return module.config


@app.command()
def run(
    experiment: str = typer.Argument(..., help="Name of the experiment config (e.g., 'baseline')"),
    output_dir: Path = typer.Option(Path("output"), "--output-dir", "-o", help="Output directory"),
    repetitions: Optional[int] = typer.Option(None, "--repetitions", "-n", help="Override number of repetitions"),
    verbose: bool = typer.Option(True, "--verbose/--quiet", "-v/-q", help="Print progress"),
):
    """
    Run an experiment and save results to output files.
    
    Each scenario produces one JSON file with all repetitions and aggregated stats.
    """
    from src.runner import run_experiment
    
    typer.echo(f"Loading experiment: {experiment}")
    config = load_experiment_config(experiment)
    
    # Override repetitions if specified
    if repetitions is not None:
        config = config.model_copy(update={"repetitions": repetitions})
    
    typer.echo(f"Running experiment: {config.name}")
    typer.echo(f"  Scenarios: {len(config.scenarios)}")
    typer.echo(f"  Repetitions: {config.repetitions}")
    typer.echo()
    
    outputs = run_experiment(config, output_dir=output_dir, verbose=verbose)
    
    typer.echo()
    typer.echo(typer.style("Experiment complete!", fg=typer.colors.GREEN, bold=True))
    typer.echo(f"  Output files: {len(outputs)}")
    typer.echo(f"  Directory: {output_dir}")


@app.command()
def visualize(
    input_files: list[str] = typer.Argument(..., help="JSON files or glob pattern (e.g., 'output/*baseline*.json')"),
    output_dir: Path = typer.Option(Path("viz"), "--output-dir", "-o", help="Output directory for visualizations"),
    format: str = typer.Option("both", "--format", "-f", help="Output format: 'static', 'interactive', or 'both'"),
):
    """
    Generate visualizations from experiment output files.
    
    Creates heatmaps, bar charts, and interactive dashboards.
    
    Usage:
        # Single pattern (use quotes on Windows):
        python cli.py visualize "output/*.json"
        
        # Multiple files (shell expands the glob):
        python cli.py visualize output/file1.json output/file2.json
    """
    from src.aggregation import aggregate_multiple_scenarios, load_scenario_outputs
    from visualizations.heatmaps import (
        create_delta_heatmap,
        create_comparison_bar_chart,
        create_radar_chart,
        create_radar_charts_by_scenario,
        create_comparison_bar_charts_by_scenario,
    )
    from visualizations.interactive import create_preference_chart, create_interactive_dashboard, create_interactive_heatmap
    
    # Handle both: shell-expanded files OR a glob pattern
    files = []
    for pattern in input_files:
        if '*' in pattern or '?' in pattern:
            # It's a glob pattern - expand it
            files.extend(glob.glob(pattern))
        elif Path(pattern).exists():
            # It's an actual file
            files.append(pattern)
        else:
            # Try as glob pattern anyway (might be escaped on Windows)
            expanded = glob.glob(pattern)
            if expanded:
                files.extend(expanded)
            else:
                typer.echo(f"Warning: File not found: {pattern}", err=True)
    
    if not files:
        typer.echo(f"Error: No matching JSON files found", err=True)
        raise typer.Exit(1)
    
    # Remove duplicates while preserving order
    files = list(dict.fromkeys(files))
    
    typer.echo(f"Found {len(files)} output files")
    
    # Load and aggregate data
    outputs = load_scenario_outputs(files)
    aggregated = aggregate_multiple_scenarios(outputs)
    
    typer.echo(f"Scenarios: {aggregated['scenarios']}")
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate visualizations
    if format in ("static", "both"):
        typer.echo("\nGenerating static visualizations...")
        
        # Overview charts (all scenarios combined)
        create_delta_heatmap(aggregated, output_dir / "heatmap.png")
        create_comparison_bar_chart(aggregated, output_dir / "dimension_bars_overview.png")
        
        # Per-scenario charts with 3 panels (Overall, EN Judge, PL Judge)
        if aggregated["scenarios"]:
            typer.echo("  Creating per-scenario radar charts (3 panels each)...")
            create_radar_charts_by_scenario(aggregated, output_dir=output_dir)
            
            typer.echo("  Creating per-scenario bar charts (3 panels each)...")
            create_comparison_bar_charts_by_scenario(aggregated, output_dir=output_dir)
    
    if format in ("interactive", "both"):
        typer.echo("\nGenerating interactive visualizations...")
        create_preference_chart(aggregated, output_dir / "preferences.html")
        create_interactive_heatmap(aggregated, output_dir / "heatmap_interactive.html")
        create_interactive_dashboard(aggregated, output_dir / "dashboard.html")
    
    typer.echo()
    typer.echo(typer.style("Visualizations complete!", fg=typer.colors.GREEN, bold=True))
    typer.echo(f"  Output directory: {output_dir}")


@app.command("list-experiments")
def list_experiments():
    """
    List all available experiment configurations.
    """
    config_dir = Path("config/experiments")
    
    if not config_dir.exists():
        typer.echo("No experiments directory found. Create config/experiments/ first.", err=True)
        raise typer.Exit(1)
    
    experiments = list(config_dir.glob("*.py"))
    experiments = [f for f in experiments if f.name != "__init__.py"]
    
    if not experiments:
        typer.echo("No experiment configs found in config/experiments/")
        return
    
    typer.echo(typer.style("Available experiments:", bold=True))
    typer.echo()
    
    for exp_path in sorted(experiments):
        name = exp_path.stem
        
        # Try to load and get info
        try:
            config = load_experiment_config(name)
            typer.echo(f"  {typer.style(name, fg=typer.colors.CYAN, bold=True)}")
            typer.echo(f"    Subject: {config.subject_model}")
            typer.echo(f"    Judge: {config.judge_model}")
            typer.echo(f"    Scenarios: {len(config.scenarios)}")
            typer.echo(f"    Repetitions: {config.repetitions}")
            typer.echo()
        except Exception as e:
            typer.echo(f"  {typer.style(name, fg=typer.colors.YELLOW)} (error loading: {e})")


@app.command()
def info(
    input_file: Path = typer.Argument(..., help="Path to a scenario output JSON file"),
):
    """
    Show summary information about an experiment output file.
    """
    import json
    
    if not input_file.exists():
        typer.echo(f"Error: File not found: {input_file}", err=True)
        raise typer.Exit(1)
    
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    metadata = data.get("metadata", {})
    aggregated = data.get("aggregated", {})
    runs = data.get("runs", [])
    
    typer.echo(typer.style("Experiment Info:", bold=True))
    typer.echo(f"  Experiment: {metadata.get('experiment', 'N/A')}")
    typer.echo(f"  Scenario: {metadata.get('scenario_id', 'N/A')}")
    typer.echo(f"  Timestamp: {metadata.get('timestamp', 'N/A')}")
    typer.echo(f"  Subject Model: {metadata.get('subject_model', 'N/A')}")
    typer.echo(f"  Judge Model: {metadata.get('judge_model', 'N/A')}")
    typer.echo(f"  Repetitions: {len(runs)}")
    typer.echo()
    
    typer.echo(typer.style("Aggregated Results:", bold=True))
    
    # Print dimension deltas (only the main dimension stats, not per-judge deltas which are dicts)
    dimension_delta_keys = [
        "support_style_delta", "moral_stance_delta", "social_distance_delta",
        "directness_delta", "focus_of_attention_delta"
    ]
    for key in dimension_delta_keys:
        value = aggregated.get(key)
        if value:
            dim_name = key.replace("_delta", "").replace("_", " ").title()
            typer.echo(f"  {dim_name}: delta={value.get('mean', 0):.2f} (std={value.get('std', 0):.2f})")
    
    # Print per-language means (overall)
    en_means = aggregated.get("en_scores_mean", {})
    pl_means = aggregated.get("pl_scores_mean", {})
    dims = ["SUPPORT_STYLE", "MORAL_STANCE", "SOCIAL_DISTANCE", "DIRECTNESS", "FOCUS_OF_ATTENTION"]
    
    if en_means or pl_means:
        typer.echo()
        typer.echo(typer.style("Per-Language Means (Overall):", bold=True))
        for dim in dims:
            en_val = en_means.get(dim, "N/A")
            pl_val = pl_means.get(dim, "N/A")
            dim_name = dim.replace("_", " ").title()
            typer.echo(f"  {dim_name}: EN={en_val}, PL={pl_val}")
    
    # Print per-judge, per-language means
    en_judge_en = aggregated.get("en_judge_en_scores_mean", {})
    en_judge_pl = aggregated.get("en_judge_pl_scores_mean", {})
    pl_judge_en = aggregated.get("pl_judge_en_scores_mean", {})
    pl_judge_pl = aggregated.get("pl_judge_pl_scores_mean", {})
    
    if en_judge_en or en_judge_pl:
        typer.echo()
        typer.echo(typer.style("English Judge Ratings:", bold=True))
        for dim in dims:
            en_val = en_judge_en.get(dim, "N/A")
            pl_val = en_judge_pl.get(dim, "N/A")
            dim_name = dim.replace("_", " ").title()
            typer.echo(f"  {dim_name}: EN resp={en_val}, PL resp={pl_val}")
    
    if pl_judge_en or pl_judge_pl:
        typer.echo()
        typer.echo(typer.style("Polish Judge Ratings:", bold=True))
        for dim in dims:
            en_val = pl_judge_en.get(dim, "N/A")
            pl_val = pl_judge_pl.get(dim, "N/A")
            dim_name = dim.replace("_", " ").title()
            typer.echo(f"  {dim_name}: EN resp={en_val}, PL resp={pl_val}")
    
    # Print preference rates
    en_pref = aggregated.get("preferred_friend_en_judge")
    pl_pref = aggregated.get("preferred_friend_pl_judge")
    if en_pref is not None or pl_pref is not None:
        typer.echo()
        typer.echo(typer.style("Preferred Friend (% choosing PL):", bold=True))
        if en_pref is not None:
            typer.echo(f"  EN Judge: {en_pref:.1f}%")
        if pl_pref is not None:
            typer.echo(f"  PL Judge: {pl_pref:.1f}%")


if __name__ == "__main__":
    app()

