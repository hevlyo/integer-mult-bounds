#!/usr/bin/env python3
"""Classify the selected word's eight centre frames inside their mask pool.

The pool is the 14 masks that appear in those frames. A subset has element-XOR
510 if and only if it contains 256 and 128 and, for each bit k from 1 through 6,
exactly one of 2^k and 2^k+1, with an even number of the odd choices. Every such
subset has size 8 and is an F2-basis. There are 32 of them. The word uses the 8
in which each coupled bit pair is tied.

Standard library only. Apache-2.0.
"""
import gzip
import hashlib
import json
import os
import sys
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORD = ROOT / "research/t16-owner-audit-seed67/inputs/k8-seven-slot-word.json.gz"
WORD_SOURCES = ROOT / "research/t16-owner-audit-seed67/SOURCES.json"
SPEC = ROOT / "research/complex-t16-rare-pattern-exchanges/data/SPEC.json"

EVEN_BITS = range(1, 9)
TARGET = sum(1 << k for k in EVEN_BITS)  # 510
POOL = [1 << k for k in EVEN_BITS] + [(1 << k) + 1 for k in range(1, 7)]
COUPLES = ((6, 5), (4, 3), (2, 1))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def highest_bit(value):
    require(value > 0, "positive mask")
    return value.bit_length() - 1


def is_basis(frame):
    return len(frame) == len({highest_bit(v) for v in frame})


def tied_frames():
    frames = []
    for odds in product((0, 1), repeat=3):
        frame = [1 << 8, 1 << 7]
        for (hi, lo), odd in zip(COUPLES, odds):
            frame.append(((1 << hi) + 1) if odd else (1 << hi))
            frame.append(((1 << lo) + 1) if odd else (1 << lo))
        frames.append(tuple(sorted(frame)))
    return frames


def xor_family():
    """All 32 subsets whose bit parities match 510. Even number of odd choices."""
    family = []
    for mask in range(1 << 6):
        if bin(mask).count("1") % 2:
            continue
        frame = [1 << 8, 1 << 7]
        for k in range(1, 7):
            frame.append(((1 << k) + 1) if (mask >> (k - 1)) & 1 else (1 << k))
        family.append(tuple(sorted(frame)))
    return family


def element_xor(frame):
    total = 0
    for value in frame:
        total ^= value
    return total


def exhaust_pool():
    found = []
    for bits in range(1 << len(POOL)):
        subset = tuple(POOL[i] for i in range(len(POOL)) if bits >> i & 1)
        if element_xor(subset) == TARGET:
            found.append(subset)
    return found


def load_word():
    raw = gzip.decompress(WORD.read_bytes())
    pins = json.loads(WORD_SOURCES.read_text())
    require(
        hashlib.sha256(raw).hexdigest() == pins["inputs"]["word_content_sha256"],
        "word content hash",
    )
    require(
        pins["inputs"]["word_content_sha256"]
        == "c2b294300760e1fd6eeab8c22c4d13e4633dca40e52cac8da0d68163a76e3ca8",
        "published c2b29430 pin",
    )
    return json.loads(raw)


def main():
    require(not sys.flags.optimize, "run with assertions available; leave PYTHONOPTIMIZE unset")
    require(os.environ.get("PYTHONOPTIMIZE") in (None, ""), "PYTHONOPTIMIZE is set")
    require(TARGET == 510 and len(POOL) == 14 and len(set(POOL)) == 14, "pool constants")

    family = xor_family()
    require(len(family) == 32 and len(set(family)) == 32, "constructive family has 32 frames")
    for frame in family:
        require(len(frame) == 8, "family size")
        require(element_xor(frame) == TARGET, "family xor")
        require(is_basis(frame), "family basis")
        require(256 in frame and 128 in frame, "high bits forced")

    odd_parity = []
    for mask in range(1 << 6):
        if bin(mask).count("1") % 2 == 0:
            continue
        frame = [1 << 8, 1 << 7]
        for k in range(1, 7):
            frame.append(((1 << k) + 1) if (mask >> (k - 1)) & 1 else (1 << k))
        odd_parity.append(tuple(sorted(frame)))
    require(len(odd_parity) == 32, "odd parity has the other 32 bit patterns")
    require(all(element_xor(frame) == TARGET ^ 1 for frame in odd_parity), "odd parity xors to 511")

    found = exhaust_pool()
    require(
        {tuple(sorted(subset)) for subset in found} == set(family),
        "exhaustive subsets are exactly the 32-frame family",
    )

    tied = tied_frames()
    require(len(tied) == 8 and set(tied) <= set(family), "eight tied frames sit in the family")
    # Each couple is both-even or both-odd, so the two bits share a choice.
    for frame in tied:
        present = set(frame)
        for hi, lo in COUPLES:
            hi_odd = ((1 << hi) + 1) in present
            lo_odd = ((1 << lo) + 1) in present
            require(hi_odd == lo_odd, "tied couple")
            require(((1 << hi) in present) != hi_odd and ((1 << lo) in present) != lo_odd, "one mask per bit")

    word = load_word()
    centres = [tuple(sorted(frame)) for frame in word["center_frames"]]
    require(set(centres) == set(tied), "pinned centre frames are the tied family")
    require(word["report"]["centre_ranks"] == [8, 8, 8, 8, 8, 8, 8, 8], "eight centre ranks")
    require(word["report"]["local_profile"]["8"] == 8, "local profile pays eight rank-8 children")
    spec = json.loads(SPEC.read_text())
    require(
        spec["providers"]["gauge44"]["expected_profile"] == word["report"]["local_profile"],
        "selected gauge44 profile matches the word",
    )

    # Rejection controls.
    even = tuple(sorted(1 << k for k in range(1, 9)))
    require(even in set(tied) and even in set(family), "the even basis is a tied centre frame")
    missing_high = tuple(sorted(v for v in even if v != 256))
    require(element_xor(missing_high) != TARGET and missing_high not in set(family), "dropping 256 leaves the family")
    one_swap = tuple(sorted((set(even) - {2}) | {3}))
    require(element_xor(one_swap) == TARGET ^ 1 and one_swap not in set(family), "one translate swap leaves XOR 510")
    two_swaps = tuple(sorted((set(even) - {2, 8}) | {3, 9}))
    require(two_swaps in set(family) and two_swaps not in set(tied), "two untied couples stay rank 8 but are not centres")
    require(is_basis(two_swaps), "two-swap neighbour is a basis")
    require(all(element_xor(frame[:7]) != TARGET for frame in family), "a 7-element prefix never has XOR 510")

    outside = tuple(sorted((set(even) - {2}) | {7}))
    require(7 not in POOL and outside not in set(family), "a mask outside the pool is not a pool frame")

    print("PASS_CENTRE_FRAME_XOR_BASIS frames=32 tied=8 rank=8 xor=510")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        print("FAIL", exc, file=sys.stderr)
        sys.exit(1)
