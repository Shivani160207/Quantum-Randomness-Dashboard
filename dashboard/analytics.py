
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

EXPERIMENT_FILE = DATA_DIR / "experiments.csv"
OUTCOME_FILE = DATA_DIR / "outcomes.csv"


def render_analytics():

    st.title("📊 Quantum Experiment Analytics")

    st.write(
        "Analyze and monitor your quantum experiments."
    )

    st.divider()

    if not EXPERIMENT_FILE.exists():

        st.info("No experiment history available yet.")
        return

    history_df = pd.read_csv(EXPERIMENT_FILE)

    if history_df.empty:

        st.info("Run an experiment to view analytics.")
        return

    outcomes_df = (
        pd.read_csv(OUTCOME_FILE)
        if OUTCOME_FILE.exists()
        else pd.DataFrame()
    )

    # Metrics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Experiments",
        len(history_df)
    )

    col2.metric(
        "Active Modules",
        history_df["Module"].nunique()
    )

    col3.metric(
        "Total Measurements",
        int(history_df["Measurements"].sum())
    )

    st.divider()

    # Experiment activity
    st.subheader("Experiments by Module")

    module_counts = (
        history_df["Module"]
        .value_counts()
        .reset_index()
    )

    module_counts.columns = [
        "Module",
        "Experiments"
    ]

    fig1 = px.bar(
        module_counts,
        x="Module",
        y="Experiments",
        color="Module",
        title="Experiment Activity"
    )

    fig1.update_layout(template="plotly_dark")

    st.plotly_chart(fig1, width="stretch")

    # Outcome distribution
    if not outcomes_df.empty:

        st.divider()

        st.subheader("Outcome Distribution")

        available_modules = outcomes_df["Module"].unique()

        selected_module = st.selectbox(
            "Select Module",
            available_modules
        )

        filtered = outcomes_df[
            outcomes_df["Module"] == selected_module
        ]

        combined = (
            filtered.groupby("Outcome", as_index=False)
            ["Frequency"].sum()
        )

        fig2 = px.bar(
            combined,
            x="Outcome",
            y="Frequency",
            title=f"{selected_module} Distribution"
        )

        fig2.update_xaxes(type="category")
        fig2.update_layout(template="plotly_dark")

        st.plotly_chart(fig2, width="stretch")

    # History
    st.divider()

    st.subheader("Complete Experiment History")

    st.dataframe(
        history_df,
        width="stretch",
        hide_index=True
    )

    # Downloads
    st.download_button(
        "Download Experiment History",
        history_df.to_csv(index=False),
        file_name="experiment_history.csv",
        mime="text/csv"
    )

    if not outcomes_df.empty:

        st.download_button(
            "Download Outcome History",
            outcomes_df.to_csv(index=False),
            file_name="outcome_history.csv",
            mime="text/csv"
        )
