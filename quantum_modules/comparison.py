import random
import time
import math

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from scipy.stats import chisquare


def quantum_random_bits(shots):
    simulator = AerSimulator()
    qc = QuantumCircuit(1, 1)
    qc.h(0)
    qc.measure(0, 0)
    compiled = transpile(qc, simulator)

    start = time.perf_counter()
    result = simulator.run(compiled, shots=shots, memory=True).result()
    elapsed = time.perf_counter() - start

    sequence = "".join(result.get_memory())
    counts = result.get_counts()

    return {
        "zero": counts.get("0", 0),
        "one": counts.get("1", 0),
        "time": elapsed,
        "sequence": sequence,
    }


def classical_random_bits(shots, seed=42):
    rng = random.Random(seed)
    start = time.perf_counter()
    bits = [rng.randint(0, 1) for _ in range(shots)]
    elapsed = time.perf_counter() - start

    return {
        "zero": bits.count(0),
        "one": bits.count(1),
        "time": elapsed,
        "sequence": "".join(map(str, bits)),
    }


def calculate_statistics(results, shots):
    if shots <= 0:
        raise ValueError("shots must be greater than zero")
    zero_percentage = results["zero"] / shots * 100
    one_percentage = results["one"] / shots * 100
    deviation = abs(zero_percentage - 50)
    return {
        "Zero Percentage": round(zero_percentage, 2),
        "One Percentage": round(one_percentage, 2),
        "Deviation from 50%": round(deviation, 2),
        "Execution Time": results["time"],
    }


def randomness_quality_test(results):
    observed = [results["zero"], results["one"]]
    total = sum(observed)
    if total == 0:
        return {
            "Chi-square Statistic": 0.0,
            "P-value": 1.0,
            "Interpretation": "No observations available.",
        }
    expected = [total / 2, total / 2]
    chi_statistic, p_value = chisquare(f_obs=observed, f_exp=expected)
    interpretation = (
        "No statistically significant deviation from the expected 50:50 distribution."
        if p_value >= 0.05
        else "Statistically significant deviation from the expected 50:50 distribution."
    )
    return {
        "Chi-square Statistic": round(float(chi_statistic), 4),
        "P-value": round(float(p_value), 6),
        "Interpretation": interpretation,
    }


def calculate_entropy(results):
    total = results["zero"] + results["one"]
    if total == 0:
        return {"Entropy": 0.0, "Maximum Entropy": 1.0, "Entropy Percentage": 0.0}
    p_zero = results["zero"] / total
    p_one = results["one"] / total
    entropy = 0.0
    if p_zero > 0:
        entropy -= p_zero * math.log2(p_zero)
    if p_one > 0:
        entropy -= p_one * math.log2(p_one)
    return {
        "Entropy": round(entropy, 6),
        "Maximum Entropy": 1.0,
        "Entropy Percentage": round(entropy * 100, 2),
    }


def runs_test(bit_sequence):
    if len(bit_sequence) < 2:
        return {
            "Total Runs": 0,
            "Expected Runs": 0,
            "Z-Score": None,
            "Interpretation": "Insufficient data",
        }

    zeros = bit_sequence.count("0")
    ones = bit_sequence.count("1")
    total = zeros + ones

    if zeros == 0 or ones == 0:
        return {
            "Total Runs": 1,
            "Expected Runs": 1,
            "Z-Score": None,
            "Interpretation": "Only one type of bit was observed",
        }

    runs = 1 + sum(bit_sequence[i] != bit_sequence[i - 1] for i in range(1, len(bit_sequence)))
    expected_runs = (2 * zeros * ones / total) + 1
    variance = (2 * zeros * ones * (2 * zeros * ones - total)) / (total ** 2 * (total - 1))

    if variance <= 0:
        z_score = None
        interpretation = "Variance is insufficient"
    else:
        z_score = (runs - expected_runs) / math.sqrt(variance)
        interpretation = (
            "No significant deviation in run count detected."
            if abs(z_score) <= 1.96
            else "Significant deviation in run count detected."
        )

    return {
        "Total Runs": int(runs),
        "Expected Runs": round(expected_runs, 2),
        "Z-Score": round(z_score, 4) if z_score is not None else None,
        "Interpretation": interpretation,
    }


def autocorrelation_test(bit_sequence, max_lag=10):
    bits = [int(bit) for bit in bit_sequence]
    n = len(bits)
    if n < 2:
        return []
    values = [1 if bit == 1 else -1 for bit in bits]
    results = []
    for lag in range(1, min(max_lag + 1, n)):
        pairs = n - lag
        correlation = sum(values[i] * values[i + lag] for i in range(pairs)) / pairs
        results.append({"Lag": lag, "Autocorrelation": round(correlation, 6)})
    return results

