
import yaml
from pathlib import Path


def load_scenarios():
    """Load scenarios and nudge texts from the YAML file."""

    # Find the scenario file in the project
    project_folder = Path(__file__).resolve().parent.parent
    scenario_file = project_folder / "data" / "scenarios.yaml"

    # Open and read the YAML file
    with scenario_file.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    # Return the scenarios and nudge texts
    return data["scenarios"], data["nudges"]
