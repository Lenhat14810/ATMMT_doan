import math
import random
import re


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def parse_exponent(expr: str) -> int:
    """Hỗ trợ nhập số nguyên hoặc biểu thức đơn giản như 2^16+1."""
    cleaned = expr.strip().replace(" ", "").replace("^", "**")
    if not cleaned:
        raise ValueError("Vui lòng nhập giá trị e.")
    if not re.fullmatch(r"[0-9\+\-\*\(\)]+", cleaned):
        raise ValueError("Giá trị e chỉ được chứa số và toán tử (+, -, *, ^).")
    try:
        val = int(eval(cleaned, {"__builtins__": None}, {}))
    except Exception:
        raise ValueError("Biểu thức e không hợp lệ (ví dụ hợp lệ: 17, 65537, 2^16+1).")
    if val < 2:
        raise ValueError("e phải lớn hơn hoặc bằng 2.")
    return val


def generate_keys(p=None, q=None, e=None):
    if p is None or q is None:
        primes = [x for x in range(100, 500) if is_prime(x)]
        p = random.choice(primes)
        q = random.choice([x for x in primes if x != p])
    else:
        if not (is_prime(p) and is_prime(q)):
            raise ValueError("p và q phải là số nguyên tố!")
        if p == q:
            raise ValueError("p và q phải khác nhau!")

    n = p * q
    phi = (p - 1) * (q - 1)

    if e is None:
        # Ưu tiên 65537 nếu nhỏ hơn phi và nguyên tố cùng nhau
        if 65537 < phi and math.gcd(65537, phi) == 1:
            e = 65537
        else:
            e = 17
            while math.gcd(e, phi) != 1:
                e += 2
    else:
        if math.gcd(e, phi) != 1:
            raise ValueError(f"e ({e}) phải nguyên tố cùng nhau với phi(N) = {phi}!")

    d = pow(e, -1, phi)
    return {"p": p, "q": q, "n": n, "phi": phi, "e": e, "d": d}


def encrypt(message: str, e: int, n: int, input_mode: str = "text") -> str:
    if input_mode == "numbers":
        parts = message.strip().split()
        cipher_nums = []
        for part in parts:
            m = int(part)
            if m >= n:
                raise ValueError(f"Số m ({m}) phải nhỏ hơn N ({n})!")
            cipher_nums.append(str(pow(m, e, n)))
        return " ".join(cipher_nums)

    cipher_nums = [str(pow(b, e, n)) for b in message.encode("utf-8")]
    return " ".join(cipher_nums)


def decrypt(cipher_text: str, d: int, n: int, input_mode: str = "text") -> str:
    parts = cipher_text.strip().split()
    if input_mode == "numbers":
        return " ".join(str(pow(int(x), d, n)) for x in parts)

    raw_bytes = bytes([pow(int(x), d, n) for x in parts])
    return raw_bytes.decode("utf-8", errors="replace")