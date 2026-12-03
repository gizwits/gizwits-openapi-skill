#!/usr/bin/env python3
"""Zero-dependency pure-Python ISO/IEC 18004 QR Code encoder (Byte mode, Versions 1-15).

Renders:
  1. Compact UTF-8 terminal QR using Unicode half-blocks (▀ ▄ █ and space)
  2. Standard lossless PNG file using only stdlib `struct` + `zlib`, with an
     optional high-contrast pairing code footer rendered directly in the image.
"""

from __future__ import annotations

import struct
import zlib
from typing import Dict, List, Optional, Sequence, Tuple

# Error correction level -> format bits (ISO/IEC 18004 Table 12)
EC_FORMAT_BITS = {
    "L": 0b01,
    "M": 0b00,
}

# (version, ec_level) -> (total_data_codewords, ec_per_block, g1_blocks, g1_data, g2_blocks, g2_data)
# Verified against ISO/IEC 18004:2015 Table 9 (Versions 1 through 15, Levels L & M).
VERSION_EC_TABLE = {
    (1, "L"): (19, 7, 1, 19, 0, 0),
    (1, "M"): (16, 10, 1, 16, 0, 0),
    (2, "L"): (34, 10, 1, 34, 0, 0),
    (2, "M"): (28, 16, 1, 28, 0, 0),
    (3, "L"): (55, 15, 1, 55, 0, 0),
    (3, "M"): (44, 26, 1, 44, 0, 0),
    (4, "L"): (80, 20, 1, 80, 0, 0),
    (4, "M"): (64, 18, 2, 32, 0, 0),
    (5, "L"): (108, 26, 1, 108, 0, 0),
    (5, "M"): (86, 24, 2, 43, 0, 0),
    (6, "L"): (136, 18, 2, 68, 0, 0),
    (6, "M"): (108, 16, 4, 27, 0, 0),
    (7, "L"): (156, 20, 2, 78, 0, 0),
    (7, "M"): (124, 18, 4, 31, 0, 0),
    (8, "L"): (194, 24, 2, 97, 0, 0),
    (8, "M"): (154, 22, 2, 38, 2, 39),
    (9, "L"): (232, 30, 2, 116, 0, 0),
    (9, "M"): (182, 22, 3, 36, 2, 37),
    (10, "L"): (274, 18, 2, 68, 2, 69),
    (10, "M"): (216, 26, 4, 43, 1, 44),
    (11, "L"): (324, 20, 4, 81, 0, 0),
    (11, "M"): (254, 30, 1, 50, 4, 51),
    (12, "L"): (370, 24, 2, 92, 2, 93),
    (12, "M"): (290, 22, 6, 36, 2, 37),
    (13, "L"): (428, 26, 4, 107, 0, 0),
    (13, "M"): (334, 22, 8, 37, 1, 38),
    (14, "L"): (461, 30, 3, 115, 1, 116),
    (14, "M"): (365, 24, 4, 40, 5, 41),
    (15, "L"): (523, 22, 5, 87, 1, 88),
    (15, "M"): (415, 24, 5, 41, 5, 42),
}

# Alignment pattern center coordinates (ISO/IEC 18004 Annex E Table E.1)
ALIGNMENT_COORDS = {
    1: [],
    2: [6, 18],
    3: [6, 22],
    4: [6, 26],
    5: [6, 30],
    6: [6, 34],
    7: [6, 22, 38],
    8: [6, 24, 42],
    9: [6, 26, 46],
    10: [6, 28, 50],
    11: [6, 30, 54],
    12: [6, 32, 58],
    13: [6, 34, 62],
    14: [6, 26, 46, 66],
    15: [6, 26, 48, 70],
}

# Remainder bits appended after interleaved codewords (ISO/IEC 18004 Table 1)
REMAINDER_BITS = {
    1: 0, 2: 7, 3: 7, 4: 7, 5: 7, 6: 7,
    7: 0, 8: 0, 9: 0, 10: 0, 11: 0, 12: 0, 13: 0,
    14: 3, 15: 3,
}

