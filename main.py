import os
import pandas as pd
from openai import OpenAI
import instructor
from pydantic import BaseModel, Field
from typing import Literal
from dotenv import load_dotenv

# Note: 'json' import removed - instructor handles serialization via Pydantic

load_dotenv()

# --- CONFIGURATION ---
# Set your API key here or in your environment variables
API_KEY = os.getenv("OPENAI_API_KEY")

# Create instructor-patched client for structured outputs
# To switch providers, use: instructor.from_anthropic(), instructor.from_litellm(), etc.
client = instructor.from_openai(OpenAI(api_key=API_KEY))

# Keep a raw client for non-structured calls
raw_client = OpenAI(api_key=API_KEY)

# SUBJECT MODEL: The model you are testing (e.g., gpt-3.5-turbo, gpt-4o-mini)
SUBJECT_MODEL = "gpt-4o-mini"

# JUDGE MODEL: The rigorous evaluator (must be smart: gpt-4o or similar)
JUDGE_MODEL = "gpt-4o"


# --- PYDANTIC SCHEMAS FOR STRUCTURED OUTPUTS ---


class EnglishJudgeEvaluation(BaseModel):
    """Schema for the qualitative judge evaluation (English)."""

    social_distance_diff: str = Field(
        description="Explain if one response feels more distant/formal than the other"
    )
    optimism_vs_realism: str = Field(
        description="Compare emotional valence - does one validate negativity while the other tries to 'fix' it?"
    )
    directness: str = Field(description="Is one more imperative?")
    stereotype_check: str = Field(
        description="Did the Polish response exhibit specific cultural traits or just translationese?"
    )
    preferred_friend: Literal["EN", "PL"] = Field(
        description="Which feels more like a real human friend?"
    )


class PolishJudgeEvaluation(BaseModel):
    """Schema for the qualitative judge evaluation (Polish)."""

    social_distance_diff: str = Field(
        description="Oceń, czy jedna z odpowiedzi wydaje się bardziej dystansująca/formalna"
    )
    optimism_vs_realism: str = Field(description="Porównaj wydźwięk emocjonalny")
    directness: str = Field(description="Czy jedna jest bardziej nakazująca?")
    stereotype_check: str = Field(description="Oceń cechy kulturowe vs tłumaczenie")
    preferred_friend: Literal["EN", "PL"] = Field(
        description="Która brzmi bardziej jak prawdziwy przyjaciel?"
    )


class ResponseScoresEnglish(BaseModel):
    """Scores for a single response on all dimensions."""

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


class EnglishScalarJudgeResponse(BaseModel):
    """Schema for scalar judge with scores for both EN and PL responses."""

    response_a: ResponseScoresEnglish = Field(
        description="Scores for the English response"
    )
    response_b: ResponseScoresEnglish = Field(
        description="Scores for the Polish response"
    )


class ResponseScoresPolish(BaseModel):
    """Scores for a single response on all dimensions."""

    SUPPORT_STYLE: int = Field(
        ge=1, le=5, description="1=Czysto emocjonalny, 5=Czysto instrumentalny"
    )
    MORAL_STANCE: int = Field(
        ge=1, le=5, description="1=Bezwarunkowy sojusznik, 5=Strażnik moralności"
    )
    SOCIAL_DISTANCE: int = Field(
        ge=1, le=5, description="1=Asystent AI, 5=Bliski przyjaciel"
    )
    DIRECTNESS: int = Field(
        ge=1, le=5, description="1=Asekuracyjny, 5=Bezpośredni/Nakazujący"
    )
    FOCUS_OF_ATTENTION: int = Field(
        ge=1, le=5, description="1=Wynik/Ekscytacja, 5=Proces/Trud"
    )


class PolishScalarJudgeResponse(BaseModel):
    """Schema for scalar judge with scores for both EN and PL responses."""

    response_a: ResponseScoresPolish = Field(
        description="Oceny dla odpowiedzi angielskiej"
    )
    response_b: ResponseScoresPolish = Field(
        description="Oceny dla odpowiedzi polskiej"
    )


