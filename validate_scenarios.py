
import yaml
from pathlib import Path

scenario_file = Path("data/scenarios.yaml")

with scenario_file.open("r", encoding="utf-8") as file:
    data = yaml.safe_load(file)

scenarios = data["scenarios"]

# Check the number of scenarios
assert len(scenarios) == 6, "Expected 6 scenarios."

# Check unique scenario IDs
ids = [scenario["id"] for scenario in scenarios]
assert len(ids) == len(set(ids)), "Duplicate scenario IDs."

# Check correct and incorrect recommendations
correct = sum(s["advice_correct"] for s in scenarios)
incorrect = len(scenarios) - correct

assert correct == 3, "Expected 3 correct scenarios."
assert incorrect == 3, "Expected 3 incorrect scenarios."

# Check reflection prompts
for scenario in scenarios:

    assert "reflection" in scenario, (
        f"Missing reflection prompts in {scenario['id']}"
    )

    assert "neutral" in scenario["reflection"], (
        f"Missing neutral prompt in {scenario['id']}"
    )

    assert "persona" in scenario["reflection"], (
        f"Missing persona prompt in {scenario['id']}"
    )

    assert scenario["reflection"]["neutral"].strip()
    assert scenario["reflection"]["persona"].strip()

print("Validation successful!")
print(f"Total scenarios: {len(scenarios)}")
print(f"Correct advice: {correct}")
print(f"Incorrect advice: {incorrect}")
print("All scenarios have neutral and persona reflection prompts.")
