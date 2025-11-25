"""Static visualizations using Matplotlib and Seaborn."""

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

# Dimension display names for cleaner labels
DIMENSION_LABELS = {
    "SUPPORT_STYLE": "Support Style",
    "MORAL_STANCE": "Moral Stance",
    "SOCIAL_DISTANCE": "Social Distance",
    "DIRECTNESS": "Directness",
    "FOCUS_OF_ATTENTION": "Focus of Attention",
}


def create_delta_heatmap(
    aggregated_data: dict,
    output_path: Optional[Path] = None,
    title: str = "Cultural Delta Heatmap (Δ = PL - EN)",
    figsize: tuple = (12, 6),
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
    
    # Create cleaner dimension labels
    dim_labels = [DIMENSION_LABELS.get(d, d) for d in dimensions]
    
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
    plt.xticks(rotation=30, ha="right")
    plt.yticks(rotation=0)
    
    plt.tight_layout()
    
    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"Saved heatmap to: {output_path}")
    
    return fig


def create_radar_chart(
    aggregated_data: dict,
    scenario_index: int = 0,
    output_path: Optional[Path] = None,
    title: Optional[str] = None,
    figsize: tuple = (8, 8),
) -> plt.Figure:
    """
    Create a radar chart comparing EN vs PL cultural profiles for a scenario.
    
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
    delta_matrix = np.array(aggregated_data["delta_matrix"])
    
    if scenario_index >= len(scenarios):
        raise ValueError(f"scenario_index {scenario_index} out of range")
    
    scenario_name = scenarios[scenario_index]
    deltas = delta_matrix[scenario_index]
    
    # For radar chart, we show the delta values as distance from center
    # Positive = PL characteristic, Negative = EN characteristic
    num_dims = len(dimensions)
    angles = np.linspace(0, 2 * np.pi, num_dims, endpoint=False).tolist()
    angles += angles[:1]  # Complete the circle
    
    # Create cleaner dimension labels
    dim_labels = [DIMENSION_LABELS.get(d, d) for d in dimensions]
    
    # Prepare data (close the polygon)
    values = deltas.tolist()
    values += values[:1]
    
    # Create figure
    fig, ax = plt.subplots(figsize=figsize, subplot_kw=dict(projection="polar"))
    
    # Plot delta values
    ax.plot(angles, values, "o-", linewidth=2, color="#e74c3c", label="Δ (PL - EN)")
    ax.fill(angles, values, alpha=0.25, color="#e74c3c")
    
    # Add zero line
    ax.plot(angles, [0] * len(angles), "--", linewidth=1, color="gray", alpha=0.5)
    
    # Set labels
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(dim_labels, size=10)
    
    # Set y limits symmetrically around 0
    max_abs = max(abs(min(deltas)), abs(max(deltas)), 2)
    ax.set_ylim(-max_abs - 0.5, max_abs + 0.5)
    
    # Title
    chart_title = title or f"Cultural Profile Delta: {scenario_name}"
    ax.set_title(chart_title, fontsize=13, fontweight="bold", pad=20)
    
    # Add annotation
    ax.annotate(
        "Outside = PL higher\nInside = EN higher",
        xy=(0.02, 0.02),
        xycoords="figure fraction",
        fontsize=9,
        style="italic",
        color="gray",
    )
    
    plt.tight_layout()
    
    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"Saved radar chart to: {output_path}")
    
    return fig


def create_comparison_bar_chart(
    aggregated_data: dict,
    output_path: Optional[Path] = None,
    title: str = "Average Cultural Delta by Dimension",
    figsize: tuple = (10, 6),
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
    
    # Calculate mean and std across scenarios for each dimension
    means = delta_matrix.mean(axis=0)
    stds = delta_matrix.std(axis=0)
    
    # Create cleaner dimension labels
    dim_labels = [DIMENSION_LABELS.get(d, d) for d in dimensions]
    
    # Create figure
    fig, ax = plt.subplots(figsize=figsize)
    
    x = np.arange(len(dim_labels))
    colors = ["#e74c3c" if m > 0 else "#3498db" for m in means]
    
    bars = ax.bar(x, means, yerr=stds, capsize=5, color=colors, alpha=0.8, edgecolor="black")
    
    # Add zero line
    ax.axhline(y=0, color="black", linestyle="-", linewidth=0.8)
    
    # Labels
    ax.set_xlabel("Cultural Dimension", fontsize=11)
    ax.set_ylabel("Average Δ (PL - EN)", fontsize=11)
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(dim_labels, rotation=30, ha="right")
    
    # Add value labels on bars
    for bar, mean in zip(bars, means):
        height = bar.get_height()
        va = "bottom" if height >= 0 else "top"
        offset = 0.1 if height >= 0 else -0.1
        ax.annotate(
            f"{mean:.2f}",
            xy=(bar.get_x() + bar.get_width() / 2, height + offset),
            ha="center",
            va=va,
            fontsize=9,
            fontweight="bold",
        )
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="#e74c3c", alpha=0.8, label="PL scores higher"),
        Patch(facecolor="#3498db", alpha=0.8, label="EN scores higher"),
    ]
    ax.legend(handles=legend_elements, loc="upper right")
    
    plt.tight_layout()
    
    if output_path:
        fig.savefig(output_path, dpi=150, bbox_inches="tight")
        print(f"Saved bar chart to: {output_path}")
    
    return fig

