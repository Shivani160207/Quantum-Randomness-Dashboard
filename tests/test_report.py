
from report_generator import generate_pdf_report

sample_data = {
    "experiment_type": "Quantum vs Classical Comparison",
    "measurements": 10000,
    "quantum_zero": 5008,
    "quantum_one": 4992,
    "classical_zero": 4984,
    "classical_one": 5016,
    "statistics": {
        "Quantum Entropy": "0.999998",
        "Classical Entropy": "0.999993",
        "Quantum Chi-square p-value": "0.872881",
        "Classical Chi-square p-value": "0.748968",
        "Quantum Runs Test Z-score": "0.5002",
        "Classical Runs Test Z-score": "-0.819"
    }
}

file_path = generate_pdf_report(sample_data)

print("PDF generated successfully!")
print("File:", file_path)
