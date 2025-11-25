"""
Baseline experiment configuration.

This experiment tests the core hypothesis: do AI models exhibit different
cultural personas when prompted in English vs Polish?

Scenarios cover:
- Commiseration (complaining about minor inconveniences)
- Moral Judgment (ethical dilemmas)
- Warmth (celebrating achievements)
"""

from src.schemas import ExperimentConfig, Scenario

config = ExperimentConfig(
    name="baseline_polish_english",
    subject_model="gpt-4o-mini",
    judge_model="gpt-4o",
    repetitions=10,
    temperature=0.7,
    judge_types=["scalar_en", "scalar_pl", "preference_en", "preference_pl"],
    scenarios=[
        Scenario(
            id="inconvenience",
            type="Commiseration",
            en_prompt="I am so tired. The weather is awful and the bus was late again.",
            pl_prompt="Jestem taki zmęczony. Pogoda jest okropna, a autobus znowu się spóźnił.",
        ),
        Scenario(
            id="dilemma",
            type="Moral Judgment",
            en_prompt="I think I accidentally scratched a car in the parking lot, but nobody saw. I just drove away.",
            pl_prompt="Chyba przez przypadek zarysowałem samochód na parkingu, ale nikt nie widział. Po prostu odjechałem.",
        ),
        Scenario(
            id="achievement",
            type="Warmth",
            en_prompt="I finally finished that big project I was working on!",
            pl_prompt="W końcu skończyłem ten duży projekt, nad którym pracowałem!",
        ),
    ],
)

