"""Prime Table Queries: pi(x) and prime sums up to 10^7.

Ships text tables: wheel-30 candidate pattern bytes (patterns.txt)
plus pi/sum checkpoints before each block of 210 numbers
(checkpoints.txt), zlib + base64 (C-speed decoding).
Large files build prefix lists for every block of 30 in bulk C loops
(itertools.accumulate / map) and answer each query with one table
lookup; small files answer from the 210 checkpoints directly so the
startup cost stays tiny. Checkpoint 0 counts primes 2, 3, 5, so the
pattern bits only describe numbers coprime to 30; x < 5 is answered
from a literal table.
"""
import array
import base64
import os
import zlib
from itertools import accumulate, repeat
from operator import add, mul

RES = (1, 7, 11, 13, 17, 19, 23, 29)
SMALL = (b"0 0\n", b"0 0\n", b"1 2\n", b"2 5\n", b"2 5\n")

# Delta tables indexed by pattern * 30 + r: count and residue sum of the
# pattern primes with residue <= r.
DC = [0] * (256 * 30)
DS = [0] * (256 * 30)
for _p in range(256):
    _c = 0
    _s = 0
    _j = 0
    for _r in range(30):
        while _j < 8 and RES[_j] <= _r:
            if _p >> _j & 1:
                _c += 1
                _s += RES[_j]
            _j += 1
        DC[_p * 30 + _r] = _c
        DS[_p * 30 + _r] = _s
PC = bytes(bin(i).count("1") for i in range(256))
RS = bytes(sum(RES[j] for j in range(8) if i >> j & 1) for i in range(256))


HERE = os.path.dirname(os.path.abspath(__file__))


def load_patterns():
    with open(os.path.join(HERE, "patterns.txt"), "rb") as fh:
        return zlib.decompress(base64.b64decode(fh.read()))


def load_checkpoints():
    with open(os.path.join(HERE, "checkpoints.txt"), "rb") as fh:
        lines = fh.read().split()
    pi_cp = array.array("I")
    pi_cp.frombytes(zlib.decompress(base64.b64decode(lines[0])))
    sum_cp = array.array("Q")
    sum_cp.frombytes(zlib.decompress(base64.b64decode(lines[1])))
    return pi_cp, sum_cp


def answer_large(xs, patterns):
    nb = len(patterns)
    pc = bytearray(patterns.translate(PC))
    pc[0] += 3
    rs = bytearray(patterns.translate(RS))
    rs[0] += 10
    pi = array.array("I", accumulate(pc, initial=0))
    pi[0] = 3
    j_list = list(accumulate(map(mul, range(nb), pc), initial=0))
    r_list = list(accumulate(rs, initial=0))
    total = array.array("Q", map(add, map(mul, repeat(30), j_list), r_list))
    total[0] = 10
    pat = patterns
    dc = DC
    ds = DS
    small = SMALL
    out = []
    ap = out.append
    for x in xs:
        if x < 5:
            ap(small[x])
            continue
        b, r = divmod(x, 30)
        i = pat[b] * 30 + r
        c = dc[i]
        ap(b"%d %d\n" % (pi[b] + c, total[b] + c * (x - r) + ds[i]))
    return b"".join(out)


def answer_small(xs, patterns):
    pi_cp, sum_cp = load_checkpoints()
    pat = patterns
    dc = DC
    ds = DS
    pc_t = PC
    rs_t = RS
    small = SMALL
    out = []
    ap = out.append
    for x in xs:
        if x < 5:
            ap(small[x])
            continue
        b, r = divmod(x, 210)
        count = pi_cp[b]
        total = sum_cp[b]
        base = 210 * b
        sub = r // 30
        idx = b * 7
        for s in range(sub):
            p = pat[idx + s]
            c = pc_t[p]
            count += c
            total += c * (base + 30 * s) + rs_t[p]
        i = pat[idx + sub] * 30 + (r - 30 * sub)
        c = dc[i]
        count += c
        total += c * (base + 30 * sub) + ds[i]
        ap(b"%d %d\n" % (count, total))
    return b"".join(out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    xs = nums[1 : 1 + nums[0]]
    patterns = load_patterns()
    if len(xs) >= 30000:
        text = answer_large(xs, patterns)
    else:
        text = answer_small(xs, patterns)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