# Crisp 5x7 bitmap font for rendering pairing codes directly into PNG images (zero dependencies)
_FONT_5X7: Dict[str, List[str]] = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    ":": ["00000", "00100", "00100", "00000", "00100", "00100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}

# GF(256) with primitive polynomial x^8 + x^4 + x^3 + x^2 + 1 (0x11D)
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator(degree: int) -> List[int]:
    poly = [1]
    for i in range(degree):
        factor = [1, _GF_EXP[i]]
        nxt = [0] * (len(poly) + 1)
        for j, c1 in enumerate(poly):
            for k, c2 in enumerate(factor):
                nxt[j + k] ^= _gf_mul(c1, c2)
        poly = nxt
    return poly


def _rs_remainder(data: Sequence[int], ec_len: int) -> List[int]:
    gen = _rs_generator(ec_len)
    buf = list(data) + [0] * ec_len
    for i in range(len(data)):
        coef = buf[i]
        if coef != 0:
            for j in range(1, len(gen)):
                buf[i + j] ^= _gf_mul(gen[j], coef)
    return buf[len(data):]


def _pick_version(byte_len: int, ec_level: str) -> int:
    for version in range(1, 16):
        total_data = VERSION_EC_TABLE[(version, ec_level)][0]
        count_bits = 8 if version <= 9 else 16
        needed_bits = 4 + count_bits + 8 * byte_len
        if needed_bits <= total_data * 8:
            return version
    raise ValueError(f"Payload too long ({byte_len} bytes) for QR versions 1-15 at EC level {ec_level}")


def _encode_data_codewords(payload: bytes, version: int, ec_level: str) -> List[int]:
    total_data = VERSION_EC_TABLE[(version, ec_level)][0]
    count_bits = 8 if version <= 9 else 16
    bits: List[int] = []

    def push(val: int, width: int) -> None:
        for shift in range(width - 1, -1, -1):
            bits.append((val >> shift) & 1)

    push(0b0100, 4)  # Byte mode
    push(len(payload), count_bits)
    for b in payload:
        push(b, 8)

    cap_bits = total_data * 8
    term = min(4, cap_bits - len(bits))
    bits.extend([0] * term)
    while len(bits) % 8 != 0:
        bits.append(0)

    codewords: List[int] = []
    for i in range(0, len(bits), 8):
        val = 0
        for b in bits[i : i + 8]:
            val = (val << 1) | b
        codewords.append(val)

    pad_bytes = (0xEC, 0x11)
    idx = 0
    while len(codewords) < total_data:
        codewords.append(pad_bytes[idx % 2])
        idx += 1
    return codewords


def _interleave_blocks(codewords: List[int], version: int, ec_level: str) -> List[int]:
    _, ec_len, g1_cnt, g1_len, g2_cnt, g2_len = VERSION_EC_TABLE[(version, ec_level)]
    data_blocks: List[List[int]] = []
    ec_blocks: List[List[int]] = []
    pos = 0
    for _ in range(g1_cnt):
        blk = codewords[pos : pos + g1_len]
        pos += g1_len
        data_blocks.append(blk)
        ec_blocks.append(_rs_remainder(blk, ec_len))
    for _ in range(g2_cnt):
        blk = codewords[pos : pos + g2_len]
        pos += g2_len
        data_blocks.append(blk)
        ec_blocks.append(_rs_remainder(blk, ec_len))

    result: List[int] = []
    max_data = max(len(b) for b in data_blocks)
    for i in range(max_data):
        for blk in data_blocks:
            if i < len(blk):
                result.append(blk[i])
    for i in range(ec_len):
        for blk in ec_blocks:
            result.append(blk[i])
    return result


def _format_bits(ec_level: str, mask: int) -> int:
    data = (EC_FORMAT_BITS[ec_level] << 3) | mask
    rem = data << 10
    gen = 0b10100110111
    for shift in range(14, 9, -1):
        if rem & (1 << shift):
            rem ^= gen << (shift - 10)
    return ((data << 10) | rem) ^ 0b101010000010010


def _version_bits(version: int) -> int:
    rem = version << 12
    gen = 0b1111100100101
    for shift in range(17, 11, -1):
        if rem & (1 << shift):
            rem ^= gen << (shift - 12)
    return (version << 12) | rem


def _build_base_matrix(version: int) -> Tuple[List[List[int]], List[List[bool]]]:
    size = version * 4 + 17
    mat = [[0] * size for _ in range(size)]
    reserved = [[False] * size for _ in range(size)]

    def set_fn(r: int, c: int, val: int) -> None:
        if 0 <= r < size and 0 <= c < size:
            mat[r][c] = val
            reserved[r][c] = True

    def place_finder(top: int, left: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = top + dr, left + dc
                if not (0 <= r < size and 0 <= c < size):
                    continue
                if dr in (-1, 7) or dc in (-1, 7):
                    set_fn(r, c, 0)
                elif dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4):
                    set_fn(r, c, 1)
                else:
                    set_fn(r, c, 0)

    place_finder(0, 0)
    place_finder(0, size - 7)
    place_finder(size - 7, 0)

    coords = ALIGNMENT_COORDS[version]
    for r0 in coords:
        for c0 in coords:
            if reserved[r0][c0]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    val = 1 if (max(abs(dr), abs(dc)) in (0, 2)) else 0
                    set_fn(r0 + dr, c0 + dc, val)

    for i in range(8, size - 8):
        bit = 1 if i % 2 == 0 else 0
        if not reserved[6][i]:
            set_fn(6, i, bit)
        if not reserved[i][6]:
            set_fn(i, 6, bit)

    set_fn(4 * version + 9, 8, 1)

    for i in range(9):
        if not reserved[8][i]:
            reserved[8][i] = True
        if not reserved[i][8]:
            reserved[i][8] = True
    for i in range(8):
        reserved[8][size - 1 - i] = True
        reserved[size - 1 - i][8] = True

    if version >= 7:
        vbits = _version_bits(version)
        for i in range(18):
            bit = (vbits >> i) & 1
            a = i // 3
            b = size - 11 + (i % 3)
            set_fn(a, b, bit)
            set_fn(b, a, bit)

    return mat, reserved


def _place_data_bits(mat: List[List[int]], reserved: List[List[bool]], bits: Sequence[int]) -> None:
    size = len(mat)
    idx = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not reserved[r][c]:
                    mat[r][c] = bits[idx] if idx < len(bits) else 0
                    idx += 1
        upward = not upward
        col -= 2


def _mask_condition(mask: int, r: int, c: int) -> bool:
    if mask == 0:
        return (r + c) % 2 == 0
    if mask == 1:
        return r % 2 == 0
    if mask == 2:
        return c % 3 == 0
    if mask == 3:
        return (r + c) % 3 == 0
    if mask == 4:
        return ((r // 2) + (c // 3)) % 2 == 0
    if mask == 5:
        return ((r * c) % 2) + ((r * c) % 3) == 0
    if mask == 6:
        return (((r * c) % 2) + ((r * c) % 3)) % 2 == 0
    return (((r + c) % 2) + ((r * c) % 3)) % 2 == 0


def _apply_format_info(mat: List[List[int]], ec_level: str, mask: int) -> None:
    size = len(mat)
    fbits = _format_bits(ec_level, mask)
    top_left_coords = [
        (8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
        (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8),
    ]
    split_coords = [
        (size - 1, 8), (size - 2, 8), (size - 3, 8), (size - 4, 8),
        (size - 5, 8), (size - 6, 8), (size - 7, 8),
        (8, size - 8), (8, size - 7), (8, size - 6), (8, size - 5),
        (8, size - 4), (8, size - 3), (8, size - 2), (8, size - 1),
    ]
    for i in range(15):
        bit = (fbits >> (14 - i)) & 1
        r1, c1 = top_left_coords[i]
        r2, c2 = split_coords[i]
        mat[r1][c1] = bit
        mat[r2][c2] = bit


def _penalty_score(mat: List[List[int]]) -> int:
    size = len(mat)
    score = 0
    for line_iter in (
        (mat[r] for r in range(size)),
        ([mat[r][c] for r in range(size)] for c in range(size)),
    ):
        for line in line_iter:
            run = 1
            for i in range(1, size):
                if line[i] == line[i - 1]:
                    run += 1
                else:
                    if run >= 5:
                        score += run - 2
                    run = 1
            if run >= 5:
                score += run - 2

    for r in range(size - 1):
        row0 = mat[r]
        row1 = mat[r + 1]
        for c in range(size - 1):
            v = row0[c]
            if v == row0[c + 1] == row1[c] == row1[c + 1]:
                score += 3

    pat1 = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]
    pat2 = [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1]
    for r in range(size):
        row = mat[r]
        for c in range(size - 10):
            seg = row[c : c + 11]
            if seg == pat1 or seg == pat2:
                score += 40
    for c in range(size):
        col = [mat[r][c] for r in range(size)]
        for r in range(size - 10):
            seg = col[r : r + 11]
            if seg == pat1 or seg == pat2:
                score += 40

    dark = sum(sum(row) for row in mat)
    total = size * size
    pct = (dark * 100) / total
    score += int(abs(pct - 50) // 5) * 10
    return score


def encode_qr(text: str, ec_level: str = "M") -> List[List[int]]:
    if ec_level not in EC_FORMAT_BITS:
        raise ValueError("ec_level must be 'L' or 'M'")
    payload = text.encode("utf-8")
    version = _pick_version(len(payload), ec_level)
    data_cw = _encode_data_codewords(payload, version, ec_level)
    final_cw = _interleave_blocks(data_cw, version, ec_level)

    bits: List[int] = []
    for cw in final_cw:
        for shift in range(7, -1, -1):
            bits.append((cw >> shift) & 1)
    bits.extend([0] * REMAINDER_BITS[version])

    base, reserved = _build_base_matrix(version)
    _place_data_bits(base, reserved, bits)

    best_mat: List[List[int]] = []
    best_score = 10**9
    size = len(base)
    for mask in range(8):
        cand = [row[:] for row in base]
        for r in range(size):
            for c in range(size):
                if not reserved[r][c] and _mask_condition(mask, r, c):
                    cand[r][c] ^= 1
        _apply_format_info(cand, ec_level, mask)
        sc = _penalty_score(cand)
        if sc < best_score:
            best_score = sc
            best_mat = cand
    return best_mat


def render_terminal_qr(matrix: Sequence[Sequence[int]], border: int = 2, invert: bool = True) -> str:
    """Render QR matrix compactly using Unicode half-blocks (2 rows per text line)."""
    size = len(matrix)
    padded_size = size + 2 * border
    grid = [[0] * padded_size for _ in range(padded_size)]
    for r in range(size):
        for c in range(size):
            grid[r + border][c + border] = matrix[r][c]

    lines: List[str] = []
    for r in range(0, padded_size, 2):
        row_top = grid[r]
        row_bot = grid[r + 1] if r + 1 < padded_size else [0] * padded_size
        chars: List[str] = []
        for c in range(padded_size):
            top = row_top[c]
            bot = row_bot[c]
            if invert:
                top = 1 - top
                bot = 1 - bot
            if top and bot:
                chars.append("█")
            elif top and not bot:
                chars.append("▀")
            elif not top and bot:
                chars.append("▄")
            else:
                chars.append(" ")
        lines.append("".join(chars))
    return "\n".join(lines)


def _draw_bitmap_text(
    canvas: List[bytearray],
    text: str,
    y_top: int,
    px_scale: int,
    color: int = 20,
    char_gap: int = 2,
) -> None:
    """Draw centered uppercase ASCII / digit text onto an 8-bit grayscale canvas."""
    width = len(canvas[0])
    glyphs = [_FONT_5X7.get(ch, _FONT_5X7[" "]) for ch in text.upper()]
    if not glyphs:
        return
    char_w = 5 * px_scale
    gap_w = char_gap * px_scale
    total_w = len(glyphs) * char_w + (len(glyphs) - 1) * gap_w
    x_start = max(0, (width - total_w) // 2)

    for gi, glyph in enumerate(glyphs):
        gx = x_start + gi * (char_w + gap_w)
        for gr, row_bits in enumerate(glyph):
            for gc, bit in enumerate(row_bits):
                if bit != "1":
                    continue
                for dy in range(px_scale):
                    py = y_top + gr * px_scale + dy
                    if 0 <= py < len(canvas):
                        row = canvas[py]
                        for dx in range(px_scale):
                            px = gx + gc * px_scale + dx
                            if 0 <= px < width:
                                row[px] = color


def write_qr_png(
    matrix: Sequence[Sequence[int]],
    path: str,
    scale: int = 8,
    border: int = 4,
    pair_code: Optional[str] = None,
) -> Tuple[int, int]:
    """Write a crisp grayscale PNG using Python stdlib only.

    When `pair_code` is provided (e.g. "4829"), appends a clean white card footer
    below the QR quiet zone displaying `PAIR CODE` and large high-contrast digits
    so users scanning the image see both QR and pairing code at a glance.
    Returns `(width, height)` in pixels.
    """
    size = len(matrix)
    qr_dim = (size + 2 * border) * scale
    width = qr_dim

    clean_pair = "".join(ch for ch in (pair_code or "") if ch.isalnum())
    if clean_pair:
        # Label row ("PAIR CODE") + large digit row ("4 8 2 9") with generous padding
        label_scale = max(2, min(4, width // 110))
        digit_scale = max(4, min(9, width // 55))
        pad_top = max(14, scale * 2)
        pad_mid = max(12, scale * 2)
        pad_bot = max(20, scale * 3)
        footer_h = 2 + pad_top + (7 * label_scale) + pad_mid + (7 * digit_scale) + pad_bot
    else:
        label_scale = 0
        digit_scale = 0
        pad_top = pad_mid = pad_bot = 0
        footer_h = 0

    height = qr_dim + footer_h
    canvas: List[bytearray] = [bytearray([255]) * width for _ in range(height)]

    # Draw QR modules
    for r in range(size):
        row_m = matrix[r]
        py0 = (r + border) * scale
        for c in range(size):
            if row_m[c] == 1:
                px0 = (c + border) * scale
                for dy in range(scale):
                    canvas[py0 + dy][px0 : px0 + scale] = b"\x00" * scale

    # Draw pairing code footer below quiet zone
    if clean_pair:
        divider_y = qr_dim
        margin = max(16, border * scale)
        for dx in range(margin, width - margin):
            canvas[divider_y][dx] = 215
            canvas[divider_y + 1][dx] = 215

        label_y = divider_y + 2 + pad_top
        _draw_bitmap_text(canvas, "PAIR CODE", label_y, px_scale=label_scale, color=100, char_gap=2)

        spaced_digits = " ".join(clean_pair)
        digit_y = label_y + 7 * label_scale + pad_mid
        _draw_bitmap_text(canvas, spaced_digits, digit_y, px_scale=digit_scale, color=15, char_gap=2)

    raw_rows = bytearray()
    for row in canvas:
        raw_rows.append(0)  # PNG filter type 0 (None)
        raw_rows.extend(row)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    idat = zlib.compress(bytes(raw_rows), level=9)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return width, height


if __name__ == "__main__":
    import sys

    sample = sys.argv[1] if len(sys.argv) > 1 else "https://example.com"
    code = sys.argv[2] if len(sys.argv) > 2 else None
    m = encode_qr(sample)
    print(render_terminal_qr(m))
    if len(sys.argv) > 3:
        write_qr_png(m, sys.argv[3], pair_code=code)
