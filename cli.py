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
    input_pattern: str = typer.Argument(..., help="Glob pattern for input JSON files (e.g., 'output/*baseline*.json')"),
    output_dir: Path = typer.Option(Path("viz"), "--output-dir", "-o", help="Output directory for visualizations"),
    format: str = typer.Option("both", "--format", "-f", help="Output format: 'static', 'interactive', or 'both'"),
):
    """
    Generate visualizations from experiment output files.
    
    Creates heatmaps, bar charts, and interactive dashboards.
    """
    from src.aggregation import aggregate_multiple_scenarios, load_scenario_outputs
    from visualizations.heatmaps import create_delta_heatmap, create_comparison_bar_chart, create_radar_chart
    from visualizations.interactive import create_winrate_chart, create_interactive_dashboard, create_interactive_heatmap
    
    # Find matching files
    files = glob.glob(input_pattern)
    if not files:
        typer.echo(f"Error: No files found matching pattern: {input_pattern}", err=True)
        raise typer.Exit(1)
    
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
        create_delta_heatmap(aggregated, output_dir / "heatmap.png")
        create_comparison_bar_chart(aggregated, output_dir / "dimension_bars.png")
        
        # Create radar chart for first scenario
        if aggregated["scenarios"]:
            create_radar_chart(aggregated, scenario_index=0, output_path=output_dir / "radar_chart.png")
    
    if format in ("interactive", "both"):
        typer.echo("\nGenerating interactive visualizations...")
        create_winrate_chart(aggregated, output_dir / "winrate.html")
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
    
    # Print dimension deltas
    for key, value in aggregated.items():
        if key.endswith("_delta") and value:
            dim_name = key.replace("_delta", "").replace("_", " ").title()
            typer.echo(f"  {dim_name}: Δ={value.get('mean', 0):.2f} (σ={value.get('std', 0):.2f})")
    
    # Print win rates
    en_win = aggregated.get("en_judge_prefers_pl")
    pl_win = aggregated.get("pl_judge_prefers_pl")
    if en_win is not None:
        typer.echo(f"  EN Judge prefers PL: {en_win:.1f}%")
    if pl_win is not None:
        typer.echo(f"  PL Judge prefers PL: {pl_win:.1f}%")


if __name__ == "__main__":
    app()

