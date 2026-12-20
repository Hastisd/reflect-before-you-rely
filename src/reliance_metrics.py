
import pandas as pd


def calculate_reliance_metrics(responses):
    """
    Calculate AI consultation and appropriate reliance metrics.

    Consultation rate includes all assigned trials.

    Reliance metrics include only trials in which
    participants requested AI advice.
    """

    df = pd.DataFrame(responses)

    if df.empty:
        raise ValueError("There are no responses to analyse.")

    required_columns = [
        "advice_correct",
        "ai_requested",
        "decision",
        "condition"
    ]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    # Check that AI consultation values are Boolean
    if not df["ai_requested"].isin([True, False]).all():
        raise ValueError("ai_requested must contain Boolean values.")

    # Separate trials where participants requested AI
    ai_trials = df[df["ai_requested"] == True].copy()

    # Calculate appropriate reliance only for AI-requested trials
    if not ai_trials.empty:

        ai_trials["appropriate_decision"] = (
            (
                (ai_trials["advice_correct"] == True)
                & (ai_trials["decision"] == "Accept")
            )
            |
            (
                (ai_trials["advice_correct"] == False)
                & (ai_trials["decision"] == "Reject")
            )
        )

    # ------------------------------------------
    # GROUP METRICS FUNCTION
    # ------------------------------------------

    def calculate_group_metrics(group):

        if group.empty:

            return {
                "reliance_accuracy": None,
                "overreliance": None,
                "underreliance": None,
                "total_trials": 0,
                "correct_advice_trials": 0,
                "incorrect_advice_trials": 0
            }

        correct_advice = group[
            group["advice_correct"] == True
        ]

        incorrect_advice = group[
            group["advice_correct"] == False
        ]

        return {
            # Proportion of appropriate decisions
            "reliance_accuracy": (
                group["appropriate_decision"].mean()
            ),

            # Proportion of incorrect AI recommendations accepted
            "overreliance": (
                (
                    incorrect_advice["decision"] == "Accept"
                ).mean()
                if not incorrect_advice.empty
                else None
            ),

            # Proportion of correct AI recommendations rejected
            "underreliance": (
                (
                    correct_advice["decision"] == "Reject"
                ).mean()
                if not correct_advice.empty
                else None
            ),

            "total_trials": len(group),

            "correct_advice_trials": len(correct_advice),

            "incorrect_advice_trials": len(incorrect_advice)
        }

    # ------------------------------------------
    # OVERALL METRICS
    # ------------------------------------------

    overall_metrics = calculate_group_metrics(ai_trials)

    overall_metrics["total_assigned_trials"] = len(df)

    overall_metrics["ai_requested_trials"] = len(ai_trials)

    overall_metrics["ai_consultation_rate"] = (
        df["ai_requested"].mean()
    )

    # ------------------------------------------
    # METRICS BY ASSIGNED CONDITION
    # ------------------------------------------

    condition_metrics = {}

    for condition in ["none", "neutral", "persona"]:

        assigned_group = df[
            df["condition"] == condition
        ]

        requested_group = ai_trials[
            ai_trials["condition"] == condition
        ]

        if not assigned_group.empty:

            metrics = calculate_group_metrics(
                requested_group
            )

            metrics["total_assigned_trials"] = len(
                assigned_group
            )

            metrics["ai_requested_trials"] = len(
                requested_group
            )

            metrics["ai_consultation_rate"] = (
                assigned_group["ai_requested"].mean()
            )

            condition_metrics[condition] = metrics

    return {
        "overall": overall_metrics,
        "by_condition": condition_metrics
    }
