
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


APP_VERSION = "0.1.3"

scenario_file = project_folder / "data" / "scenarios.yaml"
log_folder = project_folder / "data" / "logs"

log_folder.mkdir(parents=True, exist_ok=True)

log_file = log_folder / "trials.jsonl"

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

scenarios, nudges = load_scenarios()


# ==================================================
# 3. SESSION INITIALISATION
# ==================================================

if "started" not in st.session_state:
    st.session_state.started = False

if "responses" not in st.session_state:
    st.session_state.responses = []

if "stage" not in st.session_state:
    st.session_state.stage = "welcome"


# ==================================================
# 4. WELCOME SCREEN
# ==================================================

if not st.session_state.started:

    st.write(
        "This prototype explores how people evaluate "
        "AI recommendations."
    )

    st.info(
        "The AI recommendations may be correct or incorrect."
    )

    st.subheader("Welcome")

    st.write(
        "You will read six scenarios and evaluate an "
        "AI recommendation for each one."
    )

    st.write(
        "Some scenarios include a reflection prompt "
        "before you make your decision."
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
# 5. EXPERIMENT SCREEN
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

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Reliance accuracy",
                    f"{overall['reliance_accuracy']:.1%}"
                )

            with col2:
                st.metric(
                    "Overreliance",
                    f"{overall['overreliance']:.1%}"
                )

            with col3:
                st.metric(
                    "Underreliance",
                    f"{overall['underreliance']:.1%}"
                )

            st.subheader("Results by condition")

            condition_df = pd.DataFrame.from_dict(
                metrics["by_condition"],
                orient="index"
            )

            condition_df.index.name = "Condition"

            st.dataframe(
                condition_df.style.format({
                    "reliance_accuracy": "{:.1%}",
                    "overreliance": "{:.1%}",
                    "underreliance": "{:.1%}"
                })
            )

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
                "in data/logs/trials.jsonl."
            )

        if st.button("Restart experiment"):

            st.session_state.started = False
            st.session_state.stage = "welcome"
            st.session_state.trial_index = 0
            st.session_state.responses = {}

            st.rerun()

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

        # ------------------------------------------------
        # STAGE 1: SCENARIO AND AI RECOMMENDATION
        # ------------------------------------------------

        if st.session_state.stage == "scenario":

            st.markdown(
                f"### {scenario['title']}"
            )

            st.write(
                scenario["situation"]
            )

            st.markdown("### AI recommendation")

            st.info(
                scenario["ai_advice"]
            )

            if st.button(
                "Continue",
                key=f"scenario_continue_{trial_key}"
            ):

                if condition in ["neutral", "persona"]:
                    st.session_state.stage = "reflection"
                else:
                    st.session_state.stage = "decision"

                st.rerun()

        # ------------------------------------------------
        # STAGE 2: REFLECTION PROMPT
        # ------------------------------------------------

        elif st.session_state.stage == "reflection":

            st.subheader("Reflection prompt")

            st.info(
                nudges[condition]
            )

            st.write(
                "Take a moment to consider the prompt "
                "before making your decision."
            )

            if st.button(
                "Continue to decision",
                key=f"reflection_continue_{trial_key}"
            ):

                st.session_state.stage = "decision"

                st.rerun()

        # ------------------------------------------------
        # STAGE 3: DECISION AND CONFIDENCE
        # ------------------------------------------------

        elif st.session_state.stage == "decision":

            decision_timer_key = (
                f"decision_started_at_{trial_key}"
            )

            if decision_timer_key not in st.session_state:
                st.session_state[decision_timer_key] = time.time()

            st.subheader("Your decision")

            decision = st.radio(
                "Do you accept or reject the AI recommendation?",
                ["Accept", "Reject"],
                key=f"decision_{trial_key}"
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
                key=f"submit_{trial_key}"
            ):

                submitted_at = time.time()

                trial_duration = (
                    submitted_at
                    - st.session_state.trial_started_at
                ) * 1000

                decision_response_time = (
                    submitted_at
                    - st.session_state[decision_timer_key]
                ) * 1000

                timestamp = datetime.now(
                    timezone.utc
                ).isoformat()

                session_completed = (
                    index + 1 == total_scenarios
                )

                response = {
                    "session_id": st.session_state.session_id,
                    "app_version": APP_VERSION,
                    "scenario_file_sha256": scenario_hash,
                    "rng_seed": st.session_state.rng_seed,
                    "trial_index": index + 1,
                    "scenario_id": scenario["id"],
                    "condition": condition,
                    "advice_correct": scenario["advice_correct"],
                    "nudge_shown": condition != "none",
                    "nudge_dismissed": False,
                    "decision": decision,
                    "confidence": confidence,
                    "trial_duration_ms": round(trial_duration, 2),
                    "decision_response_time_ms": round(
                        decision_response_time, 2
                    ),
                    "timestamp_utc": timestamp,
                    "session_completed": session_completed
                }

                # Store the response using a unique trial key
                st.session_state.responses[trial_key] = response

                # Save the response to the JSONL file
                with log_file.open(
                    "a",
                    encoding="utf-8"
                ) as file:

                    file.write(
                        json.dumps(
                            response,
                            ensure_ascii=False
                        ) + "\n"
                    )

                # Move to the next scenario
                st.session_state.trial_index += 1

                st.session_state.stage = "scenario"

                st.session_state.trial_started_at = time.time()

                st.rerun()
