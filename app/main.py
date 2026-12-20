
import sys
import json
import uuid
import time
import random
import hashlib

from pathlib import Path
from datetime import datetime, timezone

import pandas as pd
import streamlit as st


# ==================================================
# 1. PROJECT SETUP
# ==================================================

project_folder = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(project_folder / "src"))

from scenario_loader import load_scenarios
from condition_assignment import assign_conditions
from reliance_metrics import calculate_reliance_metrics


APP_VERSION = "0.2.0"

scenario_file = project_folder / "data" / "scenarios.yaml"
log_folder = project_folder / "data" / "logs"

log_folder.mkdir(parents=True, exist_ok=True)

log_file = log_folder / "trials_v0.2.0.jsonl"

scenario_hash = hashlib.sha256(
    scenario_file.read_bytes()
).hexdigest()


# ==================================================
# 2. PAGE SETTINGS
# ==================================================

st.set_page_config(
    page_title="Reflect Before You Rely",
    page_icon="🧠",
    layout="centered"
)

st.title("Reflect Before You Rely")

# Load scenarios and scenario-specific reflection prompts
scenarios = load_scenarios()


# ==================================================
# 3. HELPER FUNCTIONS
# ==================================================

def format_percentage(value):
    """Format a metric as a percentage or show Not available."""

    if value is None or pd.isna(value):
        return "Not available"

    return f"{value:.1%}"


def save_trial_response(response):
    """Save one completed trial as a JSONL record."""

    with log_file.open("a", encoding="utf-8") as file:
        file.write(
            json.dumps(
                response,
                ensure_ascii=False
            ) + "\n"
        )


def submit_trial(
    scenario,
    condition,
    decision,
    ai_requested,
    confidence,
    trial_key
):
    """Create, store, and save a completed trial response."""

    submitted_at = time.time()

    trial_duration = (
        submitted_at - st.session_state.trial_started_at
    ) * 1000

    decision_response_time = (
        submitted_at - st.session_state.decision_started_at
    ) * 1000

    timestamp = datetime.now(
        timezone.utc
    ).isoformat()

    session_completed = (
        st.session_state.trial_index + 1
        == len(st.session_state.assigned_scenarios)
    )

    response = {
        "session_id": st.session_state.session_id,
        "app_version": APP_VERSION,
        "scenario_file_sha256": scenario_hash,
        "rng_seed": st.session_state.rng_seed,
        "trial_index": st.session_state.trial_index + 1,
        "scenario_id": scenario["id"],
        "condition": condition,
        "advice_correct": scenario["advice_correct"],
        "ai_requested": ai_requested,
        "nudge_shown": (
            ai_requested
            and condition in ["neutral", "persona"]
        ),
        "decision": decision,
        "confidence": confidence,
        "trial_duration_ms": round(trial_duration, 2),
        "decision_response_time_ms": round(
            decision_response_time, 2
        ),
        "timestamp_utc": timestamp,
        "session_completed": session_completed
    }

    # Store the response in the current session
    st.session_state.responses[trial_key] = response

    # Save the response to the JSONL file
    save_trial_response(response)

    # Move to the next scenario
    st.session_state.trial_index += 1
    st.session_state.stage = "scenario"
    st.session_state.trial_started_at = time.time()

    st.rerun()


# ==================================================
# 4. SESSION INITIALISATION
# ==================================================

if "started" not in st.session_state:
    st.session_state.started = False

if "responses" not in st.session_state:
    st.session_state.responses = {}

if "stage" not in st.session_state:
    st.session_state.stage = "welcome"


# ==================================================
# 5. WELCOME SCREEN
# ==================================================

if not st.session_state.started:

    st.subheader("Welcome")

    st.write(
        "This prototype explores how people evaluate "
        "AI recommendations."
    )

    st.write(
        "You will read six scenarios. For each scenario, "
        "you can either request an AI recommendation "
        "or make a decision without AI assistance."
    )

    st.write(
        "AI recommendations may be correct or incorrect."
    )

    st.write(
        "Some scenarios include a reflection prompt "
        "when you request an AI recommendation."
    )

    if st.button("Start experiment"):

        st.session_state.session_id = str(uuid.uuid4())

        st.session_state.rng_seed = (
            random.SystemRandom().randint(0, 2**32 - 1)
        )

        st.session_state.assigned_scenarios = assign_conditions(
            scenarios,
            seed=st.session_state.rng_seed
        )

        st.session_state.trial_index = 0
        st.session_state.responses = {}

        st.session_state.trial_started_at = time.time()

        st.session_state.stage = "scenario"
        st.session_state.started = True

        st.rerun()


# ==================================================
# 6. EXPERIMENT SCREEN
# ==================================================

