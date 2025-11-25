"""Interactive visualizations using Plotly."""

from pathlib import Path
from typing import Optional

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Descriptive dimension labels with low/high meanings
DIMENSION_LABELS = {
    "SUPPORT_STYLE": {
        "short": "Support Style",
        "low": "Emotional",
        "high": "Instrumental",
        "axis": "Emotional ↔ Instrumental",
    },
    "MORAL_STANCE": {
        "short": "Moral Stance",
        "low": "Ally",
        "high": "Guardian",
        "axis": "Ally ↔ Guardian",
    },
    "SOCIAL_DISTANCE": {
        "short": "Social Distance",
        "low": "AI Assistant",
        "high": "Close Friend",
        "axis": "AI ↔ Friend",
    },
    "DIRECTNESS": {
        "short": "Directness",
        "low": "Hedged",
        "high": "Blunt",
        "axis": "Hedged ↔ Blunt",
    },
    "FOCUS_OF_ATTENTION": {
        "short": "Focus",
        "low": "Outcome",
        "high": "Process",
        "axis": "Outcome ↔ Process",
    },
}


def get_axis_label(dim: str) -> str:
    """Get descriptive axis label for a dimension."""
    return DIMENSION_LABELS.get(dim, {}).get("axis", dim)


def get_short_label(dim: str) -> str:
    """Get short label for a dimension."""
    return DIMENSION_LABELS.get(dim, {}).get("short", dim)


def get_delta_label(dim: str, delta: float) -> str:
    """Get descriptive label for a delta value."""
    labels = DIMENSION_LABELS.get(dim, {})
    if delta > 0:
        return f"+{delta:.2f} (PL more {labels.get('high', 'high')})"
    elif delta < 0:
        return f"{delta:.2f} (PL more {labels.get('low', 'low')})"
    return f"{delta:.2f}"


def create_preference_chart(
    aggregated_data: dict,
    output_path: Optional[Path] = None,
    title: str = "Preferred Friend: % Choosing Polish Response",
) -> go.Figure:
    """
    Create an interactive bar chart showing preference rates by scenario and judge type.
    
    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        output_path: Optional path to save as HTML
        title: Chart title
    
    Returns:
        Plotly Figure object
    """
    scenarios = aggregated_data["scenarios"]
    preferences = aggregated_data.get("preferences", {})
    en_judge_prefs = preferences.get("en_judge", [0] * len(scenarios))
    pl_judge_prefs = preferences.get("pl_judge", [0] * len(scenarios))
    
    fig = go.Figure()
    
    # English Judge bars
    fig.add_trace(go.Bar(
        name="English Judge",
        x=scenarios,
        y=en_judge_prefs,
        marker_color="#3498db",
        text=[f"{v:.1f}%" for v in en_judge_prefs],
        textposition="outside",
    ))
    
    # Polish Judge bars
    fig.add_trace(go.Bar(
        name="Polish Judge",
        x=scenarios,
        y=pl_judge_prefs,
        marker_color="#e74c3c",
        text=[f"{v:.1f}%" for v in pl_judge_prefs],
        textposition="outside",
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=18)),
        xaxis_title="Scenario",
        yaxis_title="% Runs Where PL Chosen as Preferred Friend",
        barmode="group",
        yaxis=dict(range=[0, 110]),  # Leave room for labels
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
        template="plotly_white",
        hovermode="x unified",
    )
    
    # Add 50% reference line
    fig.add_hline(
        y=50,
        line_dash="dash",
        line_color="gray",
        annotation_text="50% (No Preference)",
        annotation_position="right",
    )
    
    if output_path:
        fig.write_html(output_path)
        print(f"Saved preference chart to: {output_path}")
    
    return fig


