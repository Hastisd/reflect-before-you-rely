
import sys
from pathlib import Path

import pytest

project_folder = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_folder / "src"))

from reliance_metrics import calculate_reliance_metrics


def create_test_responses():

    responses = []

    for condition in ["none", "neutral", "persona"]:

        responses.extend([

            # Correct AI advice, participant accepts
            {
                "advice_correct": True,
                "ai_requested": True,
                "decision": "Accept",
                "condition": condition
            },

            # Incorrect AI advice, participant accepts
            {
                "advice_correct": False,
                "ai_requested": True,
                "decision": "Accept",
                "condition": condition
            },

            # AI not requested
            {
                "advice_correct": False,
                "ai_requested": False,
                "decision": "Accept",
                "condition": condition
            }
        ])

    return responses


def test_overall_reliance_metrics():

    results = calculate_reliance_metrics(create_test_responses())

    overall = results["overall"]

    assert overall["total_assigned_trials"] == 9
    assert overall["ai_requested_trials"] == 6
    assert overall["ai_consultation_rate"] == pytest.approx(6 / 9)
    assert overall["reliance_accuracy"] == pytest.approx(0.5)
    assert overall["overreliance"] == pytest.approx(1.0)
    assert overall["underreliance"] == pytest.approx(0.0)


def test_condition_specific_metrics():

    results = calculate_reliance_metrics(create_test_responses())

    for condition in ["none", "neutral", "persona"]:

        metrics = results["by_condition"][condition]

        assert metrics["total_assigned_trials"] == 3
        assert metrics["ai_requested_trials"] == 2
        assert metrics["ai_consultation_rate"] == pytest.approx(2 / 3)
        assert metrics["reliance_accuracy"] == pytest.approx(0.5)
        assert metrics["overreliance"] == pytest.approx(1.0)
        assert metrics["underreliance"] == pytest.approx(0.0)


def test_no_ai_consultation():

    responses = [
        {
            "advice_correct": True,
            "ai_requested": False,
            "decision": "Accept",
            "condition": "none"
        },
        {
            "advice_correct": False,
            "ai_requested": False,
            "decision": "Reject",
            "condition": "neutral"
        }
    ]

    results = calculate_reliance_metrics(responses)

    overall = results["overall"]

    assert overall["total_assigned_trials"] == 2
    assert overall["ai_requested_trials"] == 0
    assert overall["ai_consultation_rate"] == 0.0
    assert overall["reliance_accuracy"] is None
    assert overall["overreliance"] is None
    assert overall["underreliance"] is None


def test_missing_required_column():

    invalid_responses = [
        {
            "advice_correct": True,
            "ai_requested": True,
            "condition": "none"
        }
    ]

    with pytest.raises(ValueError, match="decision"):
        calculate_reliance_metrics(invalid_responses)


def test_empty_input():

    with pytest.raises(ValueError, match="no responses"):
        calculate_reliance_metrics([])