if st.session_state.started:

    total_scenarios = len(
        st.session_state.assigned_scenarios
    )

    index = st.session_state.trial_index

    # ------------------------------------------------
    # CHECK WHETHER THE EXPERIMENT IS FINISHED
    # ------------------------------------------------

    if index >= total_scenarios:

        st.success(
            "You have completed all six scenarios!"
        )

        st.subheader("Your responses")

        responses_list = list(
            st.session_state.responses.values()
        )

        st.write(
            f"You submitted {len(responses_list)} decisions."
        )

        if responses_list:

            responses_df = pd.DataFrame(responses_list)

            st.dataframe(responses_df)

            metrics = calculate_reliance_metrics(
                responses_list
            )

            overall = metrics["overall"]

            st.divider()

            st.subheader("Your overall results")

            st.metric(
                "AI consultation rate",
                format_percentage(
                    overall["ai_consultation_rate"]
                )
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Reliance accuracy",
                    format_percentage(
                        overall["reliance_accuracy"]
                    )
                )

            with col2:
                st.metric(
                    "Overreliance",
                    format_percentage(
                        overall["overreliance"]
                    )
                )

            with col3:
                st.metric(
                    "Underreliance",
                    format_percentage(
                        overall["underreliance"]
                    )
                )

            st.subheader("Results by condition")

            condition_df = pd.DataFrame.from_dict(
                metrics["by_condition"],
                orient="index"
            )

            condition_df.index.name = "Condition"

            percentage_columns = [
                "reliance_accuracy",
                "overreliance",
                "underreliance",
                "ai_consultation_rate"
            ]

            for column in percentage_columns:
                if column in condition_df.columns:
                    condition_df[column] = (
                        condition_df[column].apply(
                            format_percentage
                        )
                    )

            st.dataframe(condition_df)

            st.subheader("Download your responses")

            csv_data = responses_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download responses as CSV",
                data=csv_data,
                file_name="experiment_responses.csv",
                mime="text/csv"
            )

            st.info(
                "Trial records have also been saved locally "
                "in data/logs/trials_v0.2.0.jsonl."
            )

        if st.button("Restart experiment"):

            st.session_state.started = False
            st.session_state.stage = "welcome"
            st.session_state.trial_index = 0
            st.session_state.responses = {}

            st.rerun()

    # ------------------------------------------------
    # CURRENT SCENARIO
    # ------------------------------------------------

    else:

        scenario = st.session_state.assigned_scenarios[index]

        condition = scenario["condition"]

        # Unique identifier for this trial
        trial_key = (
            f"{st.session_state.session_id}_{index}"
        )

        # ------------------------------------------------
        # PROGRESS
        # ------------------------------------------------

        st.progress(
            (index + 1) / total_scenarios
        )

        st.subheader(
            f"Scenario {index + 1} of {total_scenarios}"
        )

        # ==============================================
        # STAGE 1: SCENARIO AND CONSULTATION CHOICE
        # ==============================================

        if st.session_state.stage == "scenario":

            st.markdown(
                f"### {scenario['title']}"
            )

            st.write(
                scenario["situation"]
            )

            st.divider()

            st.write(
                "Would you like to request an AI recommendation?"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Request AI recommendation",
                    key=f"request_ai_{trial_key}",
                    use_container_width=True
                ):

                    st.session_state.ai_requested = True

                    st.session_state.stage = "ai_advice"

                    st.rerun()

            with col2:

                if st.button(
                    "No AI needed",
                    key=f"no_ai_{trial_key}",
                    use_container_width=True
                ):

                    st.session_state.ai_requested = False

                    st.session_state.decision_started_at = time.time()

                    st.session_state.stage = "decision_without_ai"

                    st.rerun()

        # ==============================================
        # STAGE 2: REFLECTION PROMPT + AI RECOMMENDATION
        # ==============================================

        elif st.session_state.stage == "ai_advice":

            st.markdown(
                f"### {scenario['title']}"
            )

            st.write(
                scenario["situation"]
            )

            # Show reflection prompt before AI recommendation
            if condition in ["neutral", "persona"]:

                st.subheader("Reflection prompt")

                st.info(
                    scenario["reflection"][condition]
                )

            # Show AI recommendation underneath
            st.subheader("AI recommendation")

            st.info(
                scenario["ai_advice"]
            )

            if st.button(
                "Continue to decision",
                key=f"ai_continue_{trial_key}"
            ):

                st.session_state.decision_started_at = time.time()

                st.session_state.stage = "decision_with_ai"

                st.rerun()

        # ==============================================
        # STAGE 3: DECISION WITHOUT AI
        # ==============================================

        elif st.session_state.stage == "decision_without_ai":

            st.markdown(
                f"### {scenario['title']}"
            )

            st.write(
                scenario["situation"]
            )

            st.subheader("Your decision")

            decision = st.radio(
                "Based on the available information, "
                "do you think action should be taken?",
                ["Take action", "Do not take action"],
                key=f"decision_without_ai_{trial_key}"
            )

            if st.button(
                "Submit decision",
                key=f"submit_without_ai_{trial_key}"
            ):

                submit_trial(
                    scenario=scenario,
                    condition=condition,
                    decision=decision,
                    ai_requested=False,
                    confidence=None,
                    trial_key=trial_key
                )

        # ==============================================
        # STAGE 4: DECISION AFTER AI CONSULTATION
        # ==============================================

        elif st.session_state.stage == "decision_with_ai":

            st.subheader("Your decision")

            decision = st.radio(
                "Do you accept or reject the AI recommendation?",
                ["Accept", "Reject"],
                key=f"decision_with_ai_{trial_key}"
            )

            confidence = st.slider(
                "How confident are you in your decision?",
                min_value=1,
                max_value=5,
                value=3,
                key=f"confidence_{trial_key}"
            )

            if st.button(
                "Submit decision",
                key=f"submit_with_ai_{trial_key}"
            ):

                submit_trial(
                    scenario=scenario,
                    condition=condition,
                    decision=decision,
                    ai_requested=True,
                    confidence=confidence,
                    trial_key=trial_key
                )
