
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import uuid
from pathlib import Path
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from quantum_modules.dice import generate_dice_rolls
from quantum_modules.item_picker import quantum_item_picker
from datetime import datetime
from collections import Counter
from report_generator import generate_pdf_report
from dashboard.analytics import render_analytics
from quantum_modules.comparison import (
    quantum_random_bits,
    classical_random_bits,
    calculate_statistics,
    randomness_quality_test,
    calculate_entropy,
    runs_test,
    autocorrelation_test
)
st.set_page_config(
    page_title="Quantum Randomness Dashboard",
    page_icon="⚛️",
    layout="wide"
)
if "navigation" not in st.session_state:
    st.session_state.navigation = "Home"
# Session state
if "random_bit_data" not in st.session_state:
    st.session_state.random_bit_data = None
if "coin_history" not in st.session_state:
    st.session_state.coin_history = []
if "coin_result" not in st.session_state:
    st.session_state.coin_result = None

if "total_experiments" not in st.session_state:
    st.session_state.total_experiments = 0
if "experiment_history" not in st.session_state:
    st.session_state.experiment_history = []

if "outcome_history" not in st.session_state:
    st.session_state.outcome_history = []
# Simulator
simulator = AerSimulator()

# Sidebar styling and navigation
st.markdown(
    """
    <style>
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #111A30 0%, #0D1426 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.18);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #AAB6CC;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label {
        color: #C4B5FD;
        font-size: 0.76rem;
        font-weight: 750;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 0.65rem;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        border-radius: 9px;
        padding: 0.28rem 0.42rem;
        transition: background-color 0.18s ease;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: rgba(139, 92, 246, 0.12);
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] p {
        color: #E2E8F0;
        font-weight: 500;
    }
    .sidebar-brand {
        padding: 1.05rem 0.9rem;
        margin: 0.25rem 0 1.2rem 0;
        border: 1px solid rgba(139, 92, 246, 0.30);
        border-radius: 14px;
        background: linear-gradient(135deg, rgba(109, 76, 190, 0.20),
                                    rgba(14, 116, 144, 0.12));
    }
    .sidebar-brand-title {
        color: #F8FAFC;
        font-size: 1.12rem;
        font-weight: 800;
        line-height: 1.3;
    }
    .sidebar-brand-subtitle {
        color: #AAB6CC;
        font-size: 0.76rem;
        margin-top: 0.45rem;
        line-height: 1.45;
    }
    .sidebar-section {
        color: #A78BFA;
        font-size: 0.70rem;
        font-weight: 800;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        margin: 1rem 0 0.35rem 0;
    }
    .sidebar-footer {
        margin-top: 1.5rem;
        padding: 0.85rem;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.18);
        background: rgba(30, 41, 59, 0.45);
        color: #CBD5E1;
        font-size: 0.78rem;
        line-height: 1.55;
    }
    .sidebar-footer strong {
        color: #F8FAFC;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="sidebar-brand-title">⚛️ Quantum Dashboard</div>
        <div class="sidebar-brand-subtitle">
            Quantum Randomness Laboratory<br>
            Explore • Generate • Analyse
        </div>
    </div>
    <div class="sidebar-section">Workspace</div>
    """,
    unsafe_allow_html=True
)

menu = st.sidebar.radio(
    "Navigate to",
    [
        "Home",
        "Quantum Coin Flip",
        "Random Bit Generator",
        "Dice Simulator",
        "Random Item Picker",
        "Quantum vs Classical Comparison",
        "Analytics"
    ],
    key="navigation"
)

st.sidebar.markdown(
    f"""
    <div class="sidebar-footer">
        <strong>Active workspace</strong><br>
        {menu}<br><br>
        <strong>Technology</strong><br>
        Python · Qiskit · Streamlit<br>
        <span style="color:#94A3B8;">Qiskit Aer simulation environment</span>
    </div>
    """,
    unsafe_allow_html=True
)

# Permanent experiment storage

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

EXPERIMENT_FILE = DATA_DIR / "experiments.csv"
OUTCOME_FILE = DATA_DIR / "outcomes.csv"


def append_to_csv(data, file_path):

    df = pd.DataFrame(data)

    df.to_csv(
        file_path,
        mode="a",
        header=not file_path.exists() or file_path.stat().st_size == 0,
        index=False
    )


def log_experiment(module, measurements, outcomes):

    experiment_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    # Save experiment summary
    experiment_record = [{
        "Experiment_ID": experiment_id,
        "Timestamp": timestamp,
        "Module": module,
        "Measurements": measurements
    }]

    append_to_csv(
        experiment_record,
        EXPERIMENT_FILE
    )

    # Save individual outcome frequencies
    outcome_records = []

    for outcome, frequency in outcomes.items():

        outcome_records.append({
            "Experiment_ID": experiment_id,
            "Timestamp": timestamp,
            "Module": module,
            "Outcome": str(outcome),
            "Frequency": int(frequency)
        })

    if outcome_records:
        append_to_csv(
            outcome_records,
            OUTCOME_FILE
        )

    # Maintain current session analytics
    st.session_state.experiment_history.extend(
        experiment_record
    )

    st.session_state.outcome_history.extend(
        outcome_records
    )

    return experiment_id

def navigate_to(page):
    st.session_state.navigation = page
# Quantum coin flip function
def quantum_coin_flip(shots):

    qc = QuantumCircuit(1, 1)

    qc.h(0)
    qc.measure(0, 0)

    compiled = transpile(qc, simulator)

    result = simulator.run(
        compiled,
        shots=shots
    ).result()

    counts = result.get_counts()

    return counts, qc.draw(output="text")


