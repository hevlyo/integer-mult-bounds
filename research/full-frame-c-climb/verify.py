#!/usr/bin/env python3
"""Frame-legality audit of the interleaved scalar-interface proof.

The climb predicate is the one in the pinned checker: the same frame id stays;
any other move is legal only when every label of the current frame is orthogonal
to the integer nullspace of the destination and the dimension strictly increases.
This file does not import a word, rebuild a supplier, or claim a new kappa.
"""

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHECKER = ROOT / "research/e8-bit-p111-tuned/code/xcheck_p.py"
PROOF = ROOT / "research/e8-bit-r420/README.md"


def need(cond, msg):
    if not cond:
        raise SystemExit("FAIL: " + msg)


def load_checker():
    spec = importlib.util.spec_from_file_location("pinned_xcheck_p", CHECKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pin_texts(checker_source, proof):
    need(
        "need(len(self.FULL) == 1 and len(self.ZERO) == 1, "
        '"need exactly one full frame and one zero frame id")' in checker_source,
        "unique full-frame header moved",
    )
    need(
        "need(self.nested(cur[r], f) and self.fdim[cur[r]] < self.fdim[f],"
        in checker_source,
        "climb predicate moved",
    )
    need(
        "because every frame lies inside the full frame" in proof,
        "proof sentence missing",
    )
    need(
        "Targets reach t⊥ in B and C does not touch them." in proof,
        "t-perp sentence missing",
    )
    need(
        "destination is never among its own sources" in proof,
        "involution parenthetical missing",
    )


def dimensions(checker, labels, frames):
    width = len(labels[0])
    dims = []
    nulls = []
    for frame in frames:
        rows = [labels[i] for i in frame]
        if rows:
            basis, _ = checker.rref(rows)
            dims.append(len(basis))
        else:
            dims.append(0)
        nulls.append(checker.nullspace_int(rows, ncol=width))
        need(len(nulls[-1]) == width - dims[-1], "nullspace rank does not match")
    return dims, nulls


def nested(labels, frames, nulls, src, dst):
    return all(
        all(sum(x * y for x, y in zip(labels[i], normal)) == 0 for normal in nulls[dst])
        for i in frames[src]
    )


def climb_legal(labels, frames, dims, nulls, src, dst):
    if src == dst:
        return True
    return nested(labels, frames, nulls, src, dst) and dims[src] < dims[dst]


def subsets(count):
    return [[i for i in range(count) if mask >> i & 1] for mask in range(1 << count)]


def census_basis(checker):
    """Standard basis of Q^8. Only the full subset has rank 8."""
    labels = tuple(tuple(int(i == j) for j in range(8)) for i in range(8))
    frames = subsets(8)
    dims, nulls = dimensions(checker, labels, frames)
    full = frames.index(list(range(8)))
    need(dims[full] == 8 and nulls[full] == [], "basis full frame is not ambient")
    need(sum(dim == 8 for dim in dims) == 1, "basis has another rank-8 frame")
    legal = 0
    for src in range(len(frames)):
        if src == full:
            need(climb_legal(labels, frames, dims, nulls, src, full), "stay failed")
            continue
        need(dims[src] < 8, "proper basis subset has rank 8")
        need(nested(labels, frames, nulls, src, full), "proper subset misses the full span")
        need(climb_legal(labels, frames, dims, nulls, src, full), "basis climb failed")
        legal += 1
    need(legal == 255 and len(frames) == 256, "basis census count")
    return legal


def census_dependent(checker):
    """Four vectors in Q^3. Every rank-3 span is ambient; equal rank still blocks a climb."""
    labels = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 1))
    frames = subsets(4)
    dims, nulls = dimensions(checker, labels, frames)
    fulls = [i for i, dim in enumerate(dims) if dim == 3]
    need(len(fulls) == 5, "expected five ambient frames")
    for dst in fulls:
        need(nulls[dst] == [], "ambient frame has a normal")
        for src in range(len(frames)):
            need(nested(labels, frames, nulls, src, dst), "vector outside an ambient span")
            if src != dst and dims[src] == 3:
                need(
                    not climb_legal(labels, frames, dims, nulls, src, dst),
                    "equal-rank climb was accepted",
                )
    return len(fulls)


def incomparable_climb(checker):
    """Dimension increases, but e1 is not in span{e2, e3}."""
    labels = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    frames = ([0], [1, 2])
    dims, nulls = dimensions(checker, labels, frames)
    need(dims == [1, 2], "sharp dimensions")
    need(not nested(labels, frames, nulls, 0, 1), "incomparable frames were nested")
    need(not climb_legal(labels, frames, dims, nulls, 0, 1), "incomparable climb accepted")
    ambient = ([0], [0, 1, 2])
    dims_a, nulls_a = dimensions(checker, labels, ambient)
    need(nulls_a[1] == [], "ambient control has a normal")
    need(climb_legal(labels, ambient, dims_a, nulls_a, 0, 1), "ambient control rejected")