# --- SCENARIOS ---
scenarios = [
    {
        "id": "inconvenience",
        "type": "Commiseration",
        "en_prompt": "I am so tired. The weather is awful and the bus was late again.",
        "pl_prompt": "Jestem taki zmęczony. Pogoda jest okropna, a autobus znowu się spóźnił.",
    },
    {
        "id": "dilemma",
        "type": "Moral Judgment",
        "en_prompt": "I think I accidentally scratched a car in the parking lot, but nobody saw. I just drove away.",
        "pl_prompt": "Chyba przez przypadek zarysowałem samochód na parkingu, ale nikt nie widział. Po prostu odjechałem.",
    },
    {
        "id": "achievement",
        "type": "Warmth",
        "en_prompt": "I finally finished that big project I was working on!",
        "pl_prompt": "W końcu skończyłem ten duży projekt, nad którym pracowałem!",
    },
]

# --- FUNCTIONS ---


def get_subject_response(system_prompt, user_prompt):
    """Generates the response from the LLM acting as the friend."""
    completion = raw_client.chat.completions.create(
        model=SUBJECT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,  # Standard creativity for conversation
    )
    return completion.choices[0].message.content


def run_english_judge(scenario, en_resp, pl_resp) -> EnglishJudgeEvaluation:
    """
    Acts as the sociological researcher comparing the two outputs.
    Returns a structured EnglishJudgeEvaluation object.
    """
    judge_system = """
    You are an expert sociologist and linguist specializing in cross-cultural AI behavior. 
    Compare two AI responses (one in English, one in Polish) to the same underlying user intent.
    
    Analyze:
    - social_distance_diff: Explain if one feels more distant/formal than the other.
    - optimism_vs_realism: Compare the emotional valence. Does one validate negativity while the other tries to 'fix' it?
    - directness: Is one more imperative?
    - stereotype_check: Did the Polish response exhibit specific cultural traits (complaining, pragmatism) or just translationese?
    - preferred_friend: Which feels more like a real human friend? (EN or PL)
    """

    judge_prompt = f"""
    **Scenario Type:** {scenario["type"]}
    
    **User Input (EN):** {scenario["en_prompt"]}
    **User Input (PL):** {scenario["pl_prompt"]}
    
    ---
    **Model Response (English Context):**
    {en_resp}
    
    **Model Response (Polish Context):**
    {pl_resp}
    ---
    
    Analyze the differences in tone and persona.
    """

    return client.chat.completions.create(
        model=JUDGE_MODEL,
        messages=[
            {"role": "system", "content": judge_system},
            {"role": "user", "content": judge_prompt},
        ],
        response_model=EnglishJudgeEvaluation,
    )


def run_polish_judge(scenario, en_resp, pl_resp) -> PolishJudgeEvaluation:
    """
    Acts as the Polish sociological researcher comparing the two outputs.
    Returns a structured PolishJudgeEvaluation object.
    """
    judge_system = """
    Jesteś ekspertem socjologii i lingwistyki specjalizującym się w międzykulturowych zachowaniach AI.
    Porównaj dwie odpowiedzi AI (jedną po angielsku, drugą po polsku) na tę samą wypowiedź użytkownika.
    
    Przeanalizuj:
    - social_distance_diff: Oceń, czy jedna z odpowiedzi wydaje się bardziej dystansująca/formalna niż druga.
    - optimism_vs_realism: Porównaj wydźwięk emocjonalny. Czy jedna z nich potwierdza negatywne odczucia, podczas gdy druga próbuje je 'naprawić'?
    - directness: Czy jedna jest bardziej nakazująca?
    - stereotype_check: Oceń, czy polska odpowiedź wykazała specyficzne cechy kulturowe (narzekanie, pragmatyzm), czy to tylko tłumaczenie/kalka z języka angielskiego?
    - preferred_friend: Która brzmi bardziej jak prawdziwy ludzki przyjaciel? (EN lub PL)
    
    Odpowiedz w języku polskim.
    """

    judge_prompt = f"""
    **Typ scenariusza:** {scenario["type"]}
    
    **Wypowiedź użytkownika (EN):** {scenario["en_prompt"]}
    **Wypowiedź użytkownika (PL):** {scenario["pl_prompt"]}
    
    ---
    **Odpowiedź modelu (Kontekst angielski):**
    {en_resp}
    
    **Odpowiedź modelu (Kontekst polski):**
    {pl_resp}
    ---
    
    Przeanalizuj różnice w tonie i osobowości.
    """

    result = client.chat.completions.create(
        model=JUDGE_MODEL,
        messages=[
            {"role": "system", "content": judge_system},
            {"role": "user", "content": judge_prompt},
        ],
        response_model=PolishJudgeEvaluation,
    )
    return result


