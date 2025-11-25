"""Aggregation and statistics for experiment results."""

import statistics
from typing import TYPE_CHECKING

from .schemas import AggregatedStats, DimensionStats

if TYPE_CHECKING:
    from .schemas import RunResult

# Dimension keys used in scores
DIMENSIONS = [
    "SUPPORT_STYLE",
    "MORAL_STANCE",
    "SOCIAL_DISTANCE",
    "DIRECTNESS",
    "FOCUS_OF_ATTENTION",
]

# Mapping from dimension to aggregated stats field name
DIMENSION_TO_FIELD = {
    "SUPPORT_STYLE": "support_style_delta",
    "MORAL_STANCE": "moral_stance_delta",
    "SOCIAL_DISTANCE": "social_distance_delta",
    "DIRECTNESS": "directness_delta",
    "FOCUS_OF_ATTENTION": "focus_of_attention_delta",
}


def calculate_dimension_stats(deltas: list[float]) -> DimensionStats:
    """
    Calculate statistics for a list of delta values.
    
    Args:
        deltas: List of delta values (PL - EN scores)
    
    Returns:
        DimensionStats with mean, std, median, min, max
    """
    if not deltas:
        return DimensionStats(mean=0.0, std=0.0, median=0.0, min=0.0, max=0.0)
    
    mean_val = statistics.mean(deltas)
    std_val = statistics.stdev(deltas) if len(deltas) > 1 else 0.0
    median_val = statistics.median(deltas)
    min_val = min(deltas)
    max_val = max(deltas)
    
    return DimensionStats(
        mean=round(mean_val, 3),
        std=round(std_val, 3),
        median=round(median_val, 3),
        min=round(min_val, 3),
        max=round(max_val, 3),
    )


def aggregate_runs(runs: list["RunResult"], judge_types: list[str]) -> AggregatedStats:
    """
    Aggregate results across multiple runs.
    
    Calculates:
    - Cultural Delta (Δ = Score_PL - Score_EN) per dimension
    - Win rates for each judge type
    
    Args:
        runs: List of RunResult objects
        judge_types: List of judge types used (e.g., ["scalar_en", "scalar_pl"])
    
    Returns:
        AggregatedStats with deltas and win rates
    """
    if not runs:
        return AggregatedStats()
    
    # Collect deltas for each dimension across all runs and judge types
    dimension_deltas: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}
    
    # Track win rates (where PL response scored higher overall)
    en_judge_pl_wins = 0
    pl_judge_pl_wins = 0
    en_judge_total = 0
    pl_judge_total = 0
    
    for run in runs:
        for judge_type, scores in run.scores.items():
            response_a = scores.response_a  # EN response scores
            response_b = scores.response_b  # PL response scores
            
            # Calculate delta for each dimension
            for dim in DIMENSIONS:
                en_score = response_a.get(dim, 0)
                pl_score = response_b.get(dim, 0)
                delta = pl_score - en_score
                dimension_deltas[dim].append(delta)
            
            # Calculate win rate (sum of PL scores > sum of EN scores)
            en_total = sum(response_a.values())
            pl_total = sum(response_b.values())
            
            if judge_type == "scalar_en":
                en_judge_total += 1
                if pl_total > en_total:
                    en_judge_pl_wins += 1
            elif judge_type == "scalar_pl":
                pl_judge_total += 1
                if pl_total > en_total:
                    pl_judge_pl_wins += 1
    
    # Build aggregated stats
    stats_dict = {}
    for dim, deltas in dimension_deltas.items():
        field_name = DIMENSION_TO_FIELD[dim]
        stats_dict[field_name] = calculate_dimension_stats(deltas)
    
    # Calculate win rate percentages
    en_win_rate = (en_judge_pl_wins / en_judge_total * 100) if en_judge_total > 0 else None
    pl_win_rate = (pl_judge_pl_wins / pl_judge_total * 100) if pl_judge_total > 0 else None
    
    return AggregatedStats(
        **stats_dict,
        en_judge_prefers_pl=round(en_win_rate, 1) if en_win_rate is not None else None,
        pl_judge_prefers_pl=round(pl_win_rate, 1) if pl_win_rate is not None else None,
    )


def aggregate_multiple_scenarios(scenario_outputs: list) -> dict:
    """
    Aggregate statistics across multiple scenarios for visualization.
    
    Args:
        scenario_outputs: List of ScenarioOutput objects (or loaded JSON dicts)
    
    Returns:
        Dictionary with aggregated data suitable for heatmaps and charts
    """
    result = {
        "scenarios": [],
        "dimensions": DIMENSIONS,
        "delta_matrix": [],  # Rows = scenarios, Cols = dimensions
        "win_rates": {
            "en_judge": [],
            "pl_judge": [],
        },
    }
    
    for output in scenario_outputs:
        # Handle both ScenarioOutput objects and dicts (from JSON)
        if hasattr(output, "scenario"):
            scenario_id = output.scenario.id
            aggregated = output.aggregated
        else:
            scenario_id = output.get("scenario", {}).get("id", output.get("metadata", {}).get("scenario_id", "unknown"))
            aggregated = output.get("aggregated", {})
        
        result["scenarios"].append(scenario_id)
        
        # Extract deltas for each dimension
        row = []
        for dim in DIMENSIONS:
            field_name = DIMENSION_TO_FIELD[dim]
            if hasattr(aggregated, field_name):
                stats = getattr(aggregated, field_name)
                row.append(stats.mean if stats else 0.0)
            else:
                # From dict
                stats = aggregated.get(field_name, {})
                row.append(stats.get("mean", 0.0) if stats else 0.0)
        result["delta_matrix"].append(row)
        
        # Extract win rates
        if hasattr(aggregated, "en_judge_prefers_pl"):
            result["win_rates"]["en_judge"].append(aggregated.en_judge_prefers_pl or 0.0)
            result["win_rates"]["pl_judge"].append(aggregated.pl_judge_prefers_pl or 0.0)
        else:
            result["win_rates"]["en_judge"].append(aggregated.get("en_judge_prefers_pl", 0.0) or 0.0)
            result["win_rates"]["pl_judge"].append(aggregated.get("pl_judge_prefers_pl", 0.0) or 0.0)
    
    return result


def load_scenario_outputs(file_paths: list[str]) -> list[dict]:
    """
    Load multiple scenario output JSON files.
    
    Args:
        file_paths: List of paths to JSON files
    
    Returns:
        List of loaded dictionaries
    """
    import json
    from pathlib import Path
    
    outputs = []
    for path in file_paths:
        with open(Path(path), "r", encoding="utf-8") as f:
            outputs.append(json.load(f))
    return outputs