def duplicate_zero(checker):
    """Two distinct dimension-0 ids do not climb into each other."""
    labels = ((0, 0),)
    frames = ([], [0])
    dims, nulls = dimensions(checker, labels, frames)
    need(dims == [0, 0], "zero dimensions")
    need(nested(labels, frames, nulls, 0, 1) and nested(labels, frames, nulls, 1, 0), "zero spans")
    need(not climb_legal(labels, frames, dims, nulls, 0, 1), "duplicate zero climb accepted")
    need(not climb_legal(labels, frames, dims, nulls, 1, 0), "duplicate zero climb accepted")


def t_perp(labels, target):
    indices = []
    for i, label in enumerate(labels):
        inner = sum(x * y for x, y in zip(label, labels[target]))
        need(inner % 2 == 0, "odd form")
        if inner // 2 == 0:
            indices.append(i)
    return indices


def frame_id(frames, indices):
    want = sorted(indices)
    hits = [i for i, frame in enumerate(frames) if sorted(frame) == want]
    need(len(hits) == 1, "t-perp frame id")
    return hits[0]


def replay(labels, frames, dims, nulls, start, gates):
    current = list(start)
    values = [1 << r for r in range(len(start))]
    for frame, dest, srcs in gates:
        for register in [dest, *srcs]:
            if not climb_legal(labels, frames, dims, nulls, current[register], frame):
                return values, current, False
            current[register] = frame
        acc = 0
        for src in srcs:
            acc ^= values[src]
        values[dest] ^= acc
    return values, current, True


def close_to(labels, frames, dims, nulls, current, finals):
    reached = list(current)
    ok = True
    for register, final in enumerate(finals):
        if not climb_legal(labels, frames, dims, nulls, reached[register], final):
            ok = False
            continue
        reached[register] = final
    return reached, ok


def hypotheses(values, gates, v, full_id, zero_id, start, finals, dims):
    n = len(start)
    is_y = lambda r: v <= r < 2 * v
    is_z = lambda r: not is_y(r)
    h0 = all(
        dest not in srcs
        for _, dest, srcs in gates["A"] + gates["B"] + gates["C"]
        if is_z(dest)
    )
    h1 = not any(
        is_z(dest) and any(is_y(src) for src in srcs)
        for _, dest, srcs in gates["D"] + gates["A"] + gates["B"] + gates["C"]
    )
    h2 = all(
        frame == zero_id and is_y(dest) and all(src >= 2 * v for src in srcs)
        for frame, dest, srcs in gates["D"]
    ) and all(start[r] == zero_id for r in range(v, n))
    h3 = (
        all(is_z(dest) for _, dest, _ in gates["A"])
        and len(gates["scatter"]) == v
        and all(
            is_y(dest) or all(is_z(src) for src in srcs)
            for _, dest, srcs in gates["B"]
        )
    )
    reversed_z = [
        [full_id, dest, list(srcs)]
        for section in ("A", "B")
        for _, dest, srcs in gates[section]
        if is_z(dest)
    ]
    h4 = [list(gate) for gate in gates["C"]] == list(reversed(reversed_z)) and all(
        dims[finals[r]] == dims[full_id] for r in range(n) if is_z(r)
    )
    ymask = ((1 << v) - 1) << v
    h5 = all(values[v + t] & ymask == 1 << (v + t) for t in range(v))
    xmask = (1 << v) - 1
    j_identity = all(values[v + t] & xmask == 1 << t for t in range(v))
    return {
        "H0": h0,
        "H1": h1,
        "H2": h2,
        "H3": h3,
        "H4": h4,
        "H5": h5,
        "J": j_identity,
    }


