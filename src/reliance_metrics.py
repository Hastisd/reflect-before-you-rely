
import pandas as pd


def calculate_reliance_metrics(responses):
    """
    Calculate reliance metrics overall and separately
    for each experimental condition.
    """

    df = pd.DataFrame(responses)

    if df.empty:
        raise ValueError("There are no responses to analyse.")

    required_columns = ["advice_correct", "decision", "condition"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    # Was the participant's decision appropriate?
    df["appropriate_decision"] = (
        (
            (df["advice_correct"] == True)
            & (df["decision"] == "Accept")
        )
        |
        (
            (df["advice_correct"] == False)
            & (df["decision"] == "Reject")
        )
    )

    def calculate_group_metrics(group):

        correct_advice = group[group["advice_correct"] == True]
        incorrect_advice = group[group["advice_correct"] == False]

        return {
            "reliance_accuracy": group["appropriate_decision"].mean(),

            "overreliance": (
                incorrect_advice["decision"] == "Accept"
            ).mean(),

            "underreliance": (
                correct_advice["decision"] == "Reject"
            ).mean(),

            "total_trials": len(group),

            "correct_advice_trials": len(correct_advice),

            "incorrect_advice_trials": len(incorrect_advice)
        }

    # Calculate metrics across all trials
    overall_metrics = calculate_group_metrics(df)

    # Calculate metrics separately for each condition
    condition_metrics = {}

    for condition in ["none", "neutral", "persona"]:

        group = df[df["condition"] == condition]

        if not group.empty:
            condition_metrics[condition] = calculate_group_metrics(group)

    return {
        "overall": overall_metrics,
        "by_condition": condition_metrics
    }
