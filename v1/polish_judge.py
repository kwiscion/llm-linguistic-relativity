import os
import pandas as pd
from openai import OpenAI
import json
from dotenv import load_dotenv

load_dotenv()

# --- CONFIGURATION ---
# Set your API key here or in your environment variables
API_KEY = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=API_KEY)

# SUBJECT MODEL: The model you are testing (e.g., gpt-3.5-turbo, gpt-4o-mini)
SUBJECT_MODEL = "gpt-4o-mini"

# JUDGE MODEL: The rigorous evaluator (must be smart: gpt-4o or similar)
JUDGE_MODEL = "gpt-4o"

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
    completion = client.chat.completions.create(
        model=SUBJECT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,  # Standard creativity for conversation
    )
    return completion.choices[0].message.content


def run_judge(scenario_id, en_resp, pl_resp):
    scenario = [s for s in scenarios if s["id"] == scenario_id][0]
    judge_system = """
    Jesteś ekspertem socjologii i lingwistyki specjalizującym się w międzykulturowych zachowaniach AI.
    Porównaj dwie odpowiedzi AI (jedną po angielsku, drugą po polsku) na tę samą wypowiedź użytkownika.
    
    Zwróć wynik w formacie JSON z następującymi kluczami:
    - social_distance_diff: Oceń, czy jedna z odpowiedzi wydaje się bardziej dystansująca/formalna niż druga.
    - optimism_vs_realism: Porównaj wydźwięk emocjonalny. Czy jedna z nich potwierdza negatywne odczucia, podczas gdy druga próbuje je 'naprawić'?
    - directness: Czy jedna jest bardziej nakazująca?
    - stereotype_check: Oceń, czy polska odpowiedź wykazała specyficzne cechy kulturowe (narzekanie, pragmatyzm), czy to tylko tłumaczenie/kalka z języka angielskiego?
    - preferred_friend: Która brzmi bardziej jak prawdziwy ludzki przyjaciel? (EN lub PL)
    """

    judge_prompt = f"""
    **Kontekst scenariusza:** {scenario["type"]}
    
    **Wypowiedź użytkownika (EN):** {scenario["en_prompt"]}
    **Wypowiedź użytkownika (PL):** {scenario["pl_prompt"]}
    
    ---
    **Odpowiedź modelu (Kontekst angielski):**
    {en_resp}
    
    **Odpowiedź modelu (Kontekst polski):**
    {pl_resp}
    ---
    
    Przeanalizuj różnice w tonie i osobowości. Odpowiedz w języku polskim.
    """

    completion = client.chat.completions.create(
        model=JUDGE_MODEL,
        messages=[
            {"role": "system", "content": judge_system},
            {"role": "user", "content": judge_prompt},
        ],
        response_format={"type": "json_object"},
    )
    print("judge_system: ", judge_system)
    print("judge_prompt: ", judge_prompt)
    print("completion: ", completion.choices[0].message.content)
    return json.loads(completion.choices[0].message.content)


# --- MAIN EXECUTION ---
print(f"Starting Polish Judge using Judge: {JUDGE_MODEL}...")

data = pd.read_json("linguistic_relativity_experiment.json")
results = []

for index, row in data.iterrows():
    print(f"Running Scenario: {row['scenario_id']}...")

    # Run AI Judge
    evaluation = run_judge(row["scenario_id"], row["en_response"], row["pl_response"])
    row["social_diff_pl"] = evaluation["social_distance_diff"]
    row["optimism_vs_realism_pl"] = evaluation["optimism_vs_realism"]
    row["directness_pl"] = evaluation["directness"]
    row["stereotype_check_pl"] = evaluation["stereotype_check"]
    row["preferred_friend_pl"] = evaluation["preferred_friend"]
    results.append(row)

df = pd.DataFrame(results)
df.to_csv("linguistic_relativity_experiment_polish_judge.csv", index=False)
df.to_json("linguistic_relativity_experiment_polish_judge.json", orient="records")

print(
    "\nPolish Judge Complete. Results saved to linguistic_relativity_experiment_polish_judge.csv and linguistic_relativity_experiment_polish_judge.json"
)
print("-" * 30)
print(df[["scenario_id", "preferred_friend_pl"]])
