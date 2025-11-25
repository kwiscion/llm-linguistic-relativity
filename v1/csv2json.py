import pandas as pd

df = pd.read_csv("linguistic_relativity_experiment.csv")
df.to_json("linguistic_relativity_experiment.json", orient="records")
