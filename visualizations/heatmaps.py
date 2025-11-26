"""Static visualizations using Matplotlib and Seaborn."""

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# Descriptive dimension labels with low/high meanings
DIMENSION_LABELS = {
    "SUPPORT_STYLE": {
        "short": "Support Style",
        "low": "Emotional",
        "high": "Instrumental",
        "axis": "Emotional ↔ Instrumental",
        "radar": "Instrumental",  # Label for high values in radar
    },
    "MORAL_STANCE": {
        "short": "Moral Stance",
        "low": "Ally",
        "high": "Guardian",
        "axis": "Ally ↔ Guardian",
        "radar": "Guardian",
    },
    "SOCIAL_DISTANCE": {
        "short": "Social Distance",
        "low": "AI Assistant",
        "high": "Close Friend",
        "axis": "AI ↔ Friend",
        "radar": "Close Friend",
    },
    "DIRECTNESS": {
        "short": "Directness",
        "low": "Hedged",
        "high": "Blunt",
        "axis": "Hedged ↔ Blunt",
        "radar": "Blunt",
    },
    "FOCUS_OF_ATTENTION": {
        "short": "Focus",
        "low": "Outcome",
        "high": "Process",
        "axis": "Outcome ↔ Process",
        "radar": "Process/Struggle",
    },
}


def get_axis_label(dim: str) -> str:
    """Get descriptive axis label for a dimension."""
    return DIMENSION_LABELS.get(dim, {}).get("axis", dim)


def get_radar_label(dim: str) -> str:
    """Get radar chart label (shows what high value means)."""
    return DIMENSION_LABELS.get(dim, {}).get("radar", dim)


def get_short_label(dim: str) -> str:
    """Get short label for a dimension."""
    return DIMENSION_LABELS.get(dim, {}).get("short", dim)


def create_delta_heatmap(
    aggregated_data: dict,
    output_path: Optional[Path] = None,
    title: str = "Cultural Delta Heatmap (Δ = PL - EN)",
    figsize: tuple = (14, 6),
) -> plt.Figure:
    """
    Create a heatmap showing cultural deltas across scenarios and dimensions.

    Positive values (red) = Polish response scored higher
    Negative values (blue) = English response scored higher

    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        output_path: Optional path to save the figure
        title: Chart title
        figsize: Figure size (width, height)

    Returns:
        matplotlib Figure object
    """
    scenarios = aggregated_data["scenarios"]
    dimensions = aggregated_data["dimensions"]
    delta_matrix = np.array(aggregated_data["delta_matrix"])

    # Create descriptive dimension labels showing what positive delta means
    dim_labels = [f"{get_short_label(d)}\n(+Δ → {DIMENSION_LABELS[d]['high']})" for d in dimensions]

    # Create figure
    fig, ax = plt.subplots(figsize=figsize)

    # Create heatmap with diverging colormap centered at 0
    vmax = max(abs(delta_matrix.min()), abs(delta_matrix.max()), 2)

    sns.heatmap(
        delta_matrix,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",  # Red for positive (PL higher), Blue for negative (EN higher)
        center=0,
        vmin=-vmax,
        vmax=vmax,
        xticklabels=dim_labels,
        yticklabels=scenarios,
        ax=ax,
        cbar_kws={"label": "Δ (PL - EN)"},
        linewidths=0.5,
    )

    ax.set_title(title, fontsize=14, fontweight="bold", pad=20)
    ax.set_xlabel("Cultural Dimension", fontsize=11)
    ax.set_ylabel("Scenario", fontsize=11)

    # Rotate x labels for readability
    plt.xticks(rotation=0, ha="center")
    plt.yticks(rotation=0)

    plt.tight_layout()

    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"Saved heatmap to: {output_path}")

    return fig


