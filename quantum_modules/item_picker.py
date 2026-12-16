
import math

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def quantum_item_picker(items, number_of_selections=1):

    # Validate inputs
    items = [item.strip() for item in items if item.strip()]

    if not items:
        raise ValueError("Please provide at least one item.")

    if number_of_selections < 1:
        raise ValueError("Number of selections must be positive.")

    n = len(items)

    # Only one item: no quantum choice is needed
    if n == 1:
        return {
            "selections": [items[0]] * number_of_selections,
            "total_measurements": 0,
            "rejected": 0,
            "circuit": "Not required: only one item available."
        }

    # Calculate required qubits
    qubits = math.ceil(math.log2(n))

    # Create quantum circuit
    qc = QuantumCircuit(qubits, qubits)

    # Apply Hadamard gates
    for i in range(qubits):
        qc.h(i)

    # Measure all qubits
    qc.measure(range(qubits), range(qubits))

    # Create simulator
    simulator = AerSimulator()

    compiled = transpile(qc, simulator)

    selections = []
    total_measurements = 0
    rejected = 0

    # Generate selections using individual measurements
    while len(selections) < number_of_selections:

        remaining = number_of_selections - len(selections)

        batch_size = max(100, remaining * 2)

        job = simulator.run(
            compiled,
            shots=batch_size,
            memory=True
        )

        measurements = job.result().get_memory()

        for binary in measurements:

            total_measurements += 1

            index = int(binary.replace(" ", ""), 2)

            if index < n:
                selections.append(items[index])
            else:
                rejected += 1

            if len(selections) == number_of_selections:
                break

    return {
        "selections": selections,
        "total_measurements": total_measurements,
        "rejected": rejected,
        "circuit": qc.draw(output="text")
    }
