from quantum_modules.comparison import calculate_entropy
from quantum_modules.comparison import randomness_quality_test
from quantum_modules.comparison import (
    quantum_random_bits,
    classical_random_bits,
    calculate_statistics
)
from quantum_modules.comparison import autocorrelation_test
from quantum_modules.comparison import runs_test
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator

def generate_bit_sequence(shots):

    simulator = AerSimulator()

    qc = QuantumCircuit(1, 1)
    qc.h(0)
    qc.measure(0, 0)

    compiled = transpile(qc, simulator)

    result = simulator.run(
        compiled,
        shots=shots,
        memory=True
    ).result()

    return "".join(result.get_memory())
shots = 10000

quantum = quantum_random_bits(shots)
classical = classical_random_bits(shots)
quantum_sequence = generate_bit_sequence(shots)
classical_sequence = "".join(
    str(classical_random_bits(shots)["zero"] * 0)
    for _ in []
)

print("QUANTUM RESULTS")
print(quantum)
print(calculate_statistics(quantum, shots))

print("\nCLASSICAL RESULTS")
print(classical)
print(calculate_statistics(classical, shots))
print("\nQUANTUM RANDOMNESS QUALITY")
print(randomness_quality_test(quantum))

print("\nCLASSICAL RANDOMNESS QUALITY")
print(randomness_quality_test(classical))

print("\nQUANTUM SHANNON ENTROPY")
print(calculate_entropy(quantum))

print("\nCLASSICAL SHANNON ENTROPY")
print(calculate_entropy(classical))
import random

rng = random.Random(42)
classical_sequence = "".join(
    str(rng.randint(0, 1))
    for _ in range(shots)
)

print("\nQUANTUM RUNS TEST")
print(runs_test(quantum_sequence))

print("\nCLASSICAL RUNS TEST")
print(runs_test(classical_sequence))

print("\nQUANTUM AUTOCORRELATION")
print(autocorrelation_test(quantum_sequence))

print("\nCLASSICAL AUTOCORRELATION")
print(autocorrelation_test(classical_sequence))