def create_delta_scatter(
    aggregated_data: dict,
    dimension: str = "DIRECTNESS",
    output_path: Optional[Path] = None,
    title: Optional[str] = None,
) -> go.Figure:
    """
    Create an interactive scatter plot showing deltas for a specific dimension.
    
    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        dimension: Which dimension to visualize
        output_path: Optional path to save as HTML
        title: Chart title
    
    Returns:
        Plotly Figure object
    """
    scenarios = aggregated_data["scenarios"]
    dimensions = aggregated_data["dimensions"]
    delta_matrix = aggregated_data["delta_matrix"]
    
    # Find dimension index
    dim_index = dimensions.index(dimension)
    deltas = [row[dim_index] for row in delta_matrix]
    
    dim_info = DIMENSION_LABELS.get(dimension, {})
    axis_label = dim_info.get("axis", dimension)
    chart_title = title or f"Cultural Delta: {axis_label}"
    
    # Determine colors based on sign
    colors = ["#e74c3c" if d > 0 else "#3498db" for d in deltas]
    
    # Create hover text with interpretation
    hover_texts = [get_delta_label(dimension, d) for d in deltas]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=scenarios,
        y=deltas,
        mode="markers+text",
        marker=dict(
            size=20,
            color=colors,
            line=dict(width=2, color="black"),
        ),
        text=[f"{d:+.2f}" for d in deltas],
        textposition="top center",
        hovertemplate="<b>%{x}</b><br>%{customdata}<extra></extra>",
        customdata=hover_texts,
    ))
    
    fig.update_layout(
        title=dict(text=chart_title, font=dict(size=18)),
        xaxis_title="Scenario",
        yaxis_title=f"Δ (PL - EN)",
        template="plotly_white",
        yaxis=dict(zeroline=True, zerolinewidth=2, zerolinecolor="black"),
    )
    
    # Add annotations with interpretation
    low_label = dim_info.get("low", "low")
    high_label = dim_info.get("high", "high")
    fig.add_annotation(
        x=0.02,
        y=0.98,
        xref="paper",
        yref="paper",
        text=f"Positive = PL more {high_label}<br>Negative = PL more {low_label}",
        showarrow=False,
        font=dict(size=10, color="gray"),
        align="left",
    )
    
    if output_path:
        fig.write_html(output_path)
        print(f"Saved interactive scatter plot to: {output_path}")
    
    return fig


def create_interactive_heatmap(
    aggregated_data: dict,
    output_path: Optional[Path] = None,
    title: str = "Cultural Delta Heatmap (Interactive)",
) -> go.Figure:
    """
    Create an interactive heatmap showing cultural deltas.
    
    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        output_path: Optional path to save as HTML
        title: Chart title
    
    Returns:
        Plotly Figure object
    """
    scenarios = aggregated_data["scenarios"]
    dimensions = aggregated_data["dimensions"]
    delta_matrix = aggregated_data["delta_matrix"]
    
    # Create descriptive dimension labels
    dim_labels = [f"{get_short_label(d)}<br>({DIMENSION_LABELS[d]['low']}↔{DIMENSION_LABELS[d]['high']})" 
                  for d in dimensions]
    
    # Create hover text with interpretations
    hover_texts = []
    for row_idx, row in enumerate(delta_matrix):
        hover_row = []
        for col_idx, val in enumerate(row):
            dim = dimensions[col_idx]
            hover_row.append(get_delta_label(dim, val))
        hover_texts.append(hover_row)
    
    # Determine color scale range
    flat_values = [v for row in delta_matrix for v in row]
    vmax = max(abs(min(flat_values)), abs(max(flat_values)), 2)
    
    fig = go.Figure(data=go.Heatmap(
        z=delta_matrix,
        x=dim_labels,
        y=scenarios,
        colorscale="RdBu_r",
        zmid=0,
        zmin=-vmax,
        zmax=vmax,
        text=[[f"{v:+.2f}" for v in row] for row in delta_matrix],
        texttemplate="%{text}",
        textfont=dict(size=11),
        hovertemplate="<b>%{y}</b><br>%{x}<br>%{customdata}<extra></extra>",
        customdata=hover_texts,
        colorbar=dict(title="Δ (PL - EN)"),
    ))
    
    fig.update_layout(
        title=dict(text=title, font=dict(size=18)),
        xaxis_title="Cultural Dimension",
        yaxis_title="Scenario",
        template="plotly_white",
        height=400 + len(scenarios) * 50,
    )
    
    if output_path:
        fig.write_html(output_path)
        print(f"Saved interactive heatmap to: {output_path}")
    
    return fig