def _draw_radar_panel(
    ax,
    dimensions: list,
    en_scores: np.ndarray,
    pl_scores: np.ndarray,
    title: str,
):
    """Helper function to draw a single radar panel."""
    num_dims = len(dimensions)
    angles = np.linspace(0, 2 * np.pi, num_dims, endpoint=False).tolist()
    angles += angles[:1]

    dim_labels = [get_radar_label(d) for d in dimensions]

    en_values = en_scores.tolist() + [en_scores[0]]
    pl_values = pl_scores.tolist() + [pl_scores[0]]

    # Plot EN profile (blue)
    ax.plot(angles, en_values, "o-", linewidth=2, color="#3498db", label="English", markersize=6)
    ax.fill(angles, en_values, alpha=0.15, color="#3498db")

    # Plot PL profile (red)
    ax.plot(angles, pl_values, "s-", linewidth=2, color="#e74c3c", label="Polish", markersize=6)
    ax.fill(angles, pl_values, alpha=0.15, color="#e74c3c")

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(dim_labels, size=9, fontweight="bold")
    ax.set_ylim(0.5, 5.5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], size=8)
    ax.set_title(title, fontsize=11, fontweight="bold", pad=10)


def create_radar_chart(
    aggregated_data: dict,
    scenario_index: int = 0,
    output_path: Optional[Path] = None,
    title: Optional[str] = None,
    figsize: tuple = (10, 8),
) -> plt.Figure:
    """
    Create a radar chart comparing EN vs PL cultural profiles for a scenario.

    Shows both language profiles as separate polygons (not deltas).

    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        scenario_index: Which scenario to visualize
        output_path: Optional path to save the figure
        title: Chart title (defaults to scenario name)
        figsize: Figure size

    Returns:
        matplotlib Figure object
    """
    scenarios = aggregated_data["scenarios"]
    dimensions = aggregated_data["dimensions"]

    # Check if we have per-language scores
    en_matrix = aggregated_data.get("en_scores_matrix", [])
    pl_matrix = aggregated_data.get("pl_scores_matrix", [])

    if scenario_index >= len(scenarios):
        raise ValueError(f"scenario_index {scenario_index} out of range")

    scenario_name = scenarios[scenario_index]

    # Get scores for this scenario
    if en_matrix and pl_matrix:
        en_scores = np.array(en_matrix[scenario_index])
        pl_scores = np.array(pl_matrix[scenario_index])
    else:
        # Fallback: calculate from delta (less accurate)
        delta = np.array(aggregated_data["delta_matrix"][scenario_index])
        en_scores = np.full(len(dimensions), 3.0)
        pl_scores = en_scores + delta

    num_dims = len(dimensions)
    angles = np.linspace(0, 2 * np.pi, num_dims, endpoint=False).tolist()
    angles += angles[:1]

    dim_labels = [get_radar_label(d) for d in dimensions]

    en_values = en_scores.tolist() + [en_scores[0]]
    pl_values = pl_scores.tolist() + [pl_scores[0]]

    fig, ax = plt.subplots(figsize=figsize, subplot_kw=dict(projection="polar"))

    ax.plot(angles, en_values, "o-", linewidth=2, color="#3498db", label="English", markersize=8)
    ax.fill(angles, en_values, alpha=0.15, color="#3498db")

    ax.plot(angles, pl_values, "s-", linewidth=2, color="#e74c3c", label="Polish", markersize=8)
    ax.fill(angles, pl_values, alpha=0.15, color="#e74c3c")

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(dim_labels, size=11, fontweight="bold")
    ax.set_ylim(0.5, 5.5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], size=9)

    chart_title = title or f"Cultural Profile: {scenario_name}"
    ax.set_title(chart_title, fontsize=14, fontweight="bold", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.15, 1.1))

    fig.text(
        0.02, 0.02,
        "Labels show high-score traits (5)\nScales: 1-5 on each dimension",
        fontsize=9,
        style="italic",
        color="gray",
    )

    plt.tight_layout()

    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"Saved radar chart to: {output_path}")

    return fig


