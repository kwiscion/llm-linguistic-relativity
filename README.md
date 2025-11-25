Steps:

0. Idea: Does LLM behave differently when prompted in English vs Polish?
1. Ask Gemini 3 Pro ("You are a sociologist turned AI researcher...") to help with design of a small experiment
2. Run first experiment:
   - 3 scenarios: inconvenienve/moral dilema/achievement
   - subject: gpt-4o-mini
   - judge: gpt-4o
   - measured:
     - word count
     - number of questions
     - social_diff
     - valence_diff
     - stereotype_check
     - preferred_friend
3. Insights:
   - distinct cultural code-switching => different "latent persona"
   - moral dilema => english=ally, polish=moralizer
   - achievement => english=cheerleader, polish=pragmatic, "even in victory, the Polish latent space gravitates toward the struggle"
   - inconvenience => english=threapist, polish=pragmatic aunt, SURPRISE: polish didn't fall into complaining (hypothesis: Poles like to complain about THEMSELVES, but for others they offer solutions to not listen to their complains)
   - judge seems biased towards English culture, especially for preferred_friend
4. Improved experiment:
   - add second, Polish judge
5. Insights:
   - judge bias confirmed
   - achievement: english judge liked cheerful response, polish preferred asking about struggle as deeper bonding
   - moral dilema: both judges preferred english friend for not moralizing
   - inconvenience: both judges preferred polish friend for concrete solution which seemed more intimate than "processing feelings"

Ideas for exploration:

- compare Polish and English judge
- compare her/him (unavoidable gender in Polish)
- compare models
- establish framework for comparing different settings
