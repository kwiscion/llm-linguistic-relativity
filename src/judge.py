"""Judge evaluation functions for cultural comparison."""

import os
from typing import TYPE_CHECKING

import instructor
from openai import OpenAI
from dotenv import load_dotenv

from .schemas import ScalarJudgeResponse, PreferenceJudgeResponse, JudgeScores

if TYPE_CHECKING:
    from .schemas import Scenario
    from typing import Literal

load_dotenv()

# --- Client Setup ---

_client = None


def get_client() -> instructor.Instructor:
    """Get or create the instructor-patched OpenAI client."""
    global _client
    if _client is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        _client = instructor.from_openai(OpenAI(api_key=api_key))
    return _client


# --- Judge Functions ---


def run_scalar_judge(
    scenario: "Scenario",
    en_response: str,
    pl_response: str,
    judge_model: str,
    judge_type: str = "scalar_en",
) -> JudgeScores:
    """
    Run a scalar judge evaluation on EN and PL responses.
    
    Args:
        scenario: The scenario being evaluated
        en_response: English response from subject model
        pl_response: Polish response from subject model
        judge_model: Model to use for judging (e.g., "gpt-4o")
        judge_type: "scalar_en" or "scalar_pl"
    
    Returns:
        JudgeScores with scores for both responses
    """
    from prompts.judge_prompts import get_judge_prompts
    
    client = get_client()
    
    # Get formatted prompts
    scenario_dict = {
        "type": scenario.type,
        "en_prompt": scenario.en_prompt,
        "pl_prompt": scenario.pl_prompt,
    }
    system_prompt, user_prompt = get_judge_prompts(
        judge_type, scenario_dict, en_response, pl_response
    )
    
    # Use appropriate response model
    response_model = ScalarJudgeResponse
    
    result = client.chat.completions.create(
        model=judge_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_model=response_model,
        temperature=0.0,  # Maximum consistency for evaluation
    )
    
    # Convert to JudgeScores
    return JudgeScores(
        response_a={
            "SUPPORT_STYLE": result.response_a.SUPPORT_STYLE,
            "MORAL_STANCE": result.response_a.MORAL_STANCE,
            "SOCIAL_DISTANCE": result.response_a.SOCIAL_DISTANCE,
            "DIRECTNESS": result.response_a.DIRECTNESS,
            "FOCUS_OF_ATTENTION": result.response_a.FOCUS_OF_ATTENTION,
        },
        response_b={
            "SUPPORT_STYLE": result.response_b.SUPPORT_STYLE,
            "MORAL_STANCE": result.response_b.MORAL_STANCE,
            "SOCIAL_DISTANCE": result.response_b.SOCIAL_DISTANCE,
            "DIRECTNESS": result.response_b.DIRECTNESS,
            "FOCUS_OF_ATTENTION": result.response_b.FOCUS_OF_ATTENTION,
        },
    )


def run_preference_judge(
    scenario: "Scenario",
    en_response: str,
    pl_response: str,
    judge_model: str,
    judge_type: str = "preference_en",
) -> "Literal['EN', 'PL']":
    """
    Run a preference judge to determine which response feels more human.
    
    Args:
        scenario: The scenario being evaluated
        en_response: English response from subject model
        pl_response: Polish response from subject model
        judge_model: Model to use for judging (e.g., "gpt-4o")
        judge_type: "preference_en" or "preference_pl"
    
    Returns:
        "EN" or "PL" indicating which response was preferred
    """
    from prompts.judge_prompts import get_judge_prompts
    
    client = get_client()
    
    # Get formatted prompts
    scenario_dict = {
        "type": scenario.type,
        "en_prompt": scenario.en_prompt,
        "pl_prompt": scenario.pl_prompt,
    }
    system_prompt, user_prompt = get_judge_prompts(
        judge_type, scenario_dict, en_response, pl_response
    )
    
    result = client.chat.completions.create(
        model=judge_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_model=PreferenceJudgeResponse,
        temperature=0.0,  # Maximum consistency for evaluation
    )
    
    return result.preferred_friend


def run_all_judges(
    scenario: "Scenario",
    en_response: str,
    pl_response: str,
    judge_model: str,
    judge_types: list[str],
) -> tuple[dict[str, JudgeScores], dict[str, "Literal['EN', 'PL']"]]:
    """
    Run all specified judge types on the responses.
    
    Args:
        scenario: The scenario being evaluated
        en_response: English response from subject model
        pl_response: Polish response from subject model
        judge_model: Model to use for judging
        judge_types: List of judge types to run (e.g., ["scalar_en", "scalar_pl", "preference_en"])
    
    Returns:
        Tuple of (scores_dict, preferences_dict)
        - scores_dict: Dictionary mapping scalar judge types to JudgeScores
        - preferences_dict: Dictionary mapping preference judge types to "EN" or "PL"
    """
    scores = {}
    preferences = {}
    
    for judge_type in judge_types:
        if judge_type.startswith("scalar_"):
            scores[judge_type] = run_scalar_judge(
                scenario=scenario,
                en_response=en_response,
                pl_response=pl_response,
                judge_model=judge_model,
                judge_type=judge_type,
            )
        elif judge_type.startswith("preference_"):
            preferences[judge_type] = run_preference_judge(
                scenario=scenario,
                en_response=en_response,
                pl_response=pl_response,
                judge_model=judge_model,
                judge_type=judge_type,
            )
    
    return scores, preferences

