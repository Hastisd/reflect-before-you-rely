
import random


def assign_conditions(scenarios, seed=None):
    """Assign one correct and one incorrect scenario to each condition."""

    rng = random.Random(seed)

    conditions = ["none", "neutral", "persona"]

    # Separate correct and incorrect scenarios
    correct_scenarios = [
        s.copy() for s in scenarios if s["advice_correct"]
    ]

    incorrect_scenarios = [
        s.copy() for s in scenarios if not s["advice_correct"]
    ]

    # Check that we have the expected number
    if len(correct_scenarios) != 3 or len(incorrect_scenarios) != 3:
        raise ValueError("Expected 3 correct and 3 incorrect scenarios.")

    # Shuffle both groups separately
    rng.shuffle(correct_scenarios)
    rng.shuffle(incorrect_scenarios)

    # Give each condition one correct and one incorrect scenario
    assigned_scenarios = []

    for condition, correct, incorrect in zip(
        conditions, correct_scenarios, incorrect_scenarios
    ):
        correct["condition"] = condition
        incorrect["condition"] = condition

        assigned_scenarios.extend([correct, incorrect])

    # Randomise the presentation order
    rng.shuffle(assigned_scenarios)

    return assigned_scenarios
