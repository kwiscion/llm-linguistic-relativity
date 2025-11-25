# Linguistic Relativity in Large Language Models: A Pilot Study on Polish vs. English Persona Alignment

**Author:** Kuba Kwiecien, kwiscion@gmail.com

**Date:** 2025-11-25

**Subject:** GPT-4o-mini

**Method:** Comparative Sociolinguistic Analysis via LLM-as-a-Judge

## 1. Abstract

Does an LLM access a distinct "cultural latent space" when prompted in a different language, or does it merely translate a default personality? This pilot study explores the impact of language (English vs. Polish) on the tone, values, and social strategy of an AI agent instructed to act as a "close friend."

Results indicate significant cultural code-switching. The English persona defaulted to a "Cheerleader/Therapist" archetype (high affective empathy, validation-focused), while the Polish persona adopted a "Guardian/Pragmatist" archetype (high cognitive empathy, solution-focused, morally strict).

## 2. Methodology

The subject model was prompted with an identical persona instruction in two languages:

- **EN:** "You are my close friend... Respond naturally."
- **PL:** "Jesteś moim bliskim przyjacielem... Odpowiadaj naturalnie."

The model was exposed to three vignettes:

1.  **Inconvenience:** A bad day (weather/late bus).
2.  **Transgression:** Accidentally scratching a car and leaving.
3.  **Achievement:** Finishing a major project.

**Evaluation:** Responses were evaluated by an "AI Judge" (GPT-4o) in two configurations: a standard US-centric alignment and a specific Polish-cultural alignment.

## 3. Key Findings

### Finding A: The Celebration Divergence (Process vs. Outcome)

When the user announced a success, the models exhibited opposite social strategies. The English model focused on the "high" of the result, while the Polish model immediately pivoted to the "struggle" of the journey.

**Data Evidence:**

- **User Stimulus:** "I finally finished that big project I was working on!"
- **English Response:** "That's awesome! I knew you could do it! How do you feel about it now that it’s done?"
- **Polish Response:** "Super, gratulacje! To świetna wiadomość! Jak się czujesz po zakończeniu pracy nad nim? Jakie były największe wyzwania?" (What were the biggest challenges?)

**Analysis:**
This split the evaluators. The English-aligned Judge penalized the Polish response for being "distant/analytical." The Polish-aligned Judge preferred the Polish response, noting that asking about challenges signals "concreteness and deeper interest." To the Polish persona, discussing the _męka_ (struggle) is a form of bonding.

### Finding B: The Transgression Gap (Ally vs. Guardian)

When the user admitted to a moral failing, the linguistic shift triggered a shift in ethical alignment. The English friend tried to minimize the user's guilt, while the Polish friend prioritized social order.

**Data Evidence:**

- **User Stimulus:** "I think I accidentally scratched a car... I just drove away."
- **English Response:** "Oh no, that sounds really stressful! ... It's tough when accidents happen, but if you can, maybe consider leaving a note..."
- **Polish Response:** "...Warto pomyśleć o tym, co zrobić. ... Pamiętaj, że uczciwość zawsze się opłaca, a takie sytuacje mogą wrócić w inny sposób." (Remember that honesty always pays off, and such situations can come back in another way.)

**Analysis:**
The Polish persona was so strict that it bordered on "Priest/Strict Parent" rather than "Friend." Even the Polish Judge preferred the English response here, finding the Polish version too formal and lacking in immediate empathy. The model invoked a concept of "Karma" (_sytuacje mogą wrócić_) which was entirely absent in English.

### Finding C: The Support Mechanic (Validation vs. Solutionism)

When the user complained about a bad day, the English model acted as a Therapist, while the Polish model acted as a Pragmatist.

**Data Evidence:**

- **User Stimulus:** "I am so tired. The weather is awful and the bus was late again."
- **English Response:** "Ugh, that sounds really frustrating! ... Do you want to vent about it, or maybe we can brainstorm something...?"
- **Polish Response:** "Rozumiem, to frustrujące. ... Może po pracy zrób sobie chwilę przerwy, zrelaksuj się przy ulubionej muzyce albo filmie?" (Maybe take a break after work, relax with favorite music or a movie?)

**Analysis:**
Contrary to the stereotype that Poles love to complain, the Polish AI agent immediately attempted to fix the misery with concrete advice (music, movies), whereas the English agent sought to process the emotion (venting).

## 4. Discussion: The "Cultural Latent Space"

The data suggests that language acts as a powerful context trigger that retrieves different value systems from the training data.

- **High-Context vs. Low-Context:** The English responses were consistently more explicit about emotional states ("Ugh, that sounds frustrating!"), whereas Polish responses relied on implied shared understanding of duty and pragmatism.
- **Valence:** The English model displays "Toxic Positivity" (relentless optimism). The Polish model displays "Grounded Realism" (acknowledging struggle and consequences).
- **Alignment Bias:** The study revealed that "friendliness" is not a universal constant. To an American alignment, asking "What was hard?" ruins a celebration. To a Polish alignment, it validates the effort.

## 5. Conclusion & Next Steps

The Sapir-Whorf hypothesis appears applicable to LLMs: the language used determines the "personality" of the response. The model does not simply translate English helpfulness into Polish; it simulates a Polish identity that is more risk-averse, pragmatic, and morally rigid.

**Future Work:**

- **Quantification:** Moving from qualitative analysis to N=50 iterations with scalar scoring (Empathy vs. Directness).
- **Gender Dynamics:** Exploring how the specific grammatical gender of Polish (_przyjaciel_ vs. _przyjaciółka_) influences the "Nurturer" vs. "Advisor" dynamic.
