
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
    traces = [modexp_trace(pow(random.randint(2, N-1), e, N), d, N)
              for _ in range(n_traces)]
    return np.vstack(traces)

def add_noise(traces: np.ndarray, sigma: float = 0.5):
    return traces + np.random.normal(0, sigma, size=traces.shape)


def plot_raw_traces(traces: np.ndarray, num: int = 5):
    plt.figure(figsize=(6,3))
    for i in range(min(num, len(traces))):
        plt.plot(traces[i], label=f"Trace {i+1}")
    plt.title("SPA Raw Trace Visualization")
    plt.xlabel("Sample Index")
    plt.ylabel("Hamming Weight")
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.show()


def recover_bits_cpa(ideal: np.ndarray, noisy: np.ndarray, d: int, debug: bool = False):
    d_bin = bin(d)[2:]
    recovered = []
    if debug: print("=== CPA Results ===")
    for k, bit_char in enumerate(d_bin):
        idx_mul = 2*k + 1
        h0 = ideal[:, 2*k]
        h1 = ideal[:, idx_mul]
        meas = noisy[:, idx_mul]
        c0 = np.corrcoef(h0, meas)[0,1]
        c1 = np.corrcoef(h1, meas)[0,1]
        c0 = 0.0 if np.isnan(c0) else c0
        guess = '1' if abs(c1) > abs(c0) else '0'
        recovered.append(guess)
        if debug:
            print(f" bit{k}: corr0={c0:.3f}, corr1={c1:.3f} → guess {guess}")
    rec_key = ''.join(recovered)
    if debug:
        print(f"Recovered: {rec_key}")
        print(f"   Actual: {d_bin}")
    return rec_key


def run_trials(n_trials: int = 100, n_traces: int = 200, sigma: float = 1.0):
    success = 0
    for _ in range(n_trials):
        N, e, d = generate_rsa_keys()
        ideal = generate_traces(N, e, d, n_traces)
        noisy = add_noise(ideal, sigma)
        rec = recover_bits_cpa(ideal, noisy, d)
        if rec == bin(d)[2:]:
            success += 1
    rate = success / n_trials * 100
    print(f"Trials: {n_trials}, Traces: {n_traces}, σ={sigma:.2f} → Success {success}/{n_trials} ({rate:.1f}%)")


def main():
    N, e, d = generate_rsa_keys()
    print(f"=== RSA parameters ===\nN = {N}\ne = {e}\nd = {d:#x} ({bin(d)[2:]})\n")

    ideal = generate_traces(N, e, d, n_traces=50)

    noisy = add_noise(ideal, sigma=1.0)
    recover_bits_cpa(ideal, noisy, d, debug=True)

    print("\n=== Batch Testing ===")
    run_trials(n_trials=1000, n_traces=200, sigma=5.0)
    run_trials(n_trials=1000, n_traces=200, sigma=2.0)
    run_trials(n_trials=1000, n_traces=200, sigma=0.0)

if __name__ == '__main__':
    main()