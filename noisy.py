import random
import numpy as np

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

def generate_rsa_keys():
    p, q = 61, 59
    N = p * q
    phi = (p-1)*(q-1)
    e = 17
    d = modinv(e, phi)
    return N, e, d

def modexp_trace(base: int, exp: int, mod: int):
    result = 1
    trace = []
    for bit in bin(exp)[2:]:
        # 1) Square
        result = (result * result) % mod
        hw1 = hamming_weight(result)
        trace.append(hw1)
        # 2) Multiply or Dummy
        if bit == '1':
            result = (result * base) % mod
            hw2 = hamming_weight(result)
        else:
            hw2 = hw1
        trace.append(hw2)
    return result, trace

def add_noise(traces, sigma):
    noise = np.random.normal(loc=0.0, scale=sigma, size=traces.shape)
    return traces + noise
    
if __name__ == '__main__':
    # 1. 產生金鑰
    N, e, d = generate_rsa_keys()
    print(f"=== RSA parameters ===\n  N = {N}\n  e = {e}\n  d = {d}\n")

    # 2. 產生多組 trace
    N_TRACES = 50
    traces = []
    for _ in range(N_TRACES):
        m = random.randint(2, N-1)
        c = pow(m, e, N)
        _, trace = modexp_trace(c, d, N)
        traces.append(trace)
    traces = np.array(traces)  # shape = (N_TRACES, T)

    traces_noisy = add_noise(traces, 5)

    print(f"Generated {traces_noisy.shape[0]} traces, each length = {traces_noisy.shape[1]}\n")
    print("=== Sample traces ===")
    for i in range(5):
        print(f"Trace {i+1}: {traces[i]}")
        print("\n")
        print(f"Noisy Trace {i+1}: {traces_noisy[i]}")
        print("\n")
    
    # 3. CPA 恢復私鑰 bits
    d_bin = bin(d)[2:]
    recovered = []
    print("=== CPA Results ===")
    for k in range(len(d_bin)):
        idx = 2*k + 1  # Multiply/Dummy  sample index
        hw_sq  = traces[:, 2*k]    # 假設 bit=0 → dummy = square HW
        hw_mul = traces[:, 2*k+1]  # 假設 bit=1 → multiply HW
        corr0 = np.corrcoef(hw_sq,  traces_noisy[:, idx])[0,1]
        corr1 = np.corrcoef(hw_mul, traces_noisy[:, idx])[0,1]
        if(np.isnan(corr0)):
            corr0 = 0.0
        guess = '1' if abs(corr1) > abs(corr0) else '0'
        recovered.append(guess)
        print(f" bit {k}: corr(bit=0)={corr0:.3f}, corr(bit=1)={corr1:.3f} → guess {guess}")

    print(f"\nRecovered key bits:  {''.join(recovered)}")
    print(f"Actual    key bits:  {d_bin}")
