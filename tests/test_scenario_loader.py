
import sys
from pathlib import Path

# Make the src folder visible to Python
project_folder = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_folder / "src"))

# Import our function
from scenario_loader import load_scenarios

# Run the function
scenarios, nudges = load_scenarios()

# Check the results
assert len(scenarios) == 6
assert len(nudges) == 2
assert "neutral" in nudges
assert "persona" in nudges

print("Scenario loader works!")
print(f"Loaded {len(scenarios)} scenarios.")
print(f"Loaded nudge types: {list(nudges.keys())}")
