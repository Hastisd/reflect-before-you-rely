
import sys
from pathlib import Path
from collections import Counter

project_folder = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_folder / "src"))

from condition_assignment import assign_conditions


def test_condition_assignment():

    scenarios = [
        {"id": "S01", "advice_correct": True},
        {"id": "S02", "advice_correct": False},
        {"id": "S03", "advice_correct": True},
        {"id": "S04", "advice_correct": False},
        {"id": "S05", "advice_correct": True},
        {"id": "S06", "advice_correct": False},
    ]

    assigned = assign_conditions(scenarios, seed=42)

    # Check the number of scenarios per condition
    counts = Counter(s["condition"] for s in assigned)

    assert counts == {
        "none": 2,
        "neutral": 2,
        "persona": 2
    }

    # Check one correct and one incorrect scenario per condition
    for condition in ["none", "neutral", "persona"]:

        group = [
            s for s in assigned if s["condition"] == condition
        ]

        correct = sum(s["advice_correct"] for s in group)
        incorrect = sum(not s["advice_correct"] for s in group)

        assert correct == 1
        assert incorrect == 1


def test_condition_assignment_is_reproducible():

    scenarios = [
        {"id": "S01", "advice_correct": True},
        {"id": "S02", "advice_correct": False},
        {"id": "S03", "advice_correct": True},
        {"id": "S04", "advice_correct": False},
        {"id": "S05", "advice_correct": True},
        {"id": "S06", "advice_correct": False},
    ]

    first = assign_conditions(scenarios, seed=42)
    second = assign_conditions(scenarios, seed=42)

    assert first == second
