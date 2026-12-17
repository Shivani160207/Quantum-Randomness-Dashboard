# Quantum Randomness Dashboard

### Exploring Quantum Randomness Through Interactive Simulation and Statistical Analysis

An interactive Python dashboard for exploring quantum randomness through Qiskit circuit simulation, generating random outcomes, and comparing simulated quantum results with classical pseudorandom number generation.

## 🚀 Live Demo

**Try the application:** [Quantum Randomness Dashboard](https://quantum-randomness-dashboard-ljbrpbxdefac3slskb7xdl.streamlit.app/)

Explore quantum coin flips, random bit generation, dice simulation, random item selection, statistical analysis, and downloadable PDF reports.

## 1. Project Overview

The **Quantum Randomness Dashboard** is an educational application designed to explore quantum computing and randomness through interactive experiments.

The application uses Qiskit Aer to simulate quantum circuits and generate binary outcomes. It provides four quantum randomness experiments, an interactive analytics dashboard, statistical testing, and downloadable experiment reports.

It also compares quantum simulator outputs with Python's classical pseudorandom number generator (PRNG) to examine their observed distributions and statistical properties.

## 2. Key Features

### 2.1 Quantum Coin Flip
- Uses a single-qubit quantum circuit.
- Applies a Hadamard gate to create a superposition state.
- Measures the qubit to obtain a binary outcome (0 or 1).
- Displays heads and tails counts and outcome probabilities.

### 2.2 Quantum Random Bit Generator
- Generates binary sequences using quantum circuit simulation.
- Supports configurable qubit counts from 2 to 16.
- Converts binary sequences into decimal values.
- Displays generated results and outcome distributions.
- Supports CSV downloads.

### 2.3 Quantum Dice Simulator
- Simulates a six-sided dice using quantum measurements.
- Uses three qubits and Hadamard gates.
- Applies rejection sampling to discard invalid outcomes.
- Maps valid measurement outcomes to dice values from 1 to 6.
- Displays dice roll statistics and distributions.

### 2.4 Quantum Random Item Picker
- Selects an item from a user-provided list using quantum measurements.
- Uses rejection sampling to avoid selection bias from invalid binary outcomes.
- Supports lists of different sizes.
- Displays selection results and measurement statistics.

### 2.5 Quantum vs Classical Comparison

Compares quantum simulator-generated bits with Python pseudorandom bits.

The comparison includes:
- Outcome frequency distribution.
- Execution time.
- Deviation from the expected 50:50 distribution.
- Chi-square goodness-of-fit test.
- Binary Shannon entropy.
- Runs test.
- Autocorrelation analysis.

### 2.6 Analytics Dashboard
- Tracks experiment history.
- Stores experiment records in CSV files.
- Displays experiment counts and module-wise activity.
- Visualizes outcome distributions.
- Provides downloadable experiment history.

### 2.7 Downloadable Experiment Reports
- Generates PDF experiment reports.
- Includes statistical results and visualizations.
- Supports CSV downloads.
- Documents experimental limitations and interpretations.

## 3. Application Screenshots

### Dashboard Homepage
![Dashboard Homepage](assets/screenshots/homepage.png)

### Quantum Coin Flip
![Quantum Coin Flip](assets/screenshots/coin_flip.png)

### Quantum Random Bit Generator
![Random Bit Generator](assets/screenshots/random_bits.png)

### Quantum Dice Simulator
![Dice Simulator](assets/screenshots/dice_simulator.png)

### Quantum Random Item Picker
![Random Item Picker](assets/screenshots/random_item_picker.png)

### Quantum vs Classical Comparison
![Quantum vs Classical](assets/screenshots/quantum_vs_classical_comparison.png)

### Analytics Dashboard
![Analytics Dashboard](assets/screenshots/analytics.png)

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Qiskit | Quantum circuit creation |
| Qiskit Aer | Quantum circuit simulation |
| Streamlit | Interactive dashboard |
| NumPy | Numerical operations |
| Pandas | Data handling and CSV storage |
| Plotly | Interactive visualizations |
| Matplotlib | Statistical visualizations |
| SciPy | Statistical testing |
| ReportLab | PDF report generation |

## 5. Project Architecture

```text
Quantum_Randomness_Dashboard/
│
├── app.py
│
├── quantum_modules/
│   ├── __init__.py
│   ├── coin_flip.py
│   ├── random_bits.py
│   ├── dice.py
│   ├── item_picker.py
│   └── comparison.py
│
├── dashboard/
│   ├── __init__.py
│   ├── home.py
│   └── analytics.py
│
├── data/
│   ├── experiments.csv
│   └── outcomes.csv
│
├── assets/
│   └── screenshots/
│       ├── homepage.png
│       ├── coin_flip.png
│       ├── random_bits.png
│       ├── dice_simulator.png
│       ├── random_item_picker.png
│       ├── quantum_vs_classical_comparison.png
│       └── analytics.png
│
├── .streamlit/
│   └── config.toml
│
├── test_comparison.py
├── test_report.py
├── report_generator.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 6. Installation and Setup

### Prerequisites
- Python 3.14 (the version used in the development environment).
- pip package manager.
- Visual Studio Code or another Python IDE.

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Quantum_Randomness_Dashboard
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

### Step 3: Activate the environment

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 7. Statistical Analysis

The dashboard implements several statistical diagnostics.

| Test | Purpose |
|---|---|
| Chi-square goodness-of-fit | Examines deviation from an expected 50:50 distribution |
| Shannon entropy | Measures binary outcome frequency balance |
| Runs test | Examines the number of consecutive groups in a sequence |
| Autocorrelation | Examines relationships between bits at different lags |

These tests evaluate selected statistical properties. Passing them does not establish true randomness, independence, or cryptographic security.

## 8. Experimental Limitations

- Quantum outcomes are generated using Qiskit Aer simulation rather than physical quantum hardware.
- Python's standard random generator is a pseudorandom number generator and is not intended for cryptographic security.
- Shannon entropy based on outcome frequencies does not independently establish sequence unpredictability.
- Statistical test results can vary between experiments.
- Execution time includes simulator and software overhead and should not be interpreted as a direct comparison of quantum hardware with classical hardware.

## 9. Future Enhancements

- Integration with real quantum hardware.
- Additional statistical randomness tests.
- Advanced experiment visualization.
- More configurable quantum circuits.
- Enhanced experiment history and reporting.
- Support for additional quantum random generation methods.

## 10. Conclusion

The Quantum Randomness Dashboard provides an interactive environment for exploring quantum circuit simulation, random bit generation, and statistical analysis.

By combining quantum simulations, classical pseudorandom generation, data visualization, and downloadable reports, the project demonstrates how quantum computing concepts can be explored through practical Python applications.

---

**Project:** Quantum Randomness Dashboard  
**Domain:** Quantum Computing and Statistical Analysis  
**Primary Language:** Python  
**Framework:** Streamlit  
**Quantum Simulator:** Qiskit Aer
