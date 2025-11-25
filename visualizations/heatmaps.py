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
        "axis": "AI Assistant ↔ Close Friend",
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
        # Assume EN = 3 (neutral) and calculate PL from delta
        en_scores = np.full(len(dimensions), 3.0)
        pl_scores = en_scores + delta
    
    num_dims = len(dimensions)
    angles = np.linspace(0, 2 * np.pi, num_dims, endpoint=False).tolist()
    angles += angles[:1]  # Complete the circle
    
    # Use radar labels (what high value means)
    dim_labels = [get_radar_label(d) for d in dimensions]
    
    # Prepare data (close the polygons)
    en_values = en_scores.tolist() + [en_scores[0]]
    pl_values = pl_scores.tolist() + [pl_scores[0]]
    
    # Create figure
    fig, ax = plt.subplots(figsize=figsize, subplot_kw=dict(projection="polar"))
    
    # Plot EN profile (blue)
    ax.plot(angles, en_values, "o-", linewidth=2, color="#3498db", label="English", markersize=8)
    ax.fill(angles, en_values, alpha=0.15, color="#3498db")
    
    # Plot PL profile (red)
    ax.plot(angles, pl_values, "s-", linewidth=2, color="#e74c3c", label="Polish", markersize=8)
    ax.fill(angles, pl_values, alpha=0.15, color="#e74c3c")
    
    # Set labels
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(dim_labels, size=11, fontweight="bold")
    
    # Set y limits (1-5 scale)
    ax.set_ylim(0.5, 5.5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], size=9)
    
    # Title
    chart_title = title or f"Cultural Profile: {scenario_name}"
    ax.set_title(chart_title, fontsize=14, fontweight="bold", pad=20)
    
    # Legend
    ax.legend(loc="upper right", bbox_to_anchor=(1.15, 1.1))
    
    # Add scale explanation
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
    
    # Calculate mean and std across scenarios for each dimension
    means = delta_matrix.mean(axis=0)
    stds = delta_matrix.std(axis=0)
    
    # Create descriptive dimension labels
    dim_labels = [get_axis_label(d) for d in dimensions]
    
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
    ax.set_xticklabels(dim_labels, rotation=15, ha="right", fontsize=10)
    
    # Add value labels on bars
    for bar, mean, dim in zip(bars, means, dimensions):
        height = bar.get_height()
        va = "bottom" if height >= 0 else "top"
        offset = 0.1 if height >= 0 else -0.1
        
        # Show what the delta means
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
    
    # Add legend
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
