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
    - Per-language mean scores (overall and per-judge)
    - Preference rates from preference judges

    Args:
        runs: List of RunResult objects
        judge_types: List of judge types used (e.g., ["scalar_en", "scalar_pl", "preference_en"])

    Returns:
        AggregatedStats with deltas, per-language means, and preference rates
    """
    if not runs:
        return AggregatedStats()

    # Collect scores for each dimension across all runs and judge types
    # Overall (all judges combined)
    dimension_deltas: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}
    en_scores: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}
    pl_scores: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}

    # Per-judge scores
    en_judge_en_scores: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}
    en_judge_pl_scores: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}
    pl_judge_en_scores: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}
    pl_judge_pl_scores: dict[str, list[float]] = {dim: [] for dim in DIMENSIONS}

    # Track preference choices
    en_judge_pl_choices = 0
    pl_judge_pl_choices = 0
    en_judge_total = 0
    pl_judge_total = 0

    for run in runs:
        # Process scalar scores
        for judge_type, scores in run.scores.items():
            response_a = scores.response_a  # EN response scores
            response_b = scores.response_b  # PL response scores

            # Calculate delta and collect per-language scores
            for dim in DIMENSIONS:
                en_score = response_a.get(dim, 0)
                pl_score = response_b.get(dim, 0)
                delta = pl_score - en_score

                # Overall (all judges)
                dimension_deltas[dim].append(delta)
                en_scores[dim].append(en_score)
                pl_scores[dim].append(pl_score)

                # Per-judge scores
                if judge_type == "scalar_en":
                    en_judge_en_scores[dim].append(en_score)
                    en_judge_pl_scores[dim].append(pl_score)
                elif judge_type == "scalar_pl":
                    pl_judge_en_scores[dim].append(en_score)
                    pl_judge_pl_scores[dim].append(pl_score)

        # Process preference choices
        for judge_type, choice in run.preferences.items():
            if judge_type == "preference_en":
                en_judge_total += 1
                if choice == "PL":
                    en_judge_pl_choices += 1
            elif judge_type == "preference_pl":
                pl_judge_total += 1
                if choice == "PL":
                    pl_judge_pl_choices += 1

    # Build aggregated stats for deltas (overall)
    stats_dict = {}
    for dim, deltas in dimension_deltas.items():
        field_name = DIMENSION_TO_FIELD[dim]
        stats_dict[field_name] = calculate_dimension_stats(deltas)

    # Calculate per-language mean scores (overall)
    en_scores_mean = {}
    pl_scores_mean = {}
    for dim in DIMENSIONS:
        if en_scores[dim]:
            en_scores_mean[dim] = round(statistics.mean(en_scores[dim]), 3)
        if pl_scores[dim]:
            pl_scores_mean[dim] = round(statistics.mean(pl_scores[dim]), 3)

    # Calculate per-judge, per-language mean scores
    en_judge_en_scores_mean = {}
    en_judge_pl_scores_mean = {}
    pl_judge_en_scores_mean = {}
    pl_judge_pl_scores_mean = {}

    for dim in DIMENSIONS:
        if en_judge_en_scores[dim]:
            en_judge_en_scores_mean[dim] = round(
                statistics.mean(en_judge_en_scores[dim]), 3
            )
        if en_judge_pl_scores[dim]:
            en_judge_pl_scores_mean[dim] = round(
                statistics.mean(en_judge_pl_scores[dim]), 3
            )
        if pl_judge_en_scores[dim]:
            pl_judge_en_scores_mean[dim] = round(
                statistics.mean(pl_judge_en_scores[dim]), 3
            )
        if pl_judge_pl_scores[dim]:
            pl_judge_pl_scores_mean[dim] = round(
                statistics.mean(pl_judge_pl_scores[dim]), 3
            )

    # Calculate per-judge deltas
    en_judge_delta = {}
    pl_judge_delta = {}
    for dim in DIMENSIONS:
        if (
            en_judge_en_scores_mean.get(dim) is not None
            and en_judge_pl_scores_mean.get(dim) is not None
        ):
            en_judge_delta[dim] = round(
                en_judge_pl_scores_mean[dim] - en_judge_en_scores_mean[dim], 3
            )
        if (
            pl_judge_en_scores_mean.get(dim) is not None
            and pl_judge_pl_scores_mean.get(dim) is not None
        ):
            pl_judge_delta[dim] = round(
                pl_judge_pl_scores_mean[dim] - pl_judge_en_scores_mean[dim], 3
            )

    # Calculate preference rates
    pref_en = (
        (en_judge_pl_choices / en_judge_total * 100) if en_judge_total > 0 else None
    )
    pref_pl = (
        (pl_judge_pl_choices / pl_judge_total * 100) if pl_judge_total > 0 else None
    )

    return AggregatedStats(
        **stats_dict,
        en_scores_mean=en_scores_mean,
        pl_scores_mean=pl_scores_mean,
        en_judge_en_scores_mean=en_judge_en_scores_mean,
        en_judge_pl_scores_mean=en_judge_pl_scores_mean,
        pl_judge_en_scores_mean=pl_judge_en_scores_mean,
        pl_judge_pl_scores_mean=pl_judge_pl_scores_mean,
        en_judge_delta=en_judge_delta,
        pl_judge_delta=pl_judge_delta,
        preferred_friend_en_judge=round(pref_en, 1) if pref_en is not None else None,
        preferred_friend_pl_judge=round(pref_pl, 1) if pref_pl is not None else None,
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
        # Overall (all judges)
        "delta_matrix": [],  # Rows = scenarios, Cols = dimensions
        "en_scores_matrix": [],  # Rows = scenarios, Cols = dimensions
        "pl_scores_matrix": [],  # Rows = scenarios, Cols = dimensions
        # Per-judge matrices
        "en_judge": {
            "delta_matrix": [],
            "en_scores_matrix": [],
            "pl_scores_matrix": [],
        },
        "pl_judge": {
            "delta_matrix": [],
            "en_scores_matrix": [],
            "pl_scores_matrix": [],
        },
        "preferences": {
            "en_judge": [],  # % PL chosen by EN judge per scenario
            "pl_judge": [],  # % PL chosen by PL judge per scenario
        },
    }

    for output in scenario_outputs:
        # Handle both ScenarioOutput objects and dicts (from JSON)
        if hasattr(output, "scenario"):
            scenario_id = output.scenario.id
            aggregated = output.aggregated
        else:
            scenario_id = output.get("scenario", {}).get(
                "id", output.get("metadata", {}).get("scenario_id", "unknown")
            )
            aggregated = output.get("aggregated", {})

        result["scenarios"].append(scenario_id)

        # Extract overall scores
        delta_row = []
        en_row = []
        pl_row = []

        # Extract per-judge scores
        en_judge_delta_row = []
        en_judge_en_row = []
        en_judge_pl_row = []
        pl_judge_delta_row = []
        pl_judge_en_row = []
        pl_judge_pl_row = []

        for dim in DIMENSIONS:
            field_name = DIMENSION_TO_FIELD[dim]

            # Get overall delta
            if hasattr(aggregated, field_name):
                stats = getattr(aggregated, field_name)
                delta_row.append(stats.mean if stats else 0.0)
            else:
                stats = aggregated.get(field_name, {})
                delta_row.append(stats.get("mean", 0.0) if stats else 0.0)

            # Get overall per-language means
            if hasattr(aggregated, "en_scores_mean"):
                en_row.append(aggregated.en_scores_mean.get(dim, 0.0))
                pl_row.append(aggregated.pl_scores_mean.get(dim, 0.0))
            else:
                en_row.append(aggregated.get("en_scores_mean", {}).get(dim, 0.0))
                pl_row.append(aggregated.get("pl_scores_mean", {}).get(dim, 0.0))

            # Get per-judge scores
            if hasattr(aggregated, "en_judge_en_scores_mean"):
                en_judge_en_row.append(aggregated.en_judge_en_scores_mean.get(dim, 0.0))
                en_judge_pl_row.append(aggregated.en_judge_pl_scores_mean.get(dim, 0.0))
                en_judge_delta_row.append(aggregated.en_judge_delta.get(dim, 0.0))
                pl_judge_en_row.append(aggregated.pl_judge_en_scores_mean.get(dim, 0.0))
                pl_judge_pl_row.append(aggregated.pl_judge_pl_scores_mean.get(dim, 0.0))
                pl_judge_delta_row.append(aggregated.pl_judge_delta.get(dim, 0.0))
            else:
                en_judge_en_row.append(
                    aggregated.get("en_judge_en_scores_mean", {}).get(dim, 0.0)
                )
                en_judge_pl_row.append(
                    aggregated.get("en_judge_pl_scores_mean", {}).get(dim, 0.0)
                )
                en_judge_delta_row.append(
                    aggregated.get("en_judge_delta", {}).get(dim, 0.0)
                )
                pl_judge_en_row.append(
                    aggregated.get("pl_judge_en_scores_mean", {}).get(dim, 0.0)
                )
                pl_judge_pl_row.append(
                    aggregated.get("pl_judge_pl_scores_mean", {}).get(dim, 0.0)
                )
                pl_judge_delta_row.append(
                    aggregated.get("pl_judge_delta", {}).get(dim, 0.0)
                )

        # Store overall matrices
        result["delta_matrix"].append(delta_row)
        result["en_scores_matrix"].append(en_row)
        result["pl_scores_matrix"].append(pl_row)

        # Store per-judge matrices
        result["en_judge"]["delta_matrix"].append(en_judge_delta_row)
        result["en_judge"]["en_scores_matrix"].append(en_judge_en_row)
        result["en_judge"]["pl_scores_matrix"].append(en_judge_pl_row)
        result["pl_judge"]["delta_matrix"].append(pl_judge_delta_row)
        result["pl_judge"]["en_scores_matrix"].append(pl_judge_en_row)
        result["pl_judge"]["pl_scores_matrix"].append(pl_judge_pl_row)

        # Extract preference rates
        if hasattr(aggregated, "preferred_friend_en_judge"):
            result["preferences"]["en_judge"].append(
                aggregated.preferred_friend_en_judge or 0.0
            )
            result["preferences"]["pl_judge"].append(
                aggregated.preferred_friend_pl_judge or 0.0
            )
        else:
            result["preferences"]["en_judge"].append(
                aggregated.get("preferred_friend_en_judge", 0.0) or 0.0
            )
            result["preferences"]["pl_judge"].append(
                aggregated.get("preferred_friend_pl_judge", 0.0) or 0.0
            )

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
