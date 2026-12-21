
import sys
from pathlib import Path

project_folder = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_folder / "src"))

from scenario_loader import load_scenarios


def test_scenario_loader():

    scenarios = load_scenarios()

    # Check that six scenarios are loaded
    assert len(scenarios) == 6

    # Check that scenario IDs are unique
    ids = [scenario["id"] for scenario in scenarios]
    assert len(ids) == len(set(ids))

    # Check that every scenario has both reflection prompts
    for scenario in scenarios:
        assert "neutral" in scenario["reflection"]
        assert "persona" in scenario["reflection"]

        assert scenario["reflection"]["neutral"].strip()
        assert scenario["reflection"]["persona"].strip()

    print("Scenario loader works!")