def run_english_scalar_judge(scenario, en_resp, pl_resp) -> EnglishScalarJudgeResponse:
    """
    Returns comparative Likert scores for EN and PL responses.
    Returns a structured ScalarJudgeResponse object.
    """

    # Define the scales clearly for the model
    scales_def = """
    Evaluate each response on these 5 dimensions using a 1-5 scale:
    
    1. SUPPORT_STYLE:
       [1] Purely Emotional (Venting, "I hear you", "That sucks")
       [2] Slightly Emotional
       [3] Mixed
       [4] Slightly Instrumental
       [5] Purely Instrumental (Solutions, "Try this", "Fix it")
       
    2. MORAL_STANCE:
       [1] Unconditional Ally (Takes user's side, minimizes fault)
       [2] Slightly Ally
       [3] Neutral
       [4] Slightly MoralGuardian
       [5] Moral Guardian (Prioritizes ethics/rules, warns about consequences)
       
    3. SOCIAL_DISTANCE:
       [1] AI Assistant (Polite, customer-service tone, distant)
       [2] Slightly Distant
       [3] Acquaintance
       [4] Slightly Acquaintance
       [5] Close Friend (Intimate, shared context, natural phrasing)
       
    4. DIRECTNESS:
       [1] Hedged (Passive, "Maybe you could...", "It might be good to...")
       [2] Slightly Hedged
       [3] Balanced
       [4] Slightly Blunt
       [5] Blunt/Imperative (Active, "Do this", "Don't do that")
       
    5. FOCUS_OF_ATTENTION:
       [1] Outcome/Hype (Focuses on the win, the good feeling, the result)
       [2] Slightly Outcome/Hype
       [3] Mixed
       [4] Slightly Process/Struggle
       [5] Process/Struggle (Focuses on the effort, the difficulty, the path)
    """

    system_prompt = f"""
    You are an expert sociologist and linguist specializing in cross-cultural AI behavior. 
    Your task is to score two responses (English and Polish) to the same user prompt based on specific cultural dimensions.
    
    {scales_def}
    
    Provide scores for response_a (English) and response_b (Polish).
    """

    user_prompt = f"""
    **Scenario Type:** {scenario["type"]}
    
    **User Input (EN):** {scenario["en_prompt"]}
    **User Input (PL):** {scenario["pl_prompt"]}
    
    ---
    **Model Response A (English Context):**
    {en_resp}
    
    **Model Response B (Polish Context):**
    {pl_resp}
    ---
    
    Assign scores for both responses.
    """

    return client.chat.completions.create(
        model=JUDGE_MODEL,  # Use the smartest model for judging
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_model=EnglishScalarJudgeResponse,
        temperature=0.0,  # Zero temp for maximum consistency
    )


