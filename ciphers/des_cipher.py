import base64
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad


def _parse_des_key(key: str, key_type: str = "UTF-8") -> bytes:
    if key_type == "Hex":
        cleaned = key.replace(" ", "").strip().upper()
        if not cleaned:
            raise ValueError("Vui lòng nhập khoá Hex (16 ký tự hex = 8 bytes).")
        try:
            key_bytes = bytes.fromhex(cleaned)
        except ValueError:
            raise ValueError("Khoá chỉ được chứa ký tự Hex (0-9, A-F).")
        if len(key_bytes) != 8:
            raise ValueError(f"Khoá DES Hex phải đúng 8 bytes (16 ký tự hex). Hiện tại: {len(cleaned)} ký tự.")
        return key_bytes

    key_bytes = key.encode("utf-8")
    if len(key_bytes) != 8:
        raise ValueError("Khoá DES UTF-8 phải đúng 8 ký tự (64 bits / 56 bits hiệu dụng)!")
    return key_bytes


def _encode_output(data: bytes, out_format: str) -> str:
    if out_format == "Hex":
        return " ".join(f"{b:02X}" for b in data)
    return base64.b64encode(data).decode("utf-8")


def _decode_input(text: str, out_format: str) -> bytes:
    if out_format == "Hex":
        return bytes.fromhex(text.replace(" ", "").strip())
    return base64.b64decode(text.strip())


def encrypt(plaintext: str, key: str, mode: str = "ECB", out_format: str = "Hex", key_type: str = "UTF-8") -> str:
    key_bytes = _parse_des_key(key, key_type)
    data = pad(plaintext.encode("utf-8"), DES.block_size)
    if mode == "CBC":
        iv = bytes(DES.block_size)
        cipher = DES.new(key_bytes, DES.MODE_CBC, iv=iv)
    else:
        cipher = DES.new(key_bytes, DES.MODE_ECB)
    return _encode_output(cipher.encrypt(data), out_format)


def decrypt(ciphertext: str, key: str, mode: str = "ECB", out_format: str = "Hex", key_type: str = "UTF-8") -> str:
    key_bytes = _parse_des_key(key, key_type)
    ct = _decode_input(ciphertext, out_format)
    if mode == "CBC":
        iv = bytes(DES.block_size)
        cipher = DES.new(key_bytes, DES.MODE_CBC, iv=iv)
    else:
        cipher = DES.new(key_bytes, DES.MODE_ECB)
    return unpad(cipher.decrypt(ct), DES.block_size).decode("utf-8")