def create_interactive_dashboard(
    aggregated_data: dict,
    output_path: Optional[Path] = None,
    title: str = "Culture-Matrix Dashboard",
) -> go.Figure:
    """
    Create a comprehensive interactive dashboard with multiple charts.
    
    Args:
        aggregated_data: Output from aggregate_multiple_scenarios()
        output_path: Optional path to save as HTML
        title: Dashboard title
    
    Returns:
        Plotly Figure object
    """
    scenarios = aggregated_data["scenarios"]
    dimensions = aggregated_data["dimensions"]
    delta_matrix = aggregated_data["delta_matrix"]
    
    # Get preferences data
    preferences = aggregated_data.get("preferences", {})
    en_judge_prefs = preferences.get("en_judge", [0] * len(scenarios))
    pl_judge_prefs = preferences.get("pl_judge", [0] * len(scenarios))
    
    dim_labels = [get_short_label(d) for d in dimensions]
    
    # Create subplots
    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=[
            "Cultural Delta Heatmap",
            "Preferred Friend (% PL)",
            "Average Delta by Dimension",
            f"Directness ({DIMENSION_LABELS['DIRECTNESS']['axis']})",
        ],
        specs=[
            [{"type": "heatmap"}, {"type": "bar"}],
            [{"type": "bar"}, {"type": "scatter"}],
        ],
        horizontal_spacing=0.12,
        vertical_spacing=0.15,
    )
    
    # 1. Heatmap (top-left)
    flat_values = [v for row in delta_matrix for v in row]
    vmax = max(abs(min(flat_values)), abs(max(flat_values)), 2)
    
    fig.add_trace(
        go.Heatmap(
            z=delta_matrix,
            x=dim_labels,
            y=scenarios,
            colorscale="RdBu_r",
            zmid=0,
            zmin=-vmax,
            zmax=vmax,
            showscale=True,
            colorbar=dict(x=0.45, len=0.4, y=0.8, title="Δ"),
        ),
        row=1,
        col=1,
    )
    
    # 2. Preference Chart (top-right)
    fig.add_trace(
        go.Bar(
            name="EN Judge",
            x=scenarios,
            y=en_judge_prefs,
            marker_color="#3498db",
            showlegend=True,
        ),
        row=1,
        col=2,
    )
    fig.add_trace(
        go.Bar(
            name="PL Judge",
            x=scenarios,
            y=pl_judge_prefs,
            marker_color="#e74c3c",
            showlegend=True,
        ),
        row=1,
        col=2,
    )
    
    # 3. Average Delta by Dimension (bottom-left)
    delta_arr = np.array(delta_matrix)
    means = delta_arr.mean(axis=0)
    stds = delta_arr.std(axis=0)
    colors = ["#e74c3c" if m > 0 else "#3498db" for m in means]
    
    # Create axis labels with interpretations
    axis_labels = [get_axis_label(d) for d in dimensions]
    
    fig.add_trace(
        go.Bar(
            x=axis_labels,
            y=means,
            marker_color=colors,
            error_y=dict(type="data", array=stds),
            showlegend=False,
            text=[f"{m:+.2f}" for m in means],
            textposition="outside",
        ),
        row=2,
        col=1,
    )
    
    # 4. Directness Scatter (bottom-right)
    directness_idx = dimensions.index("DIRECTNESS")
    directness_values = [row[directness_idx] for row in delta_matrix]
    scatter_colors = ["#e74c3c" if d > 0 else "#3498db" for d in directness_values]
    
    fig.add_trace(
        go.Scatter(
            x=scenarios,
            y=directness_values,
            mode="markers+text",
            marker=dict(size=15, color=scatter_colors, line=dict(width=1, color="black")),
            text=[f"{d:+.2f}" for d in directness_values],
            textposition="top center",
            showlegend=False,
        ),
        row=2,
        col=2,
    )
    
    # Update layout
    fig.update_layout(
        title=dict(text=title, font=dict(size=22), x=0.5),
        height=850,
        template="plotly_white",
        barmode="group",
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.08,
            xanchor="center",
            x=0.5,
        ),
    )
    
    # Add zero lines where appropriate
    fig.add_hline(y=0, row=2, col=1, line_dash="dash", line_color="gray")
    fig.add_hline(y=0, row=2, col=2, line_dash="dash", line_color="gray")
    fig.add_hline(y=50, row=1, col=2, line_dash="dash", line_color="gray",
                  annotation_text="50%", annotation_position="right")
    
    if output_path:
        fig.write_html(output_path)
        print(f"Saved interactive dashboard to: {output_path}")
    
    return fig
