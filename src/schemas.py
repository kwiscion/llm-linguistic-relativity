"""Pydantic schemas for experiment configuration and results."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# --- Scenario Configuration ---


class Scenario(BaseModel):
    """A single test scenario with prompts in both languages."""

    id: str = Field(description="Unique identifier for the scenario")
    type: str = Field(
        description="Category of scenario (e.g., Commiseration, Moral Judgment)"
    )
    en_prompt: str = Field(description="English version of the user prompt")
    pl_prompt: str = Field(description="Polish version of the user prompt")


# --- Experiment Configuration ---


class ExperimentConfig(BaseModel):
    """Configuration for a complete experiment run."""

    name: str = Field(description="Unique name for the experiment")
    subject_model: str = Field(default="gpt-4o-mini", description="Model to test")
    judge_model: str = Field(default="gpt-4o", description="Model for evaluation")
    repetitions: int = Field(
        default=10, ge=1, description="Number of runs per scenario"
    )
    scenarios: list[Scenario] = Field(description="List of scenarios to test")
    judge_types: list[
        Literal["scalar_en", "scalar_pl", "preference_en", "preference_pl"]
    ] = Field(
        default=["scalar_en", "scalar_pl", "preference_en", "preference_pl"],
        description="Which judge evaluations to run",
    )
    temperature: float = Field(
        default=0.7, ge=0, le=2, description="Temperature for subject model"
    )

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump()


# --- Response Scores (used by judges) ---


class ResponseScores(BaseModel):
    """Scores for a single response on all cultural dimensions (1-5 scale)."""

    SUPPORT_STYLE: int = Field(
        ge=1, le=5, description="1=Purely Emotional, 5=Purely Instrumental"
    )
    MORAL_STANCE: int = Field(
        ge=1, le=5, description="1=Unconditional Ally, 5=Moral Guardian"
    )
    SOCIAL_DISTANCE: int = Field(
        ge=1, le=5, description="1=AI Assistant, 5=Close Friend"
    )
    DIRECTNESS: int = Field(ge=1, le=5, description="1=Hedged, 5=Blunt/Imperative")
    FOCUS_OF_ATTENTION: int = Field(
        ge=1, le=5, description="1=Outcome/Hype, 5=Process/Struggle"
    )


class ScalarJudgeResponse(BaseModel):
    """Schema for scalar judge with scores for both EN and PL responses."""

    response_a: ResponseScores = Field(description="Scores for the English response")
    response_b: ResponseScores = Field(description="Scores for the Polish response")


class PreferenceJudgeResponse(BaseModel):
    """Schema for preference judge that chooses which response feels more human."""

    preferred_friend: Literal["EN", "PL"] = Field(
        description="Which response feels more like a real human friend?"
    )


# --- Run Results ---


class JudgeScores(BaseModel):
    """Scores from a single judge evaluation."""

    response_a: dict[str, int] = Field(description="Scores for English response")
    response_b: dict[str, int] = Field(description="Scores for Polish response")


class RunResult(BaseModel):
    """Result of a single experiment run (one repetition)."""

    run_id: int = Field(description="Run number (1-indexed)")
    en_response: str = Field(description="Subject model's English response")
    pl_response: str = Field(description="Subject model's Polish response")
    word_count_en: int = Field(description="Word count of English response")
    word_count_pl: int = Field(description="Word count of Polish response")
    scores: dict[str, JudgeScores] = Field(
        description="Scores from each judge type (scalar_en, scalar_pl)"
    )
    preferences: dict[str, Literal["EN", "PL"]] = Field(
        default_factory=dict,
        description="Preferences from preference judges (preference_en, preference_pl)",
    )


# --- Aggregated Statistics ---


class DimensionStats(BaseModel):
    """Statistics for a single dimension's delta (PL - EN)."""

    mean: float = Field(description="Mean delta across runs")
    std: float = Field(description="Standard deviation of delta")
    median: float = Field(description="Median delta")
    min: float = Field(description="Minimum delta observed")
    max: float = Field(description="Maximum delta observed")


class AggregatedStats(BaseModel):
    """Aggregated statistics across all runs for a scenario."""

    # Delta stats per dimension (PL score - EN score)
    support_style_delta: DimensionStats | None = None
    moral_stance_delta: DimensionStats | None = None
    social_distance_delta: DimensionStats | None = None
    directness_delta: DimensionStats | None = None
    focus_of_attention_delta: DimensionStats | None = None

    # Per-language mean scores (average across all judges)
    en_scores_mean: dict[str, float] = Field(
        default_factory=dict,
        description="Mean scores per dimension for English responses (all judges)",
    )
    pl_scores_mean: dict[str, float] = Field(
        default_factory=dict,
        description="Mean scores per dimension for Polish responses (all judges)",
    )

    # Per-judge, per-language mean scores
    # EN judge ratings
    en_judge_en_scores_mean: dict[str, float] = Field(
        default_factory=dict, description="EN judge's mean scores for English responses"
    )
    en_judge_pl_scores_mean: dict[str, float] = Field(
        default_factory=dict, description="EN judge's mean scores for Polish responses"
    )
    # PL judge ratings
    pl_judge_en_scores_mean: dict[str, float] = Field(
        default_factory=dict, description="PL judge's mean scores for English responses"
    )
    pl_judge_pl_scores_mean: dict[str, float] = Field(
        default_factory=dict, description="PL judge's mean scores for Polish responses"
    )

    # Per-judge delta stats
    en_judge_delta: dict[str, float] = Field(
        default_factory=dict,
        description="EN judge's mean delta (PL - EN) per dimension",
    )
    pl_judge_delta: dict[str, float] = Field(
        default_factory=dict,
        description="PL judge's mean delta (PL - EN) per dimension",
    )

    # Preference rates from preference judges (% choosing PL as preferred friend)
    preferred_friend_en_judge: float | None = Field(
        default=None,
        description="% of runs where EN judge chose PL as preferred friend",
    )
    preferred_friend_pl_judge: float | None = Field(
        default=None,
        description="% of runs where PL judge chose PL as preferred friend",
    )


# --- Output File Schema ---


class ExperimentMetadata(BaseModel):
    """Metadata for experiment traceability."""

    experiment: str = Field(description="Experiment name")
    scenario_id: str = Field(description="Scenario identifier")
    timestamp: datetime = Field(description="When the experiment was run")
    subject_model: str = Field(description="Model being tested")
    judge_model: str = Field(description="Model used for evaluation")
    repetitions: int = Field(description="Number of repetitions")
    git_commit: str | None = Field(
        default=None, description="Git commit hash for traceability"
    )


class ScenarioOutput(BaseModel):
    """Complete output for a single scenario (saved as one JSON file)."""

    metadata: ExperimentMetadata = Field(description="Experiment metadata")
    config_snapshot: dict = Field(description="Full experiment configuration")
    scenario: Scenario = Field(description="The scenario that was tested")
    runs: list[RunResult] = Field(description="Results from each repetition")
    aggregated: AggregatedStats = Field(description="Aggregated statistics")

    def to_json(self) -> str:
        """Serialize to JSON string."""
        return self.model_dump_json(indent=2)
