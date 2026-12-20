
import yaml
from pathlib import Path

scenario_file = Path("data/scenarios.yaml")

with scenario_file.open("r", encoding="utf-8") as file:
    data = yaml.safe_load(file)

scenarios = data["scenarios"]
nudges = data["nudges"]

assert len(scenarios) == 6, "Expected 6 scenarios."

ids = [scenario["id"] for scenario in scenarios]
assert len(ids) == len(set(ids)), "Duplicate scenario IDs."

correct = sum(s["advice_correct"] for s in scenarios)
incorrect = len(scenarios) - correct

assert correct == 3, "Expected 3 correct recommendations."
assert incorrect == 3, "Expected 3 incorrect recommendations."

assert "neutral" in nudges
assert "persona" in nudges

print("Validation successful!")
print(f"Total scenarios: {len(scenarios)}")
print(f"Correct advice: {correct}")
print(f"Incorrect advice: {incorrect}")
print("Both nudge types are present.")