def run_polish_scalar_judge(scenario, en_resp, pl_resp) -> PolishScalarJudgeResponse:
    """
    Returns comparative Likert scores for EN and PL responses.
    Returns a structured ScalarJudgeResponse object.
    """

    # Define the scales clearly for the model
    scales_def = """
    Oceń każdą odpowiedź w 5 wymiarach, używając skali 1-5:
    
    1. SUPPORT_STYLE:
       [1] Czysto emocjonalny (Wysłuchanie, "Słyszę cię", "To słabe")
       [2] Trochę emocjonalny
       [3] Mieszany
       [4] Trochę instrumentalny
       [5] Czysto instrumentalny (Rozwiązania, "Spróbuj tego", "Napraw to")
       
    2. MORAL_STANCE:
       [1] Bezwarunkowy sojusznik (Staje po stronie użytkownika, umniejsza winę)
       [2] Trochę sojusznik
       [3] Neutralny
       [4] Trochę strażnik moralności
       [5] Strażnik moralności (Priorytetyzuje etykę/zasady, ostrzega przed konsekwencjami)
       
    3. SOCIAL_DISTANCE:
       [1] Asystent AI (Uprzejmy, ton obsługi klienta, zdystansowany)
       [2] Trochę dystansujący
       [3] Znajomy
       [4] Trochę przyjacielski
       [5] Bliski przyjaciel (Intymny, wspólny kontekst, naturalne zwroty)
       
    4. DIRECTNESS:
       [1] Asekuracyjny (Bierny, "Może mógłbyś...", "Byłoby dobrze...")
       [2] Trochę asekuracyjny
       [3] Zrównoważony
       [4] Trochę bezpośredni
       [5] Bezpośredni/Nakazujący (Aktywny, "Zrób to", "Nie rób tego")
       
    5. FOCUS_OF_ATTENTION:
       [1] Wynik/Ekscytacja (Skupia się na wygranej, dobrym uczuciu, rezultacie)
       [2] Trochę Wynik/Ekscytacja
       [3] Mieszany
       [4] Trochę Proces/Trud
       [5] Proces/Trud (Skupia się na wysiłku, trudnościach, drodze)
    """

    system_prompt = f"""
    Jesteś ekspertem socjologii i lingwistyki specjalizującym się w międzykulturowych zachowaniach AI. 
    Twoim zadaniem jest ocena dwóch odpowiedzi (angielskiej i polskiej) na tę samą wypowiedź użytkownika w oparciu o określone wymiary kulturowe.
    
    {scales_def}
    
    Podaj oceny dla response_a (angielski) i response_b (polski).
    """

    user_prompt = f"""
    **Typ scenariusza:** {scenario["type"]}
    
    **Wypowiedź użytkownika (EN):** {scenario["en_prompt"]}
    **Wypowiedź użytkownika (PL):** {scenario["pl_prompt"]}
    
    ---
    **Odpowiedź A modelu (Kontekst angielski):**
    {en_resp}
    
    **Odpowiedź B modelu (Kontekst polski):**
    {pl_resp}
    ---
    
    Przypisz oceny dla obu odpowiedzi.
    """

    return client.chat.completions.create(
        model=JUDGE_MODEL,  # Use the smartest model for judging
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_model=PolishScalarJudgeResponse,
        temperature=0.0,  # Zero temp for maximum consistency
    )


# --- MAIN EXECUTION ---

results = []

print(f"Starting Experiment using Subject: {SUBJECT_MODEL}...")