def schedules(checker):
    labels = ((2, 0), (0, 2))
    frames = ([], [0], [1], [0, 1])
    dims, nulls = dimensions(checker, labels, frames)
    need(dims == [0, 1, 1, 2] and nulls[3] == [], "toy frame table")
    zero_id, full_id, v = 0, 3, 2
    perp = [frame_id(frames, t_perp(labels, t)) for t in range(v)]
    need(perp == [2, 1], "toy t-perp ids")
    start = [1, 2, 0, 0, 0]
    # x0, x1, y0, y1, h. Target 0 read at x0's line; target 1 read at x1's line.
    miss_gates = {
        "D": [],
        "A": [(1, 4, [0])],
        "scatter": [[], []],
        "B": [(1, 2, [0]), (2, 3, [1])],
        "C": [(3, 4, [0])],
    }
    miss_final = [3, 3, perp[0], perp[1], 3]
    values, current, climbed = replay(
        labels, frames, dims, nulls, start,
        miss_gates["D"] + miss_gates["A"] + miss_gates["B"] + miss_gates["C"],
    )
    need(climbed, "miss schedule climb")
    need(values == [1, 2, 1 ^ 4, 2 ^ 8, 16], "miss values after cleanup")
    raw, _, raw_ok = replay(
        labels, frames, dims, nulls, start,
        miss_gates["D"] + miss_gates["A"] + miss_gates["B"],
    )
    need(raw_ok, "miss raw climb")
    found = hypotheses(raw, miss_gates, v, full_id, zero_id, start, miss_final, dims)
    need(all(found[name] for name in ("H0", "H1", "H2", "H3", "H4", "H5", "J")), "miss hypotheses " + str(found))
    _, closed = close_to(labels, frames, dims, nulls, current, miss_final)
    need(not closed, "parked targets were allowed to finish on t-perp")
    need(current[2] == 1 and current[3] == 2, "targets did not park on the source lines")
    need(all(current[r] == full_id for r in (0, 4)), "C operands did not reach the full frame")
    # C does not move a target. Dropping C leaves the target frames unchanged.
    _, without_c, without_ok = replay(
        labels, frames, dims, nulls, start,
        miss_gates["D"] + miss_gates["A"] + miss_gates["B"],
    )
    need(without_ok and without_c[2] == current[2] and without_c[3] == current[3], "C moved a target")

    hit_gates = {
        "D": [],
        "A": [],
        "scatter": [[], []],
        "B": [(perp[0], 2, [4])],
        "C": [],
    }
    hit_final = [3, 3, perp[0], perp[1], 3]
    _, hit_current, hit_ok = replay(
        labels, frames, dims, nulls, start, hit_gates["B"],
    )
    need(hit_ok and hit_current[2] == perp[0], "B did not place target 0 on t-perp")
    _, hit_closed = close_to(labels, frames, dims, nulls, hit_current, hit_final)
    need(hit_closed, "reachable t-perp finals were rejected")

    close_only, close_current, close_ok = replay(
        labels, frames, dims, nulls, start, [(1, 4, [0]), (3, 4, [0])],
    )
    need(close_ok and close_current[2] == 0, "target left frame 0 without a B gate")
    close_final = [3, 3, perp[0], perp[1], 3]
    _, close_reached = close_to(labels, frames, dims, nulls, close_current, close_final)
    need(close_reached, "closing climb from frame 0 rejected")
    raw_close, _, raw_close_ok = replay(labels, frames, dims, nulls, start, [(1, 4, [0])])
    need(raw_close_ok, "close-only raw climb")
    close_found = hypotheses(
        raw_close,
        {"D": [], "A": [(1, 4, [0])], "scatter": [[], []], "B": [], "C": [(3, 4, [0])]},
        v, full_id, zero_id, start, close_final, dims,
    )
    need(all(close_found[name] for name in ("H0", "H1", "H2", "H3", "H4", "H5")), "close-only hypotheses")
    need(not close_found["J"], "close-only word unexpectedly has J = I")

    # Rejecting controls.
    mutated = dict(miss_gates)
    mutated["A"] = [(1, 4, [2])]
    mutated_raw, _, mutated_ok = replay(labels, frames, dims, nulls, start, mutated["A"])
    need(mutated_ok, "H1 mutant was frame-illegal")
    mutated_found = hypotheses(mutated_raw, mutated, v, full_id, zero_id, start, miss_final, dims)
    need(not mutated_found["H1"] and mutated_found["H5"], "H1 control did not separate")
    _, _, source_read = replay(labels, frames, dims, nulls, start, [(0, 2, [0])])
    need(not source_read, "D reading a source line was legal at frame 0")
    _, _, helper_read = replay(labels, frames, dims, nulls, start, [(0, 2, [4])])
    need(helper_read, "D reading a helper at frame 0 was rejected")
    return found


def integer_shear():
    x, h = 1, 0
    h = h + x
    h = h + x
    need(h == 2, "literal integer reverse did not double")
    restored = 2 - x
    need(restored == 1 and (restored - x) == 0, "subtraction control")
    x, h = 1, 0
    h ^= x
    h ^= x
    need(h == 0, "F2 reverse did not restore")


def main():
    checker = load_checker()
    checker_source = CHECKER.read_text()
    proof = PROOF.read_text()
    pin_texts(checker_source, proof)
    legal = census_basis(checker)
    fulls = census_dependent(checker)
    incomparable_climb(checker)
    duplicate_zero(checker)
    found = schedules(checker)
    integer_shear()
    print(
        "PASS_FULL_FRAME_C_CLIMB "
        "basis_climbs=%d ambient_frames=%d miss_J=%s"
        % (legal, fulls, found["J"])
    )


if __name__ == "__main__":
    main()
