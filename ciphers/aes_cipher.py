import base64
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


def _parse_hex_key(key_hex: str, key_bits: int) -> bytes:
    cleaned = key_hex.replace(" ", "").strip().upper()
    expected_bytes = key_bits // 8
    expected_hex_len = expected_bytes * 2

    if not cleaned:
        raise ValueError(f"Vui lòng nhập khoá Hex ({expected_hex_len} ký tự hex = {key_bits} bits).")
    try:
        key_bytes = bytes.fromhex(cleaned)
    except ValueError:
        raise ValueError("Khoá chỉ được chứa ký tự Hex (0-9, A-F).")

    if len(key_bytes) != expected_bytes:
        raise ValueError(
            f"Khoá AES-{key_bits} cần đúng {expected_bytes} bytes ({expected_hex_len} ký tự hex)."
        )
    return key_bytes


def _encode_output(data: bytes, out_format: str) -> str:
    if out_format == "Hex":
        return " ".join(f"{b:02X}" for b in data)
    return base64.b64encode(data).decode("utf-8")


def _decode_input(text: str, out_format: str) -> bytes:
    if out_format == "Hex":
        return bytes.fromhex(text.replace(" ", "").strip())
    return base64.b64decode(text.strip())


def encrypt(plaintext: str, key_hex: str, key_bits: int = 128, mode: str = "CBC", out_format: str = "Hex") -> str:
    key_bytes = _parse_hex_key(key_hex, key_bits)
    data = pad(plaintext.encode("utf-8"), AES.block_size)

    if mode == "CBC":
        iv = bytes(AES.block_size)  # IV = 00 00 ... 00 giống CrypTool
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv=iv)
    else:
        cipher = AES.new(key_bytes, AES.MODE_ECB)

    ct_bytes = cipher.encrypt(data)
    return _encode_output(ct_bytes, out_format)


def decrypt(ciphertext: str, key_hex: str, key_bits: int = 128, mode: str = "CBC", out_format: str = "Hex") -> str:
    key_bytes = _parse_hex_key(key_hex, key_bits)
    ct = _decode_input(ciphertext, out_format)

    if mode == "CBC":
        iv = bytes(AES.block_size)
        cipher = AES.new(key_bytes, AES.MODE_CBC, iv=iv)
    else:
        cipher = AES.new(key_bytes, AES.MODE_ECB)

    pt_bytes = unpad(cipher.decrypt(ct), AES.block_size)
    return pt_bytes.decode("utf-8")