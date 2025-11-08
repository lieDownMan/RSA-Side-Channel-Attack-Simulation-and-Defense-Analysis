import random
import numpy as np
import matplotlib.pyplot as plt

def hamming_weight(x: int) -> int:
    return bin(x).count('1')

def egcd(a: int, b: int):
    if b == 0:
        return (1, 0, a)
    x, y, g = egcd(b, a % b)
    return (y, x - (a // b)*y, g)

def modinv(a: int, m: int) -> int:
    x, y, g = egcd(a, m)
    if g != 1:
        raise ValueError("No modular inverse")
    return x % m

def generate_rsa_keys(p=61, q=59, e=17):
    N = p * q
    phi = (p - 1) * (q - 1)
    d = modinv(e, phi)
    return N, e, d

def modexp_trace(base: int, exp: int, mod: int):
    result = 1
    trace = []
    for bit in bin(exp)[2:]:
        result = (result * result) % mod
        hw1 = hamming_weight(result)
        trace.append(hw1)
        if bit == '1':
            result = (result * base) % mod
            hw2 = hamming_weight(result)
        else:
            hw2 = hw1
        trace.append(hw2)
    return np.array(trace)

def generate_traces(N: int, e: int, d: int, n_traces: int = 200):
    traces = []
    for _ in range(n_traces):
        m = random.randint(2, N - 1)
        c = pow(m, e, N)
        traces.append(modexp_trace(c, d, N))
    return np.vstack(traces)

def add_noise(traces: np.ndarray, sigma: float = 0.5):
    return traces + np.random.normal(0, sigma, size=traces.shape)

def recover_bits_cpa(ideal: np.ndarray, noisy: np.ndarray, d: int):
    d_bin = bin(d)[2:]
    recovered = []
    for k in range(len(d_bin)):
        idx = 2*k + 1
        h0 = ideal[:, 2*k]
        h1 = ideal[:, idx]
        meas = noisy[:, idx]
        c0 = np.corrcoef(h0, meas)[0,1]
        c1 = np.corrcoef(h1, meas)[0,1]
        if np.isnan(c0):
            c0 = 0.0
        recovered.append('1' if abs(c1) > abs(c0) else '0')
    return ''.join(recovered)

# === Simulation and Plot ===

n_trials = 100
n_traces = 100
sigma_values = np.linspace(0, 8, 11)
success_rates = []

for sigma in sigma_values:
    success = 0
    for _ in range(n_trials):
        N, e, d = generate_rsa_keys()
        ideal_traces = generate_traces(N, e, d, n_traces)
        noisy_traces = add_noise(ideal_traces, sigma)
        recovered = recover_bits_cpa(ideal_traces, noisy_traces, d)
        if recovered == bin(d)[2:]:
            success += 1
    success_rates.append(success / n_trials * 100)

# Plotting the result
plt.figure()
plt.plot(sigma_values, success_rates, marker='o')
plt.xlabel('Noise standard deviation σ')
plt.ylabel('CPA success rate (%)')
plt.title('CPA Success Rate vs Noise σ (N_traces=100, Trials=100)')
plt.grid(True)
plt.show()
