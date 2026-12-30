"""Prime Table Queries v2: pi(x) and prime sums up to 10^7.

Ships one text table (table.txt, zlib + base64): for each block of
210 numbers a record with the pi/sum totals before the block in BCD
(3 + 7 bytes) and the wheel-30 candidate pattern bytes of its seven
sub-blocks, plus two BCD product tables for count * block_base.
Queries are answered in bulk: records are gathered with itemgetter,
the within-block delta is accumulated from the pattern bytes with
bytes.translate tables and SWAR BCD addition on long integers, and
the BCD answers are expanded to ASCII with strided slice assignment.
Checkpoint 0 counts primes 2, 3, 5, so x < 5 is fixed up afterwards.
Standard library only, no sieve at startup.
"""
import array
import base64
import json
import os
import struct
import zlib
from itertools import repeat
from operator import floordiv, itemgetter, mod

RES = (1, 7, 11, 13, 17, 19, 23, 29)
HERE = os.path.dirname(os.path.abspath(__file__))
POP = bytes(bin(i).count("1") for i in range(256))
LOW = bytes(0x30 + (i & 15) for i in range(256))
HIGH = bytes(0x30 + (i >> 4) for i in range(256))
ISZERO = bytes(1 if i == 0x30 else 0 for i in range(256))
BCD2BIN = bytes((i >> 4) * 10 + (i & 15) for i in range(256))
SMALL = tuple(b"\x00" * 5 + pi + b" " + b"\x00" * 12 + total + b"\n"
              for pi, total in ((b"0", b"0"), (b"0", b"0"), (b"1", b"2"),
                                (b"2", b"5"), (b"2", b"5")))


