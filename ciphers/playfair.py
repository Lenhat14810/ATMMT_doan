def prepare_matrix(key: str):
    key = key.upper().replace("J", "I")
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    seen = set()
    matrix_chars = []

    for ch in key + alphabet:
        if ch.isalpha() and ch not in seen:
            seen.add(ch)
            matrix_chars.append(ch)

    return [matrix_chars[i : i + 5] for i in range(0, 25, 5)]


def find_pos(matrix, ch):
    for r in range(5):
        for c in range(5):
            if matrix[r][c] == ch:
                return r, c
    return None, None


def prepare_text(text: str, for_encrypt=True):
    cleaned = [ch for ch in text.upper().replace("J", "I") if ch.isalpha()]
    if not for_encrypt:
        return ["".join(cleaned[i : i + 2]) for i in range(0, len(cleaned), 2)]

    pairs = []
    i = 0
    while i < len(cleaned):
        a = cleaned[i]
        if i + 1 < len(cleaned):
            b = cleaned[i + 1]
            if a == b:
                pairs.append(a + "X")
                i += 1
            else:
                pairs.append(a + b)
                i += 2
        else:
            pairs.append(a + "X")
            i += 1
    return pairs


def encrypt(plaintext: str, key: str):
    matrix = prepare_matrix(key)
    pairs = prepare_text(plaintext, for_encrypt=True)
    result = []

    for pair in pairs:
        r1, c1 = find_pos(matrix, pair[0])
        r2, c2 = find_pos(matrix, pair[1])
        if r1 == r2:  # Cùng dòng
            result.append(matrix[r1][(c1 + 1) % 5] + matrix[r2][(c2 + 1) % 5])
        elif c1 == c2:  # Cùng cột
            result.append(matrix[(r1 + 1) % 5][c1] + matrix[(r2 + 1) % 5][c2])
        else:  # Hình chữ nhật
            result.append(matrix[r1][c2] + matrix[r2][c1])

    return " ".join(result), matrix


def decrypt(ciphertext: str, key: str):
    matrix = prepare_matrix(key)
    pairs = prepare_text(ciphertext, for_encrypt=False)
    result = []

    for pair in pairs:
        if len(pair) < 2:
            continue
        r1, c1 = find_pos(matrix, pair[0])
        r2, c2 = find_pos(matrix, pair[1])
        if r1 == r2:  # Cùng dòng
            result.append(matrix[r1][(c1 - 1) % 5] + matrix[r2][(c2 - 1) % 5])
        elif c1 == c2:  # Cùng cột
            result.append(matrix[(r1 - 1) % 5][c1] + matrix[(r2 - 1) % 5][c2])
        else:  # Hình chữ nhật
            result.append(matrix[r1][c2] + matrix[r2][c1])

    return "".join(result), matrix