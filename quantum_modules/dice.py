
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def generate_dice_rolls(number_of_rolls):

    if number_of_rolls < 1:
        raise ValueError("Number of rolls must be positive.")

    # Create simulator
    simulator = AerSimulator()

    # Create a 3-qubit circuit
    qc = QuantumCircuit(3, 3)

    # Apply Hadamard gates
    for i in range(3):
        qc.h(i)

    # Measure all qubits
    qc.measure(range(3), range(3))

    # Compile circuit
    compiled = transpile(qc, simulator)

    dice_results = []

    total_measurements = 0
    rejected_measurements = 0

    # Generate outcomes until required rolls are obtained
    while len(dice_results) < number_of_rolls:

        remaining = number_of_rolls - len(dice_results)

        batch_size = max(100, remaining * 2)

        job = simulator.run(
            compiled,
            shots=batch_size,
            memory=True
        )

        result = job.result()
        measurements = result.get_memory()

        for binary in measurements:

            total_measurements += 1

            decimal = int(binary.replace(" ", ""), 2)

            # Accept only outcomes 0 to 5
            if decimal <= 5:

                dice_results.append(decimal + 1)

            else:

                rejected_measurements += 1

            if len(dice_results) == number_of_rolls:
                break

    return {
        "rolls": dice_results,
        "total_measurements": total_measurements,
        "rejected": rejected_measurements,
        "circuit": qc.draw(output="text")
    }
