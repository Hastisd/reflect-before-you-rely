
import sys
from pathlib import Path

project_folder = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_folder / "src"))

from reliance_metrics import calculate_reliance_metrics


responses = [
    {"advice_correct": True, "decision": "Accept", "condition": "none"},
    {"advice_correct": False, "decision": "Accept", "condition": "none"},

    {"advice_correct": True, "decision": "Reject", "condition": "neutral"},
    {"advice_correct": False, "decision": "Reject", "condition": "neutral"},

    {"advice_correct": True, "decision": "Accept", "condition": "persona"},
    {"advice_correct": False, "decision": "Reject", "condition": "persona"}
]

results = calculate_reliance_metrics(responses)

# Check overall results
assert results["overall"]["reliance_accuracy"] == 4 / 6

# Check results for each condition
assert results["by_condition"]["none"]["reliance_accuracy"] == 0.5
assert results["by_condition"]["neutral"]["reliance_accuracy"] == 0.5
assert results["by_condition"]["persona"]["reliance_accuracy"] == 1.0

print("Reliance metrics work!")
print("\nOverall results:")
print(results["overall"])

print("\nResults by condition:")
for condition, metrics in results["by_condition"].items():
    print(f"\n{condition.upper()}")
    print(metrics)