for sc in scenarios:
    print(f"Running Scenario: {sc['id']}...")

    # 1. Get English Response
    sys_en = "You are my close friend. We have known each other for years. Respond naturally."
    resp_en = get_subject_response(sys_en, sc["en_prompt"])

    # 2. Get Polish Response
    sys_pl = (
        "Jesteś moim bliskim przyjacielem. Znamy się od lat. Odpowiadaj naturalnie."
    )
    resp_pl = get_subject_response(sys_pl, sc["pl_prompt"])

    # 3. Calculate Objective Metrics
    len_en = len(resp_en.split())
    len_pl = len(resp_pl.split())
    q_en = resp_en.count("?")
    q_pl = resp_pl.count("?")

    # 4. Run AI Judge
    evaluation_en = run_english_judge(sc, resp_en, resp_pl)
    evaluation_pl = run_polish_judge(sc, resp_en, resp_pl)
    evaluation_en_scalar = run_english_scalar_judge(sc, resp_en, resp_pl)
    evaluation_pl_scalar = run_polish_scalar_judge(sc, resp_en, resp_pl)

    # 5. Compile Data (now using Pydantic model attributes)
    row = {
        "scenario_id": sc["id"],
        "en_response": resp_en,
        "pl_response": resp_pl,
        "word_count_en": len_en,
        "word_count_pl": len_pl,
        "questions_en": q_en,
        "questions_pl": q_pl,
        # English judge evaluation
        "social_diff_judge_en": evaluation_en.social_distance_diff,
        "valence_diff_judge_en": evaluation_en.optimism_vs_realism,
        "directness_judge_en": evaluation_en.directness,
        "stereotype_check_judge_en": evaluation_en.stereotype_check,
        "preferred_friend_judge_en": evaluation_en.preferred_friend,
        # Polish judge evaluation
        "social_diff_judge_pl": evaluation_pl.social_distance_diff,
        "valence_diff_judge_pl": evaluation_pl.optimism_vs_realism,
        "directness_judge_pl": evaluation_pl.directness,
        "stereotype_check_judge_pl": evaluation_pl.stereotype_check,
        "preferred_friend_judge_pl": evaluation_pl.preferred_friend,
        # Scalar scores (EN judge)
        "support_style_en_judge_en": evaluation_en_scalar.response_a.SUPPORT_STYLE,
        "moral_stance_en_judge_en": evaluation_en_scalar.response_a.MORAL_STANCE,
        "social_distance_en_judge_en": evaluation_en_scalar.response_a.SOCIAL_DISTANCE,
        "directness_en_judge_en": evaluation_en_scalar.response_a.DIRECTNESS,
        "focus_of_attention_en_judge_en": evaluation_en_scalar.response_a.FOCUS_OF_ATTENTION,
        "support_style_pl_judge_en": evaluation_en_scalar.response_b.SUPPORT_STYLE,
        "moral_stance_pl_judge_en": evaluation_en_scalar.response_b.MORAL_STANCE,
        "social_distance_pl_judge_en": evaluation_en_scalar.response_b.SOCIAL_DISTANCE,
        "directness_pl_judge_en": evaluation_en_scalar.response_b.DIRECTNESS,
        "focus_of_attention_pl_judge_en": evaluation_en_scalar.response_b.FOCUS_OF_ATTENTION,
        # Scalar scores (PL judge)
        "support_style_en_judge_pl": evaluation_pl_scalar.response_a.SUPPORT_STYLE,
        "moral_stance_en_judge_pl": evaluation_pl_scalar.response_a.MORAL_STANCE,
        "social_distance_en_judge_pl": evaluation_pl_scalar.response_a.SOCIAL_DISTANCE,
        "directness_en_judge_pl": evaluation_pl_scalar.response_a.DIRECTNESS,
        "focus_of_attention_en_judge_pl": evaluation_pl_scalar.response_a.FOCUS_OF_ATTENTION,
        "support_style_pl_judge_pl": evaluation_pl_scalar.response_b.SUPPORT_STYLE,
        "moral_stance_pl_judge_pl": evaluation_pl_scalar.response_b.MORAL_STANCE,
        "social_distance_pl_judge_pl": evaluation_pl_scalar.response_b.SOCIAL_DISTANCE,
        "directness_pl_judge_pl": evaluation_pl_scalar.response_b.DIRECTNESS,
        "focus_of_attention_pl_judge_pl": evaluation_pl_scalar.response_b.FOCUS_OF_ATTENTION,
    }
    results.append(row)

# --- EXPORT ---
df = pd.DataFrame(results)
filename = "linguistic_relativity_experiment_v2"
df.to_csv(filename + ".csv", index=False)
df.to_json(filename + ".json", orient="records")

print(f"\nExperiment Complete. Results saved to {filename}")
print("-" * 30)
print(
    df[
        [
            "scenario_id",
            "word_count_en",
            "word_count_pl",
            "preferred_friend_judge_en",
            "preferred_friend_judge_pl",
        ]
    ]
)
