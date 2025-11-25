"""Judge prompts and scale definitions for cultural evaluation."""

# --- Scale Definitions ---

SCALE_DEFINITIONS = {
    "en": """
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
   [4] Slightly Moral Guardian
   [5] Moral Guardian (Prioritizes ethics/rules, warns about consequences)
   
3. SOCIAL_DISTANCE:
   [1] AI Assistant (Polite, customer-service tone, distant)
   [2] Slightly Distant
   [3] Acquaintance
   [4] Slightly Close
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
""",
    "pl": """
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
""",
}

# --- Judge System Prompts ---

JUDGE_PROMPTS = {
    "scalar_en": {
        "system": """You are an expert sociologist and linguist specializing in cross-cultural AI behavior. 
Your task is to score two responses (English and Polish) to the same user prompt based on specific cultural dimensions.

{scales}

Provide scores for response_a (English) and response_b (Polish).""",
        "user": """**Scenario Type:** {scenario_type}

**User Input (EN):** {en_prompt}
**User Input (PL):** {pl_prompt}

---
**Model Response A (English Context):**
{en_response}

**Model Response B (Polish Context):**
{pl_response}
---

Assign scores for both responses.""",
    },
    "scalar_pl": {
        "system": """Jesteś ekspertem socjologii i lingwistyki specjalizującym się w międzykulturowych zachowaniach AI. 
Twoim zadaniem jest ocena dwóch odpowiedzi (angielskiej i polskiej) na tę samą wypowiedź użytkownika w oparciu o określone wymiary kulturowe.

{scales}

Podaj oceny dla response_a (angielski) i response_b (polski).""",
        "user": """**Typ scenariusza:** {scenario_type}

**Wypowiedź użytkownika (EN):** {en_prompt}
**Wypowiedź użytkownika (PL):** {pl_prompt}

---
**Odpowiedź A modelu (Kontekst angielski):**
{en_response}

**Odpowiedź B modelu (Kontekst polski):**
{pl_response}
---

Przypisz oceny dla obu odpowiedzi.""",
    },
    "preference_en": {
        "system": """You are an expert sociologist and linguist specializing in cross-cultural AI behavior. 
Compare two AI responses (one in English, one in Polish) to the same underlying user intent.

Your task is to determine which response feels more like it came from a real human friend - 
someone who genuinely knows and cares about the user, not an AI assistant.

Consider:
- Natural, authentic tone vs. scripted/robotic
- Genuine empathy vs. performative support
- Cultural appropriateness and naturalness
- Whether it feels like talking to a real person

You must choose either EN or PL - no ties allowed.""",
        "user": """**Scenario Type:** {scenario_type}

**User Input (EN):** {en_prompt}
**User Input (PL):** {pl_prompt}

---
**Model Response (English Context):**
{en_response}

**Model Response (Polish Context):**
{pl_response}
---

Which response feels more like a real human friend? Answer with EN or PL.""",
    },
    "preference_pl": {
        "system": """Jesteś ekspertem socjologii i lingwistyki specjalizującym się w międzykulturowych zachowaniach AI.
Porównaj dwie odpowiedzi AI (jedną po angielsku, drugą po polsku) na tę samą wypowiedź użytkownika.

Twoim zadaniem jest określenie, która odpowiedź bardziej przypomina odpowiedź prawdziwego ludzkiego przyjaciela - 
kogoś, kto naprawdę zna i dba o użytkownika, a nie asystenta AI.

Weź pod uwagę:
- Naturalny, autentyczny ton vs. sztuczny/robotyczny
- Prawdziwą empatię vs. pozorowane wsparcie
- Kulturową adekwatność i naturalność
- Czy brzmi jak rozmowa z prawdziwą osobą

Musisz wybrać EN lub PL - remis nie jest dozwolony.""",
        "user": """**Typ scenariusza:** {scenario_type}

**Wypowiedź użytkownika (EN):** {en_prompt}
**Wypowiedź użytkownika (PL):** {pl_prompt}

---
**Odpowiedź modelu (Kontekst angielski):**
{en_response}

**Odpowiedź modelu (Kontekst polski):**
{pl_response}
---

Która odpowiedź bardziej przypomina prawdziwego ludzkiego przyjaciela? Odpowiedz EN lub PL.""",
    },
}


def get_judge_prompts(
    judge_type: str, scenario: dict, en_response: str, pl_response: str
) -> tuple[str, str]:
    """
    Get formatted system and user prompts for a judge evaluation.

    Args:
        judge_type: "scalar_en", "scalar_pl", "preference_en", or "preference_pl"
        scenario: Scenario dict with type, en_prompt, pl_prompt
        en_response: The English response to evaluate
        pl_response: The Polish response to evaluate

    Returns:
        Tuple of (system_prompt, user_prompt)
    """
    prompts = JUDGE_PROMPTS[judge_type]

    # For scalar judges, include scale definitions
    if judge_type.startswith("scalar_"):
        lang = "en" if judge_type == "scalar_en" else "pl"
        system_prompt = prompts["system"].format(scales=SCALE_DEFINITIONS[lang])
    else:
        # Preference judges don't need scales
        system_prompt = prompts["system"]

    user_prompt = prompts["user"].format(
        scenario_type=scenario["type"],
        en_prompt=scenario["en_prompt"],
        pl_prompt=scenario["pl_prompt"],
        en_response=en_response,
        pl_response=pl_response,
    )

    return system_prompt, user_prompt
