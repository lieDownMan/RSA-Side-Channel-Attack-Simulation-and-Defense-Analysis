import random
import numpy as np

def hamming_weight(x: int) -> int:
    return bin(x).count('1')

def egcd(a: int, b: int):
    """gcd(a,b)"""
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
    """
    return N, e, d
    """
    p, q = 3, 11
    N = p * q
    phi = (p-1)*(q-1)
    e = 3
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
            # dummy：不改變 result，但重複記錄
            hw2 = hw1
        trace.append(hw2)

    return result, trace

if __name__ == '__main__':
    # 1. 產生金鑰
    N, e, d = generate_rsa_keys()
    print(f"=== RSA parameters ===\n  N = {N}\n  e = {e}\n  d = {d}\n")

    # 2. 參數設定
    N_TRACES = 200    # 要產生的 trace 條數，可改成 200~500
    traces = []      # 收集所有 trace
    plaintexts = []  # （可選）收集對應的明文

    # 3. 迴圈多次產生 trace
    for i in range(N_TRACES):
        # 3.1 隨機明文 m
        m = random.randint(2, N-1)
        plaintexts.append(m)

        # 3.2 加密（不蒐集 trace）
        encrypted = pow(m, e, N)

        # 3.3 解密並蒐集 trace
        dec, trace = modexp_trace(encrypted, d, N)
        assert dec == m, "Decryption failed!"

        traces.append(trace)

    # 4. 轉成 numpy 陣列
    traces = np.array(traces)  # shape = (N_TRACES, T)
    print(f"Generated {traces.shape[0]} traces, each length = {traces.shape[1]}\n")

    # 5. 印出前 5 條 trace 檢查
    for idx in range(min(5, N_TRACES)):
        print(f"Trace {idx+1}: {traces[idx]}")