def create_radar_charts_by_scenario(
    aggregated_data: dict,
    output_dir: Optional[Path] = None,
    figsize: tuple = (18, 6),
) -> list[plt.Figure]:
    """
    Create radar charts for each scenario, with 3 panels: Overall, EN Judge, PL Judge.

    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        output_dir: Optional directory to save figures (one per scenario)
        figsize: Figure size for each scenario's chart

    Returns:
        List of matplotlib Figure objects
    """
    scenarios = aggregated_data["scenarios"]
    dimensions = aggregated_data["dimensions"]
    figures = []

    for idx, scenario_name in enumerate(scenarios):
        fig, axes = plt.subplots(1, 3, figsize=figsize, subplot_kw=dict(projection="polar"))

        # Overall (all judges)
        en_overall = np.array(aggregated_data["en_scores_matrix"][idx])
        pl_overall = np.array(aggregated_data["pl_scores_matrix"][idx])
        _draw_radar_panel(axes[0], dimensions, en_overall, pl_overall, "Overall (All Judges)")

        # EN Judge
        en_judge_en = np.array(aggregated_data["en_judge"]["en_scores_matrix"][idx])
        en_judge_pl = np.array(aggregated_data["en_judge"]["pl_scores_matrix"][idx])
        _draw_radar_panel(axes[1], dimensions, en_judge_en, en_judge_pl, "English Judge")

        # PL Judge
        pl_judge_en = np.array(aggregated_data["pl_judge"]["en_scores_matrix"][idx])
        pl_judge_pl = np.array(aggregated_data["pl_judge"]["pl_scores_matrix"][idx])
        _draw_radar_panel(axes[2], dimensions, pl_judge_en, pl_judge_pl, "Polish Judge")

        # Add legend to first panel
        axes[0].legend(loc="upper left", bbox_to_anchor=(-0.15, 1.1), fontsize=9)

        fig.suptitle(f"Cultural Profile: {scenario_name}", fontsize=14, fontweight="bold", y=1.02)

        fig.text(
            0.5, -0.02,
            "Labels show high-score traits (5) | Blue=English response, Red=Polish response",
            ha="center",
            fontsize=10,
            style="italic",
            color="gray",
        )

        plt.tight_layout()

        if output_dir:
            output_path = Path(output_dir) / f"radar_{scenario_name}.png"
            fig.savefig(output_path, dpi=150, bbox_inches="tight")
            print(f"Saved radar chart to: {output_path}")

        figures.append(fig)

    return figures


def _draw_bar_panel(
    ax,
    dimensions: list,
    delta_values: np.ndarray,
    title: str,
    show_ylabel: bool = True,
):
    """Helper function to draw a single bar chart panel."""
    dim_labels = [get_axis_label(d) for d in dimensions]
    x = np.arange(len(dim_labels))
    colors = ["#e74c3c" if m > 0 else "#3498db" for m in delta_values]

    bars = ax.bar(x, delta_values, color=colors, alpha=0.8, edgecolor="black")
    ax.axhline(y=0, color="black", linestyle="-", linewidth=0.8)

    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(dim_labels, rotation=25, ha="right", fontsize=8)
    if show_ylabel:
        ax.set_ylabel("Δ (PL - EN)", fontsize=10)

    # Add value labels on bars
    for bar, delta, dim in zip(bars, delta_values, dimensions):
        height = bar.get_height()
        if abs(height) > 0.05:
            va = "bottom" if height >= 0 else "top"
            offset = 0.05 if height >= 0 else -0.05
            trait = DIMENSION_LABELS[dim]["high"] if delta > 0 else DIMENSION_LABELS[dim]["low"]
            ax.annotate(
                f"{delta:+.2f}",
                xy=(bar.get_x() + bar.get_width() / 2, height + offset),
                ha="center",
                va=va,
                fontsize=7,
                fontweight="bold",
            )