# HOME
if menu == "Home":

    # Hero section
    st.markdown(
        """
        <div style="
            padding: 30px 32px;
            border-radius: 18px;
            background: linear-gradient(115deg, #191D3A 0%, #252052 55%, #123B50 100%);
            border: 1px solid rgba(139, 92, 246, 0.35);
            margin-bottom: 22px;
        ">
            <div style="font-size: 13px; letter-spacing: 2px; color: #B9A7FF;
                        font-weight: 700; text-transform: uppercase;">
                Quantum computing • Randomness laboratory
            </div>
            <h1 style="font-size: 34px; margin: 12px 0 8px 0; color: #F8FAFC;">
                Quantum Randomness Dashboard
            </h1>
            <p style="font-size: 16px; color: #D5D9E8; margin-bottom: 0;">
                Explore quantum measurement, generate random outcomes, and
                evaluate statistical properties through an interactive
                experimentation workspace.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Key project metrics
    st.subheader("Workspace Overview")
    metric_cols = st.columns(4)

    with metric_cols[0]:
        st.metric("Experiment Modules", "4")
    with metric_cols[1]:
        st.metric("Maximum Qubits", "16")
    with metric_cols[2]:
        st.metric("Experiments Logged", st.session_state.total_experiments)
    with metric_cols[3]:
        st.metric("Workspace Status", "Ready")

    st.divider()

    st.subheader("Explore Experiments")
    st.caption("Choose a module to open its quantum experiment workspace.")

    modules = [
        {
            "title": "🪙 Quantum Coin Flip",
            "description": "Simulate a Hadamard-based qubit measurement and explore heads-or-tails outcomes.",
            "page": "Quantum Coin Flip",
            "tag": "1 QUBIT",
        },
        {
            "title": "🔢 Random Bit Generator",
            "description": "Generate configurable binary sequences and inspect their decimal values and distribution.",
            "page": "Random Bit Generator",
            "tag": "2–16 QUBITS",
        },
        {
            "title": "🎲 Quantum Dice Simulator",
            "description": "Generate six-sided dice outcomes using quantum measurement and rejection sampling.",
            "page": "Dice Simulator",
            "tag": "DICE • 1–6",
        },
        {
            "title": "🎯 Random Item Picker",
            "description": "Select items from your own list using quantum-generated indices.",
            "page": "Random Item Picker",
            "tag": "CUSTOM INPUT",
        },
        {
            "title": "⚖️ Quantum vs Classical",
            "description": "Compare simulated quantum bits with a classical PRNG using statistical diagnostics.",
            "page": "Quantum vs Classical Comparison",
            "tag": "COMPARISON LAB",
        },
        {
            "title": "📊 Analytics Dashboard",
            "description": "Review saved experiment history, outcome frequencies, and usage summaries.",
            "page": "Analytics",
            "tag": "HISTORY & INSIGHTS",
        },
    ]

    for row_start in range(0, len(modules), 2):
        card_cols = st.columns(2, gap="large")
        for col, module in zip(card_cols, modules[row_start:row_start + 2]):
            with col:
                with st.container(border=True):
                    st.caption(module["tag"])
                    st.markdown(f"### {module['title']}")
                    st.write(module["description"])
                    st.button(
                        f"Open {module['page']}",
                        key=f"home_open_{row_start}_{module['page']}",
                        use_container_width=True,
                        on_click=navigate_to,
                        args=(module["page"],)
                    )

    st.divider()

    st.subheader("Technology Stack")
    tech_cols = st.columns(5)
    technologies = [
        ("Qiskit", "Quantum circuits"),
        ("Qiskit Aer", "Circuit simulation"),
        ("Python", "Core logic"),
        ("Streamlit", "Dashboard UI"),
        ("Plotly", "Visual analytics"),
    ]

    for col, (technology, purpose) in zip(tech_cols, technologies):
        with col:
            with st.container(border=True):
                st.markdown(f"**{technology}**")
                st.caption(purpose)

    st.info(
        "Research note: quantum experiments in this application run on "
        "the Qiskit Aer simulator. They do not represent measurements from "
        "physical quantum hardware."
    )


# QUANTUM COIN FLIP
elif menu == "Quantum Coin Flip":

    st.markdown(
        "<div style='padding:22px 26px;border-radius:16px;"
        "background:linear-gradient(110deg,#191D3A,#252052 58%,#123B50);"
        "border:1px solid rgba(139,92,246,.35);margin-bottom:18px;'>"
        "<div style='color:#B9A7FF;font-size:12px;font-weight:700;"
        "letter-spacing:1.8px;'>QUANTUM EXPERIMENT · 01</div>"
        "<h1 style='color:#F8FAFC;margin:8px 0;'>🪙 Quantum Coin Flip</h1>"
        "<p style='color:#D5D9E8;margin:0;'>Explore how a Hadamard gate puts a qubit "
        "into an equal superposition before measurement.</p></div>",
        unsafe_allow_html=True
    )

    st.subheader("Configure experiment")
    control_col, action_col = st.columns([2, 1], vertical_alignment="bottom")
    with control_col:
        shots = st.selectbox(
            "Number of measurements",
            [100, 500, 1000, 5000, 10000],
            index=2,
            key="coin_shots"
        )
    with action_col:
        run_coin = st.button(
            "▶ Run quantum coin flip",
            type="primary",
            use_container_width=True
        )

    if run_coin:
        with st.spinner("Executing quantum circuit..."):
            counts, circuit = quantum_coin_flip(shots)
            zeros = counts.get("0", 0)
            ones = counts.get("1", 0)

            log_experiment(
                "Coin Flip",
                shots,
                {"Heads (0)": zeros, "Tails (1)": ones}
            )

            coin_result = {
                "shots": shots,
                "heads": zeros,
                "tails": ones,
                "circuit": circuit,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            st.session_state.coin_result = coin_result
            st.session_state.coin_history.append({
                "Timestamp": coin_result["timestamp"],
                "Shots": shots,
                "Heads": zeros,
                "Tails": ones
            })
            st.session_state.total_experiments += 1
        st.success("Quantum experiment completed successfully.")

    result = st.session_state.coin_result

    if result is not None:
        zeros = result["heads"]
        ones = result["tails"]
        total = result["shots"]
        heads_pct = zeros / total * 100
        tails_pct = ones / total * 100

        st.markdown("### Experiment results")
        metric_cols = st.columns(3)
        with metric_cols[0]:
            with st.container(border=True):
                st.caption("HEADS · |0⟩")
                st.metric("Heads", f"{zeros:,}", f"{heads_pct:.2f}%")
        with metric_cols[1]:
            with st.container(border=True):
                st.caption("TAILS · |1⟩")
                st.metric("Tails", f"{ones:,}", f"{tails_pct:.2f}%")
        with metric_cols[2]:
            with st.container(border=True):
                st.caption("TOTAL MEASUREMENTS")
                st.metric("Shots", f"{total:,}")

        st.markdown("### Outcome probability")
        probability_df = pd.DataFrame({
            "Outcome": ["Heads (0)", "Tails (1)"],
            "Probability (%)": [heads_pct, tails_pct]
        })
        probability_fig = px.bar(
            probability_df,
            x="Probability (%)",
            y="Outcome",
            orientation="h",
            color="Outcome",
            text=probability_df["Probability (%)"].map(lambda value: f"{value:.2f}%"),
            color_discrete_sequence=["#8B5CF6", "#22C5A5"],
            range_x=[0, 100],
            title="Measured outcome probability"
        )
        probability_fig.update_layout(
            template="plotly_dark",
            height=300,
            showlegend=False,
            xaxis_title="Observed probability (%)",
            yaxis_title="",
            margin=dict(l=10, r=20, t=55, b=20)
        )
        probability_fig.update_traces(textposition="inside")
        st.plotly_chart(probability_fig, use_container_width=True)

        deviation = abs(heads_pct - 50)
        st.caption(
            f"Heads differs from the ideal 50% probability by {deviation:.2f} "
            "percentage points in this sample. Small deviations are expected "
            "in finite measurements."
        )

        with st.expander("View quantum circuit"):
            st.code(result["circuit"])
            st.caption(
                "The circuit applies a Hadamard gate and measures one qubit. "
                "Results are produced by Qiskit Aer simulation."
            )

        st.download_button(
            "⬇ Download this experiment as CSV",
            data=pd.DataFrame([{
                "Timestamp": result["timestamp"],
                "Measurements": total,
                "Heads": zeros,
                "Tails": ones,
                "Heads Probability (%)": round(heads_pct, 4),
                "Tails Probability (%)": round(tails_pct, 4)
            }]).to_csv(index=False),
            file_name="quantum_coin_flip_result.csv",
            mime="text/csv",
            use_container_width=False
        )
    else:
        st.info("Choose the number of measurements and run an experiment to see the results here.")

    if st.session_state.coin_history:
        st.divider()
        st.subheader("Experiment history")
        history_df = pd.DataFrame(st.session_state.coin_history)
        st.dataframe(history_df, use_container_width=True, hide_index=True)

# RANDOM BIT GENERATOR
elif menu == "Random Bit Generator":

    st.markdown(
        """
        <div style="
            padding: 24px 28px;
            border-radius: 16px;
            background: linear-gradient(110deg, #191D3A, #252052 58%, #123B50);
            border: 1px solid rgba(139, 92, 246, .35);
            margin-bottom: 20px;">
            <div style="color:#B9A7FF;font-size:12px;font-weight:700;
                        letter-spacing:1.8px;">
                QUANTUM EXPERIMENT · 02
            </div>
            <h1 style="color:#F8FAFC;margin:8px 0;">
                🔢 Quantum Random Bit Generator
            </h1>
            <p style="color:#D5D9E8;margin:0;">
                Generate binary outcomes from Hadamard-based quantum circuits,
                inspect the measured sequences, and explore their frequency distribution.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("Configure experiment")
    control_col, action_col = st.columns([1, 1], vertical_alignment="bottom")

    with control_col:
        qubits = st.slider(
            "Number of qubits",
            min_value=2,
            max_value=16,
            value=8,
            key="random_bit_qubits",
            help="Each measurement produces one binary string with this many bits."
        )

        shots = st.selectbox(
            "Number of experiments",
            [10, 20, 50, 100, 500, 1000, 5000, 10000],
            index=3,
            key="random_bit_shots"
        )

    with action_col:
        st.markdown(
            f"""
            <div style="padding:12px 14px;border-radius:10px;
                        background:rgba(30,41,59,.55);
                        border:1px solid rgba(148,163,184,.18);">
                <div style="color:#AAB6CC;font-size:12px;">OUTCOME SPACE</div>
                <div style="color:#F8FAFC;font-size:23px;font-weight:750;">
                    {2 ** qubits:,} possible outcomes
                </div>
                <div style="color:#94A3B8;font-size:12px;">
                    {qubits} measured bits per experiment
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        run_random_bits = st.button(
            "▶ Generate quantum random bits",
            type="primary",
            use_container_width=True
        )

    if run_random_bits:
        with st.spinner("Preparing and executing the quantum circuit..."):
            qc = QuantumCircuit(qubits, qubits)

            for i in range(qubits):
                qc.h(i)

            qc.measure(range(qubits), range(qubits))
            compiled = transpile(qc, simulator)

            result = simulator.run(
                compiled,
                shots=shots,
                memory=True
            ).result()

            bit_results = [
                bits.replace(" ", "")
                for bits in result.get_memory()
            ]

            # Build frequencies from the returned measurement memory so that
            # the displayed sequences and distribution use the same data.
            counts = dict(Counter(bit_results))
            decimal_results = [int(bits, 2) for bits in bit_results]

            output_df = pd.DataFrame({
                "Experiment": range(1, len(bit_results) + 1),
                "Binary": bit_results,
                "Decimal": decimal_results
            })

            log_experiment(
                "Random Bit Generator",
                shots,
                counts
            )
            st.session_state.total_experiments += 1

            st.session_state.random_bit_data = {
                "data": output_df,
                "counts": counts,
                "circuit": qc.draw(output="text"),
                "qubits": qubits,
                "shots": shots,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

    saved = st.session_state.random_bit_data

    if saved is not None:
        output_df = saved["data"]
        counts = saved["counts"]
        unique_outcomes = len(counts)
        possible_outcomes = 2 ** saved["qubits"]
        coverage_pct = unique_outcomes / possible_outcomes * 100

        st.success("Quantum random bit experiment completed successfully.")

        st.subheader("Experiment results")
        metric_cols = st.columns(4)

        metric_cols[0].metric("Qubits", saved["qubits"])
        metric_cols[1].metric("Experiments", f'{saved["shots"]:,}')
        metric_cols[2].metric("Unique outcomes", f"{unique_outcomes:,}")
        metric_cols[3].metric("Possible outcomes", f"{possible_outcomes:,}")

        st.caption(
            f"Observed outcome-space coverage: {coverage_pct:.2f}% · "
            f"Generated: {saved['timestamp']}"
        )

        st.divider()
        st.subheader("Generated binary sequences")
        st.caption("A preview of the first 10 measurements is shown below.")

        st.dataframe(
            output_df.head(10),
            use_container_width=True,
            hide_index=True
        )

        with st.expander("View all generated sequences"):
            st.dataframe(
                output_df,
                use_container_width=True,
                hide_index=True,
                height=360
            )

        csv_data = output_df.to_csv(index=False)
        st.download_button(
            "📥 Download all results as CSV",
            data=csv_data,
            file_name="quantum_random_numbers.csv",
            mime="text/csv",
            key="download_random_bits_csv"
        )

        st.divider()
        st.subheader("Measurement frequency distribution")

        # Show the most frequent outcomes to keep the chart readable.
        # Combine the remaining outcomes into a single "Other" category.
        ranked_outcomes = sorted(
            counts.items(),
            key=lambda item: (-item[1], item[0])
        )
        chart_limit = 12
        chart_rows = [
            {"Binary outcome": outcome, "Frequency": frequency}
            for outcome, frequency in ranked_outcomes[:chart_limit]
        ]

        remaining_frequency = sum(
            frequency for _, frequency in ranked_outcomes[chart_limit:]
        )
        if remaining_frequency:
            chart_rows.append({
                "Binary outcome": "Other",
                "Frequency": remaining_frequency
            })

        distribution_df = pd.DataFrame(chart_rows)
        distribution_df["Percentage"] = (
            distribution_df["Frequency"] / saved["shots"] * 100
        )

        fig = px.bar(
            distribution_df.sort_values("Frequency", ascending=True),
            x="Frequency",
            y="Binary outcome",
            orientation="h",
            text="Frequency",
            hover_data={"Percentage": ":.2f"},
            title=f"Top {min(chart_limit, unique_outcomes)} outcomes by frequency",
            color="Frequency",
            color_continuous_scale=["#3B82F6", "#8B5CF6", "#22C5A5"]
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(
            template="plotly_dark",
            height=max(350, 42 * len(distribution_df) + 120),
            xaxis_title="Number of measurements",
            yaxis_title="Binary outcome",
            coloraxis_showscale=False,
            margin=dict(l=20, r=35, t=65, b=25)
        )
        st.plotly_chart(fig, use_container_width=True)

        with st.expander("View complete outcome frequency table"):
            full_distribution_df = pd.DataFrame(
                ranked_outcomes,
                columns=["Binary outcome", "Frequency"]
            )
            full_distribution_df["Percentage"] = (
                full_distribution_df["Frequency"] / saved["shots"] * 100
            )
            st.dataframe(
                full_distribution_df,
                use_container_width=True,
                hide_index=True
            )

        with st.expander("View quantum circuit"):
            st.code(saved["circuit"])
            st.caption(
                "A Hadamard gate is applied to each qubit before measurement. "
                "The outcomes shown here are generated by the Qiskit Aer simulator."
            )

        st.info(
            "Research note: this application uses Qiskit Aer, a quantum circuit "
            "simulator. These results are not measurements from physical quantum "
            "hardware or a certified cryptographic randomness source."
        )

    else:
        st.info(
            "Configure the number of qubits and experiments, then generate "
            "random bits to view the sequences and analysis."
        )


# QUANTUM DICE SIMULATOR
elif menu == "Dice Simulator":

    st.markdown(
        "<div style='padding:24px 28px;border-radius:16px;"
        "background:linear-gradient(110deg,#191D3A,#252052 58%,#123B50);"
        "border:1px solid rgba(139,92,246,.35);margin-bottom:20px;'>"
        "<div style='color:#B9A7FF;font-size:12px;font-weight:700;"
        "letter-spacing:1.8px;'>QUANTUM EXPERIMENT · 03</div>"
        "<h1 style='color:#F8FAFC;margin:8px 0;'>🎲 Quantum Dice Simulator</h1>"
        "<p style='color:#D5D9E8;margin:0;'>Generate six-sided dice outcomes using "
        "three-qubit quantum circuits and unbiased rejection sampling.</p></div>",
        unsafe_allow_html=True
    )

    st.subheader("Configure experiment")
    control_col, action_col = st.columns([2, 1], vertical_alignment="bottom")
    with control_col:
        dice_shots = st.selectbox(
            "Number of dice rolls",
            [10, 50, 100, 500, 1000],
            index=2,
            key="dice_roll_count"
        )
    with action_col:
        run_dice = st.button(
            "▶ Roll quantum dice",
            type="primary",
            use_container_width=True,
            key="run_quantum_dice"
        )

    if run_dice:
        with st.spinner("Generating quantum dice outcomes..."):
            dice_data = generate_dice_rolls(dice_shots)

            # Record accepted dice faces; measurement total includes rejected outcomes.
            dice_counts = Counter(dice_data["rolls"])
            log_experiment(
                "Dice Simulator",
                dice_data["total_measurements"],
                dice_counts
            )
            st.session_state.total_experiments += 1
            st.session_state.dice_data = dice_data
            st.session_state.dice_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.success("Quantum dice experiment completed successfully.")

    if "dice_data" in st.session_state:
        data = st.session_state.dice_data
        rolls = data["rolls"]
        total_rolls = len(rolls)
        measurements = data["total_measurements"]
        rejected = data["rejected"]
        rejection_rate = rejected / measurements * 100 if measurements else 0

        st.subheader("Experiment results")
        metric_cols = st.columns(3)
        with metric_cols[0]:
            with st.container(border=True):
                st.caption("ACCEPTED DICE ROLLS")
                st.metric("Total rolls", f"{total_rolls:,}")
        with metric_cols[1]:
            with st.container(border=True):
                st.caption("QUANTUM MEASUREMENTS")
                st.metric("Measurements", f"{measurements:,}")
        with metric_cols[2]:
            with st.container(border=True):
                st.caption("REJECTION SAMPLING")
                st.metric("Rejected", f"{rejected:,}", f"{rejection_rate:.2f}% of measurements")

        st.caption(
            f"Generated: {st.session_state.get('dice_timestamp', 'Previous session')} · "
            "Three qubits produce eight possible states; outcomes outside the six-sided "
            "dice range are rejected to avoid bias."
        )

        st.divider()
        st.subheader("Dice roll outcomes")
        dice_symbols = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}
        dice_cols = st.columns(6)
        for face, col in enumerate(dice_cols, start=1):
            with col:
                face_count = rolls.count(face)
                face_pct = face_count / total_rolls * 100 if total_rolls else 0
                with st.container(border=True):
                    st.markdown(
                        f"<div style='text-align:center;font-size:34px;'>{dice_symbols[face]}</div>"
                        f"<div style='text-align:center;font-size:13px;color:#AAB6CC;'>FACE {face}</div>"
                        f"<div style='text-align:center;font-size:24px;font-weight:750;color:#F8FAFC;'>{face_count}</div>"
                        f"<div style='text-align:center;font-size:12px;color:#94A3B8;'>{face_pct:.1f}%</div>",
                        unsafe_allow_html=True
                    )

        dice_df = pd.DataFrame({
            "Roll Number": range(1, total_rolls + 1),
            "Dice Face": rolls,
            "Symbol": [dice_symbols.get(value, "?") for value in rolls]
        })

        st.divider()
        st.subheader("Dice frequency distribution")
        frequency = dice_df["Dice Face"].value_counts().reindex(range(1, 7), fill_value=0)
        chart_df = pd.DataFrame({
            "Dice Face": [str(i) for i in range(1, 7)],
            "Symbol": [dice_symbols[i] for i in range(1, 7)],
            "Frequency": frequency.values
        })
        chart_df["Percentage"] = chart_df["Frequency"] / total_rolls * 100 if total_rolls else 0
        fig = px.bar(
            chart_df,
            x="Dice Face",
            y="Frequency",
            text="Frequency",
            hover_data={"Symbol": True, "Percentage": ":.2f"},
            title="Observed frequency for each dice face",
            color="Frequency",
            color_continuous_scale=["#3B82F6", "#8B5CF6", "#22C5A5"]
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_xaxes(type="category", title="Dice face")
        fig.update_layout(
            template="plotly_dark",
            height=390,
            xaxis_title="Dice face",
            yaxis_title="Number of rolls",
            coloraxis_showscale=False,
            margin=dict(l=15, r=25, t=65, b=25)
        )
        st.plotly_chart(fig, use_container_width=True)

        frequency_table = chart_df[["Dice Face", "Symbol", "Frequency", "Percentage"]].copy()
        frequency_table["Percentage"] = frequency_table["Percentage"].map(lambda value: f"{value:.2f}%")
        st.dataframe(frequency_table, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Complete roll history")
        st.caption("Showing the first 10 rolls. Expand the section to inspect every result.")
        st.dataframe(dice_df.head(10), use_container_width=True, hide_index=True)
        with st.expander("View all dice rolls"):
            st.dataframe(dice_df, use_container_width=True, hide_index=True, height=350)

        st.download_button(
            "📥 Download dice results as CSV",
            data=dice_df.to_csv(index=False),
            file_name="quantum_dice_results.csv",
            mime="text/csv",
            key="download_dice_results"
        )

        with st.expander("View quantum circuit and experiment details"):
            st.code(data["circuit"])
            st.write(f"Accepted rolls: {total_rolls}")
            st.write(f"Total measurements: {measurements}")
            st.write(f"Rejected measurements: {rejected}")
            st.caption(
                "The simulator measures three qubits. Six valid states are mapped to "
                "dice faces 1–6; the remaining two states are rejected and sampled again."
            )

        st.info(
            "Research note: outcomes are generated with the Qiskit Aer simulator, "
            "not physical quantum hardware. Rejection sampling avoids assigning "
            "unequal probabilities to the six dice faces."
        )
    else:
        st.info("Choose the number of rolls and run the experiment to view the dice outcomes and analysis.")

# RANDOM ITEM PICKER
elif menu == "Random Item Picker":

    # Module hero
    st.markdown(
        """
        <div style="
            padding: 24px 28px;
            border-radius: 16px;
            background: linear-gradient(110deg, #191D3A, #252052 58%, #123B50);
            border: 1px solid rgba(139, 92, 246, .35);
            margin-bottom: 20px;">
            <div style="color:#B9A7FF;font-size:12px;font-weight:700;
                        letter-spacing:1.8px;">
                QUANTUM EXPERIMENT · 04
            </div>
            <h1 style="color:#F8FAFC;margin:8px 0;">
                🎯 Quantum Random Item Picker
            </h1>
            <p style="color:#D5D9E8;margin:0;">
                Select items from a custom list using quantum superposition,
                measurement, and unbiased rejection sampling.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("Configure your selection")

    input_col, settings_col = st.columns([1.35, 1], gap="large")

    with input_col:
        items_input = st.text_area(
            "Your item list · one item per line",
            placeholder="Python\nJava\nC++\nJavaScript\nSQL",
            height=190,
            key="item_picker_input",
            help="Enter at least one item. Blank lines are ignored."
        )
        parsed_items = [
            item.strip()
            for item in items_input.splitlines()
            if item.strip()
        ]

    with settings_col:
        st.markdown(
            f"""
            <div style="padding:14px 16px;border-radius:12px;
                        background:rgba(30,41,59,.55);
                        border:1px solid rgba(148,163,184,.18);
                        margin-bottom:16px;">
                <div style="color:#AAB6CC;font-size:12px;">AVAILABLE ITEMS</div>
                <div style="color:#F8FAFC;font-size:27px;font-weight:750;">
                    {len(parsed_items)}
                </div>
                <div style="color:#94A3B8;font-size:12px;">
                    {len(set(parsed_items))} distinct item names
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        number_of_selections = st.slider(
            "Number of selections",
            min_value=1,
            max_value=20,
            value=2,
            key="item_picker_selection_count",
            help="Selections are made with replacement, so an item may be selected more than once."
        )

        st.caption(
            "Repeated selections are allowed. The picker uses enough qubits "
            "for the list size and rejects invalid indices."
        )

    run_picker = st.button(
        "▶ Generate quantum selection",
        type="primary",
        use_container_width=True,
        key="run_quantum_item_picker"
    )

    if run_picker:
        if not parsed_items:
            st.warning("Please enter at least one item before generating a selection.")
        else:
            with st.spinner("Generating quantum selections..."):
                result = quantum_item_picker(
                    parsed_items,
                    number_of_selections
                )

                item_counts = Counter(result["selections"])
                log_experiment(
                    "Random Item Picker",
                    result["total_measurements"],
                    item_counts
                )
                st.session_state.total_experiments += 1

                st.session_state.item_picker_data = {
                    **result,
                    "items": parsed_items,
                    "requested_selections": number_of_selections,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }

            st.success("Quantum item selection completed successfully.")

    if "item_picker_data" in st.session_state:
        data = st.session_state.item_picker_data
        selections = data["selections"]
        total_selections = len(selections)
        measurements = data["total_measurements"]
        rejected = data["rejected"]
        rejection_rate = rejected / measurements * 100 if measurements else 0
        selected_counts = Counter(selections)

        st.divider()
        st.subheader("Experiment results")

        metric_cols = st.columns(4)
        metric_cols[0].metric("Available items", len(data["items"]))
        metric_cols[1].metric("Selections made", total_selections)
        metric_cols[2].metric("Quantum measurements", f"{measurements:,}")
        metric_cols[3].metric("Rejected measurements", f"{rejected:,}")

        st.caption(
            f"Generated: {data['timestamp']} · "
            f"Rejection rate: {rejection_rate:.2f}%"
        )

        st.divider()
        st.subheader("Selected items")

        # Show each selection in a compact result card.
        result_cols = st.columns(2, gap="medium")
        for index, item in enumerate(selections):
            with result_cols[index % 2]:
                with st.container(border=True):
                    st.caption(f"SELECTION {index + 1:02d}")
                    st.markdown(
                        f"<div style='font-size:21px;font-weight:750;"
                        f"color:#F8FAFC;padding:5px 0 8px 0;'>{item}</div>",
                        unsafe_allow_html=True
                    )
                    st.caption("Selected by quantum measurement")

        st.divider()
        st.subheader("Selection frequency")

        frequency_df = pd.DataFrame({
            "Selected item": list(selected_counts.keys()),
            "Selections": list(selected_counts.values())
        }).sort_values(
            ["Selections", "Selected item"],
            ascending=[False, True]
        )
        frequency_df["Percentage"] = (
            frequency_df["Selections"] / total_selections * 100
            if total_selections else 0
        )

        frequency_fig = px.bar(
            frequency_df.sort_values("Selections", ascending=True),
            x="Selections",
            y="Selected item",
            orientation="h",
            text="Selections",
            hover_data={"Percentage": ":.2f"},
            title="How often each item was selected",
            color="Selections",
            color_continuous_scale=["#3B82F6", "#8B5CF6", "#22C5A5"]
        )
        frequency_fig.update_traces(textposition="outside", cliponaxis=False)
        frequency_fig.update_layout(
            template="plotly_dark",
            height=max(320, 48 * len(frequency_df) + 100),
            xaxis_title="Number of selections",
            yaxis_title="",
            coloraxis_showscale=False,
            margin=dict(l=15, r=35, t=60, b=25)
        )
        st.plotly_chart(frequency_fig, use_container_width=True)

        st.dataframe(
            frequency_df.assign(
                Percentage=frequency_df["Percentage"].map(lambda value: f"{value:.2f}%")
            ),
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("Selection history")
        item_df = pd.DataFrame({
            "Selection Number": range(1, total_selections + 1),
            "Selected Item": selections
        })
        st.dataframe(
            item_df.head(10),
            use_container_width=True,
            hide_index=True
        )

        with st.expander("View complete selection history"):
            st.dataframe(
                item_df,
                use_container_width=True,
                hide_index=True,
                height=320
            )

        st.download_button(
            "📥 Download selected items as CSV",
            data=item_df.to_csv(index=False),
            file_name="quantum_item_selections.csv",
            mime="text/csv",
            key="download_quantum_item_selections"
        )

        with st.expander("View quantum circuit and experiment details"):
            st.code(data["circuit"])
            st.write(f"Available items: {len(data['items'])}")
            st.write(f"Requested selections: {data['requested_selections']}")
            st.write(f"Accepted selections: {total_selections}")
            st.write(f"Total measurements: {measurements}")
            st.write(f"Rejected measurements: {rejected}")
            st.caption(
                "The circuit uses the minimum number of qubits needed to represent "
                "the item indices. Invalid indices are rejected and sampled again "
                "so that the available items are not assigned unequal probabilities."
            )

        st.info(
            "Research note: results are generated using the Qiskit Aer simulator, "
            "not physical quantum hardware. Rejection sampling prevents modulo "
            "mapping from introducing selection bias."
        )
    else:
        st.info(
            "Enter your items, choose how many selections to make, and generate "
            "a quantum selection to view the results and analysis."
        )

elif menu == "Quantum vs Classical Comparison":

    st.title("Quantum vs Classical Randomness")
    st.write(
        "Compare simulated quantum randomness with "
        "classical pseudorandom number generation."
    )

    shots = st.slider(
        "Number of random bits",
        min_value=1000,
        max_value=50000,
        value=10000,
        step=1000
    )

    if st.button("Run Comparison"):

        with st.spinner("Running quantum and classical generators..."):

            quantum = quantum_random_bits(shots)
            classical = classical_random_bits(shots)

            quantum_stats = calculate_statistics(quantum, shots)
            classical_stats = calculate_statistics(classical, shots)

            quantum_quality = randomness_quality_test(quantum)
            classical_quality = randomness_quality_test(classical)

            quantum_entropy = calculate_entropy(quantum)
            classical_entropy = calculate_entropy(classical)

            quantum_runs = runs_test(quantum["sequence"])
            classical_runs = runs_test(classical["sequence"])

            quantum_autocorrelation = autocorrelation_test(quantum["sequence"])
            classical_autocorrelation = autocorrelation_test(classical["sequence"])

            st.session_state["comparison_results"] = {
                "shots": shots,
                "quantum": quantum,
                "classical": classical,
                "quantum_stats": quantum_stats,
                "classical_stats": classical_stats,
                "quantum_quality": quantum_quality,
                "classical_quality": classical_quality,
                "quantum_entropy": quantum_entropy,
                "classical_entropy": classical_entropy,
                "quantum_runs": quantum_runs,
                "classical_runs": classical_runs,
                "quantum_autocorrelation": quantum_autocorrelation,
                "classical_autocorrelation": classical_autocorrelation,
            }

            quantum_counts = {
                "0": quantum["zero"],
                "1": quantum["one"]
            }

            classical_counts = {
                "0": classical["zero"],
                "1": classical["one"]
            }

            log_experiment(
                "Quantum vs Classical Comparison",
                shots,
                quantum_counts
            )

            log_experiment(
                "Quantum vs Classical Comparison",
                shots,
                classical_counts
            )

            # One comparison run creates two analytics records:
            # one for the quantum simulator and one for the classical PRNG.
            st.session_state.total_experiments += 2

    if "comparison_results" in st.session_state:

        results = st.session_state["comparison_results"]

        st.subheader("1. Outcome Distribution")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Quantum")
            st.metric("Zeros", results["quantum"]["zero"])
            st.metric("Ones", results["quantum"]["one"])

        with col2:
            st.markdown("### Classical")
            st.metric("Zeros", results["classical"]["zero"])
            st.metric("Ones", results["classical"]["one"])

        st.subheader("2. Statistical Comparison")

        comparison_df = pd.DataFrame({
            "Metric": [
                "Zero Percentage",
                "One Percentage",
                "Deviation from 50%",
                "Execution Time (seconds)",
            ],
            "Quantum": [
                results["quantum_stats"]["Zero Percentage"],
                results["quantum_stats"]["One Percentage"],
                results["quantum_stats"]["Deviation from 50%"],
                round(results["quantum_stats"]["Execution Time"], 6),
            ],
            "Classical": [
                results["classical_stats"]["Zero Percentage"],
                results["classical_stats"]["One Percentage"],
                results["classical_stats"]["Deviation from 50%"],
                round(results["classical_stats"]["Execution Time"], 6),
            ],
        })
        st.dataframe(comparison_df, hide_index=True, width="stretch")

        st.subheader("3. Randomness Quality Analysis – Chi-square Test")
        quality_col1, quality_col2 = st.columns(2)
        with quality_col1:
            st.markdown("### Quantum")
            st.metric("Chi-square Statistic", results["quantum_quality"]["Chi-square Statistic"])
            st.metric("P-value", results["quantum_quality"]["P-value"])
            st.info(results["quantum_quality"]["Interpretation"])
        with quality_col2:
            st.markdown("### Classical")
            st.metric("Chi-square Statistic", results["classical_quality"]["Chi-square Statistic"])
            st.metric("P-value", results["classical_quality"]["P-value"])
            st.info(results["classical_quality"]["Interpretation"])

        st.subheader("4. Shannon Entropy Analysis")
        entropy_df = pd.DataFrame({
            "Metric": ["Entropy (bits)", "Maximum Entropy", "Entropy Percentage"],
            "Quantum": [
                results["quantum_entropy"]["Entropy"],
                results["quantum_entropy"]["Maximum Entropy"],
                results["quantum_entropy"]["Entropy Percentage"],
            ],
            "Classical": [
                results["classical_entropy"]["Entropy"],
                results["classical_entropy"]["Maximum Entropy"],
                results["classical_entropy"]["Entropy Percentage"],
            ],
        })
        st.dataframe(entropy_df, hide_index=True, width="stretch")
        entropy_chart_df = pd.DataFrame({
            "Generator": ["Quantum Simulator", "Classical PRNG"],
            "Entropy": [
                results["quantum_entropy"]["Entropy"],
                results["classical_entropy"]["Entropy"],
            ],
        })
        fig_entropy = px.bar(
            entropy_chart_df, x="Generator", y="Entropy", color="Generator",
            title="Binary Shannon Entropy", range_y=[0, 1.05],
            color_discrete_sequence=["#7B61FF", "#00C9A7"], text_auto=".6f",
        )
        fig_entropy.update_layout(template="plotly_dark", showlegend=False)
        st.plotly_chart(fig_entropy, width="stretch")

        st.subheader("5. Runs Test")
        runs_df = pd.DataFrame({
            "Metric": ["Total Runs", "Expected Runs", "Z-Score", "Interpretation"],
            "Quantum": [
                results["quantum_runs"]["Total Runs"],
                results["quantum_runs"]["Expected Runs"],
                results["quantum_runs"]["Z-Score"],
                results["quantum_runs"]["Interpretation"],
            ],
            "Classical": [
                results["classical_runs"]["Total Runs"],
                results["classical_runs"]["Expected Runs"],
                results["classical_runs"]["Z-Score"],
                results["classical_runs"]["Interpretation"],
            ],
        })
        st.dataframe(runs_df, hide_index=True, width="stretch")

        st.subheader("6. Autocorrelation Analysis")
        quantum_auto_df = pd.DataFrame(results["quantum_autocorrelation"])
        classical_auto_df = pd.DataFrame(results["classical_autocorrelation"])
        if not quantum_auto_df.empty and not classical_auto_df.empty:
            quantum_auto_df["Generator"] = "Quantum Simulator"
            classical_auto_df["Generator"] = "Classical PRNG"
            autocorrelation_df = pd.concat(
                [quantum_auto_df, classical_auto_df], ignore_index=True
            )
            fig_auto = px.line(
                autocorrelation_df,
                x="Lag",
                y="Autocorrelation",
                color="Generator",
                markers=True,
                title="Autocorrelation by Lag",
                color_discrete_sequence=["#7B61FF", "#00C9A7"],
            )
            fig_auto.add_hline(y=0, line_dash="dash", line_color="gray")
            fig_auto.update_layout(
                template="plotly_dark",
                xaxis_title="Lag",
                yaxis_title="Autocorrelation",
            )
            st.plotly_chart(fig_auto, width="stretch")
            st.dataframe(
                autocorrelation_df,
                hide_index=True,
                width="stretch",
            )
        else:
            st.warning("Not enough sequence data for autocorrelation analysis.")

        st.subheader("7. Execution Time Comparison")
        time_df = pd.DataFrame({
            "Generator": ["Quantum Simulator", "Classical PRNG"],
            "Time (seconds)": [results["quantum"]["time"], results["classical"]["time"]],
        })
        fig_time = px.bar(
            time_df,
            x="Generator",
            y="Time (seconds)",
            color="Generator",
            text="Time (seconds)",
            title="Quantum vs Classical Execution Time",
            color_discrete_sequence=["#7B61FF", "#00C9A7"],
        )
        fig_time.update_traces(texttemplate="%{text:.4f} s", textposition="outside")
        fig_time.update_layout(
            template="plotly_dark",
            yaxis_title="Execution Time (seconds)",
            xaxis_title="Generator",
            showlegend=False,
            yaxis_range=[0, max(time_df["Time (seconds)"]) * 1.3 if max(time_df["Time (seconds)"]) > 0 else 1],
        )
        st.plotly_chart(fig_time, width="stretch")

        st.subheader("8. Randomness Distribution")
        distribution_df = pd.DataFrame({
            "Outcome": ["0", "1"],
            "Quantum": [results["quantum"]["zero"], results["quantum"]["one"]],
            "Classical": [results["classical"]["zero"], results["classical"]["one"]],
        })
        fig_distribution = px.bar(
            distribution_df,
            x="Outcome",
            y=["Quantum", "Classical"],
            barmode="group",
            title="Quantum vs Classical Outcome Distribution",
            color_discrete_sequence=["#7B61FF", "#00C9A7"],
            text_auto=True,
        )
        fig_distribution.update_layout(
            template="plotly_dark",
            xaxis_title="Random Bit",
            yaxis_title="Number of Occurrences",
            legend_title="Generator",
            bargap=0.3,
        )
        st.plotly_chart(fig_distribution, width="stretch")

        st.info(
            "Interpretation: these tests examine selected statistical properties, "
            "not every aspect of randomness. Passing them does not prove true randomness "
            "or cryptographic security. Quantum results come from Qiskit Aer simulation, "
            "not physical quantum hardware; classical results use Python's PRNG. "
            "Execution times include simulator and software overhead."
        )
                # DAY 17 - DOWNLOADABLE REPORTS

        st.divider()
        st.subheader("📥 Download Experiment Reports")

        # Generate PDF using actual comparison results
        pdf_bytes = generate_pdf_report(results)

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="📄 Download PDF Report",
                data=pdf_bytes,
                file_name="quantum_randomness_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        # Prepare CSV summary
        csv_records = []

        metric_groups = [
            ("Basic Statistics", "quantum_stats", "classical_stats"),
            ("Chi-square Test", "quantum_quality", "classical_quality"),
            ("Shannon Entropy", "quantum_entropy", "classical_entropy"),
            ("Runs Test", "quantum_runs", "classical_runs")
        ]

        for group, q_key, c_key in metric_groups:
            q_values = results[q_key]
            c_values = results[c_key]

            for metric in q_values:
                csv_records.append({
                    "Analysis": group,
                    "Metric": metric,
                    "Quantum": q_values[metric],
                    "Classical": c_values.get(metric, "N/A")
                })

        # Add autocorrelation records
        for q_row, c_row in zip(
            results["quantum_autocorrelation"],
            results["classical_autocorrelation"]
        ):
            csv_records.append({
                "Analysis": "Autocorrelation",
                "Metric": f"Lag {q_row['Lag']}",
                "Quantum": q_row["Autocorrelation"],
                "Classical": c_row["Autocorrelation"]
            })

        report_csv = pd.DataFrame(csv_records).to_csv(index=False)

        with col2:
            st.download_button(
                label="📊 Download CSV Report",
                data=report_csv,
                file_name="quantum_randomness_analysis.csv",
                mime="text/csv",
                use_container_width=True
            )

elif menu == "Analytics":
    render_analytics()

# OTHER MODULES
else:

    st.title(menu)

    st.info(
        "This module will be implemented in the "
        "upcoming development stages."
    )



