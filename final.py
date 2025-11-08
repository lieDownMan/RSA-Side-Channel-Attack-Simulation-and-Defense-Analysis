import random
import numpy as np
import matplotlib.pyplot as plt

def hamming_weight(x: int) -> int:
    """Return the Hamming weight (number of '1' bits) of integer x."""
    return bin(x).count('1')

def egcd(a: int, b: int):
    """Extended Euclidean algorithm."""
    if b == 0:
        return (1, 0, a)
    x, y, g = egcd(b, a % b)
    return (y, x - (a // b) * y, g)

def modinv(a: int, m: int) -> int:
    """Compute modular inverse of a modulo m."""
    x, y, g = egcd(a, m)
    if g != 1:
        raise ValueError("No modular inverse")
    return x % m

def generate_rsa_keys(p=61, q=59, e=17):
    """Generate RSA parameters (p, q, e) and return (N, e, d)."""
    N = p * q
    phi = (p - 1) * (q - 1)
    d = modinv(e, phi)
    return N, e, d

def modexp_trace(base: int, exp: int, mod: int):
    """
    Square-and-Multiply: output two Hamming weight samples per bit:
      - Sample 0: after square
      - Sample 1: after multiply (if bit=1) or dummy (if bit=0)
    """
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
    return trace

def generate_traces(N: int, e: int, d: int, n_traces: int = 200):
    """Generate a set of ideal Hamming weight traces."""
    traces = []
    for _ in range(n_traces):
        m = random.randint(2, N - 1)
        c = pow(m, e, N)
        trace = modexp_trace(c, d, N)
        traces.append(trace)
    return np.array(traces)

def add_noise(traces: np.ndarray, sigma: float = 0.5):
    """Add Gaussian noise to traces."""
    noise = np.random.normal(loc=0.0, scale=sigma, size=traces.shape)
    return traces + noise

def plot_raw_traces(traces: np.ndarray, num: int = 5):
    """Plot raw Hamming weight traces for SPA validation."""
    plt.figure()
    for i in range(min(num, traces.shape[0])):
        plt.plot(traces[i])
    plt.title('SPA Raw Trace Visualization')
    plt.xlabel('Sample Index')
    plt.ylabel('Hamming Weight')
    plt.show()

def recover_bits_cpa(ideal_traces: np.ndarray, noisy_traces: np.ndarray, d: int):
    """
    Perform CPA on noisy_traces using ideal_traces hypotheses.
    Returns recovered key bit string.
    """
    d_bin = bin(d)[2:]
    recovered = []
    print("=== CPA Results ===")
    for k in range(len(d_bin)):
        idx_mul = 2 * k + 1
        hw_sq  = ideal_traces[:, 2 * k]
        hw_mul = ideal_traces[:, idx_mul]
        meas   = noisy_traces[:, idx_mul]
        corr0 = np.corrcoef(hw_sq, meas)[0, 1]
        corr1 = np.corrcoef(hw_mul, meas)[0, 1]
        if np.isnan(corr0):
            corr0 = 0.0
        guess = '1' if abs(corr1) > abs(corr0) else '0'
        recovered.append(guess)
        print(f" bit {k}: corr(bit=0)={corr0:.3f}, corr(bit=1)={corr1:.3f} → guess {guess}")
    recovered_key = ''.join(recovered)
    print(f"\nRecovered key bits:  {recovered_key}")
    print(f"Actual key bits:     {d_bin}")
    return recovered_key

if __name__ == '__main__':
    # Generate RSA keys
    N, e, d = generate_rsa_keys()
    print(f"=== RSA parameters ===\nN = {N}\ne = {e}\nd = {d}\n")

    # Generate traces
    ideal_traces = generate_traces(N, e, d, n_traces=20)
    noisy_traces = add_noise(ideal_traces, sigma=5.0)

    # SPA validation
    plot_raw_traces(ideal_traces, num=5)

    # CPA recovery
    recover_bits_cpa(ideal_traces, noisy_traces, d)