# RSA Side-Channel Attack Simulation and Defense Analysis

This repository provides a **software-based simulation** of side-channel attacks (SPA and CPA) targeting the RSA square-and-multiply algorithm.  
It uses the Hamming-weight power model, injects Gaussian noise to emulate measurement uncertainty, and implements multiple countermeasures (Montgomery Ladder, Masking, Noise Injection) for comparison.

---

## Description

- **Title:** RSA Side-Channel Attack Simulation and Defense Analysis  
- **Purpose:**  
  - Simulate power consumption leakage during RSA decryption using the square-and-multiply method.  
  - Perform **Simple Power Analysis (SPA)** and **Correlation Power Analysis (CPA)** on the synthetic traces.  
  - Investigate how noise level, number of traces, and countermeasure techniques affect attack success.  
- **Implementation Language:** Python  
- **Key Techniques Included:**  
  - Hamming weight model of leakage  
  - Gaussian-noise injection into traces  
  - CPA over many traces to recover private key bits  
  - Countermeasures: Montgomery Ladder, Masking, Noise Insertion  

---

## Usage

```bash
# Clone this repository
git clone https://github.com/lieDownMan/RSA-Side-Channel-Attack-Simulation-and-Defense-Analysis.git
cd RSA-Side-Channel-Attack-Simulation-and-Defense-Analysis

# Install dependencies (if any)
pip install numpy matplotlib

# Generate traces
python maketraces.py

# Add noise to traces
python noisy.py

# Run CPA attack & evaluate
python run_tests.py

# Main script to run a full experiment
python final.py