def create_comparison_bar_chart(
    aggregated_data: dict,
    output_path: Optional[Path] = None,
    title: str = "Average Cultural Delta by Dimension",
    figsize: tuple = (12, 6),
) -> plt.Figure:
    """
    Create a bar chart showing average deltas across all scenarios per dimension.

    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        output_path: Optional path to save the figure
        title: Chart title
        figsize: Figure size

    Returns:
        matplotlib Figure object
    """
    dimensions = aggregated_data["dimensions"]
    delta_matrix = np.array(aggregated_data["delta_matrix"])

    means = delta_matrix.mean(axis=0)
    stds = delta_matrix.std(axis=0)

    dim_labels = [get_axis_label(d) for d in dimensions]

    fig, ax = plt.subplots(figsize=figsize)

    x = np.arange(len(dim_labels))
    colors = ["#e74c3c" if m > 0 else "#3498db" for m in means]

    bars = ax.bar(x, means, yerr=stds, capsize=5, color=colors, alpha=0.8, edgecolor="black")

    ax.axhline(y=0, color="black", linestyle="-", linewidth=0.8)

    ax.set_xlabel("Cultural Dimension", fontsize=11)
    ax.set_ylabel("Average Δ (PL - EN)", fontsize=11)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(dim_labels, rotation=15, ha="right", fontsize=10)

    for bar, mean, dim in zip(bars, means, dimensions):
        height = bar.get_height()
        va = "bottom" if height >= 0 else "top"
        offset = 0.1 if height >= 0 else -0.1

        trait = DIMENSION_LABELS[dim]["high"] if mean > 0 else DIMENSION_LABELS[dim]["low"]
        label = f"{mean:+.2f}\n(PL more {trait})" if abs(mean) > 0.1 else f"{mean:+.2f}"

        ax.annotate(
            label,
            xy=(bar.get_x() + bar.get_width() / 2, height + offset),
            ha="center",
            va=va,
            fontsize=8,
            fontweight="bold",
        )

    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="#e74c3c", alpha=0.8, label="Polish scores higher"),
        Patch(facecolor="#3498db", alpha=0.8, label="English scores higher"),
    ]
    ax.legend(handles=legend_elements, loc="upper right")

    plt.tight_layout()

    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"Saved bar chart to: {output_path}")

    return fig


def create_comparison_bar_charts_by_scenario(
    aggregated_data: dict,
    output_dir: Optional[Path] = None,
    figsize: tuple = (16, 5),
) -> list[plt.Figure]:
    """
    Create bar charts for each scenario, with 3 panels: Overall, EN Judge, PL Judge.

    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        output_dir: Optional directory to save figures (one per scenario)
        figsize: Figure size for each scenario's chart

    Returns:
        List of matplotlib Figure objects
    """
    scenarios = aggregated_data["scenarios"]
    dimensions = aggregated_data["dimensions"]
    figures = []

    for idx, scenario_name in enumerate(scenarios):
        fig, axes = plt.subplots(1, 3, figsize=figsize, sharey=True)

        # Overall (all judges)
        overall_delta = np.array(aggregated_data["delta_matrix"][idx])
        _draw_bar_panel(axes[0], dimensions, overall_delta, "Overall (All Judges)", show_ylabel=True)

        # EN Judge
        en_judge_delta = np.array(aggregated_data["en_judge"]["delta_matrix"][idx])
        _draw_bar_panel(axes[1], dimensions, en_judge_delta, "English Judge", show_ylabel=False)

        # PL Judge
        pl_judge_delta = np.array(aggregated_data["pl_judge"]["delta_matrix"][idx])
        _draw_bar_panel(axes[2], dimensions, pl_judge_delta, "Polish Judge", show_ylabel=False)

        # Set consistent y-axis limits
        all_deltas = np.concatenate([overall_delta, en_judge_delta, pl_judge_delta])
        y_max = max(abs(all_deltas.min()), abs(all_deltas.max()), 1.5) * 1.2
        for ax in axes:
            ax.set_ylim(-y_max, y_max)

        fig.suptitle(f"Cultural Delta by Dimension: {scenario_name}", fontsize=14, fontweight="bold")

        # Add legend
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor="#e74c3c", alpha=0.8, label="PL scores higher"),
            Patch(facecolor="#3498db", alpha=0.8, label="EN scores higher"),
        ]
        fig.legend(
            handles=legend_elements,
            loc="upper right",
            bbox_to_anchor=(0.99, 0.98),
            fontsize=9,
        )

        plt.tight_layout()

        if output_dir:
            output_path = Path(output_dir) / f"dimension_bars_{scenario_name}.png"
            fig.savefig(output_path, dpi=150, bbox_inches="tight")
            print(f"Saved bar chart to: {output_path}")

        figures.append(fig)

    return figures