def _bcd2(v):
    return bytes((v % 10) | ((v // 10 % 10) << 4) for v in [v]) if False else \
        bytes([v % 10 | (v // 10 % 10) << 4, v // 100 % 10 | (v // 1000 % 10) << 4])


MASK = []
OFF_LOW = []
OFF_HIGH = []
for _s in range(7):
    _m = bytearray(256)
    for _r in range(210):
        if _r >= 30 * (_s + 1):
            _m[_r] = 255
        elif _r >= 30 * _s:
            _m[_r] = sum(1 << j for j in range(8) if RES[j] <= _r - 30 * _s)
    MASK.append(bytes(_m))
    _lo = bytearray(256)
    _hi = bytearray(256)
    for _v in range(256):
        _off = sum(30 * _s + RES[j] for j in range(8) if _v >> j & 1)
        _bb = _bcd2(_off)
        _lo[_v] = _bb[0]
        _hi[_v] = _bb[1]
    OFF_LOW.append(bytes(_lo))
    OFF_HIGH.append(bytes(_hi))


def load_table():
    with open(os.path.join(HERE, "table.txt"), "rb") as fh:
        lines = fh.read().split()
    raw = zlib.decompress(base64.b64decode(lines[0]))
    records = struct.unpack("<" + "17s" * (len(raw) // 17), raw)
    prod = zlib.decompress(base64.b64decode(lines[1]))
    prod_low = struct.unpack("<" + "5s" * 16384, prod[:81920])
    prod_high = struct.unpack("<" + "5s" * 16384, prod[81920:])
    return records, prod_low, prod_high


class Bcd:
    """SWAR BCD addition on packed fields of a fixed byte width."""

    _cache = {}

    def __init__(self, width, count):
        key = (width, count)
        masks = Bcd._cache.get(key)
        if masks is None:
            masks = (int.from_bytes(b"\x66" * (width * count), "little"),
                     int.from_bytes(b"\x11" * (width * count), "little"))
            Bcd._cache[key] = masks
        self.six, self.one = masks

    def add(self, a, b):
        s = a + b
        carry = ((s + self.six) ^ a ^ b) >> 4 & self.one
        return s + carry * 6


def solve(data, records, prod_low, prod_high):
    xs = json.loads(b"[" + data.replace(b"\n", b",") + b"0]")[1:-1]
    if len(xs) <= 20480:
        return solve_xs(xs, records, prod_low, prod_high)
    return b"".join(solve_xs(xs[i:i + 20480], records, prod_low, prod_high)
                    for i in range(0, len(xs), 20480))


def solve_xs(xs, records, prod_low, prod_high):
    k = len(xs)
    bs = list(map(floordiv, xs, repeat(210)))
    rs = list(map(mod, xs, repeat(210)))
    rec = b"".join(itemgetter(*bs)(records))
    rs_bytes = bytes(rs)
    bcd4 = Bcd(4, k)
    delta = 0
    for s in range(7):
        masked = (int.from_bytes(rec[10 + s::17], "little")
                  & int.from_bytes(rs_bytes.translate(MASK[s]), "little")
                  ).to_bytes(k, "little")
        field = bytearray(k * 4)
        field[0::4] = masked.translate(POP)
        field[1::4] = masked.translate(OFF_LOW[s])
        field[2::4] = masked.translate(OFF_HIGH[s])
        delta = bcd4.add(delta, int.from_bytes(field, "little"))
    delta_bytes = delta.to_bytes(k * 4, "little")
    count_col = delta_bytes[0::4].translate(BCD2BIN)
    b_bytes = array.array("H", bs).tobytes()
    idx = bytearray(k * 2)
    idx[0::2] = b_bytes[0::2]
    idx[1::2] = count_col
    idx_low = array.array("H")
    idx_low.frombytes(idx)
    prod1 = b"".join(itemgetter(*idx_low)(prod_low))
    idx[0::2] = b_bytes[1::2]
    idx_high = array.array("H")
    idx_high.frombytes(idx)
    prod2 = b"".join(itemgetter(*idx_high)(prod_high))
    bcd10 = Bcd(10, k)
    field = bytearray(k * 10)
    for j in range(10):
        field[j::10] = rec[j::17]
    total = int.from_bytes(field, "little")
    field = bytearray(k * 10)
    field[0::10] = delta_bytes[0::4]
    for j in range(3):
        field[3 + j::10] = delta_bytes[1 + j::4]
    total = bcd10.add(total, int.from_bytes(field, "little"))
    for prod in (prod1, prod2):
        field = bytearray(k * 10)
        for j in range(5):
            field[3 + j::10] = prod[j::5]
        total = bcd10.add(total, int.from_bytes(field, "little"))
    bcd_bytes = total.to_bytes(k * 10, "little")
    out = bytearray(b" " * (k * 21))
    # pi digits, most significant first, leading zeros -> sentinel
    mask = int.from_bytes(b"\x01" * k, "little")
    for pos, byte_i in enumerate((2, 2, 1, 1, 0, 0)):
        col = bcd_bytes[byte_i::10].translate(HIGH if pos % 2 == 0 else LOW)
        if pos < 5:
            leading = mask & int.from_bytes(col.translate(ISZERO), "little")
            col = (int.from_bytes(col, "little")
                   & ~(leading * 255)).to_bytes(k, "little")
            mask = leading
        out[pos::21] = col
    mask = int.from_bytes(b"\x01" * k, "little")
    for pos in range(7, 20):
        d = 19 - pos
        col = bcd_bytes[3 + d // 2::10].translate(HIGH if d % 2 else LOW)
        if pos < 19:
            leading = mask & int.from_bytes(col.translate(ISZERO), "little")
            col = (int.from_bytes(col, "little")
                   & ~(leading * 255)).to_bytes(k, "little")
            mask = leading
        out[pos::21] = col
    out[20::21] = b"\n" * k
    # fix x < 5 (checkpoint 0 counts primes 2, 3, 5)
    x_bytes = array.array("I", xs).tobytes()
    marker = x_bytes[1::4].translate(bytes(1 if i == 0 else 0 for i in range(256)))
    start = 0
    while True:
        i = marker.find(1, start)
        if i < 0:
            break
        if xs[i] < 5:
            out[i * 21:(i + 1) * 21] = SMALL[xs[i]]
        start = i + 1
    return bytes(out).translate(None, b"\x00")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    records, prod_low, prod_high = load_table()
    text = solve(data, records, prod_low, prod_high)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
