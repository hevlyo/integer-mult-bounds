#!/usr/bin/env python3
"""Phase-C cleanup is recorded as ADD coefficient +1.

The pinned exporter writes every scalar gate, including the phase-C inverse of
a phase-B source write, with coefficient +1. Signed integer replay of that
pair sends 0 to 2. Odd-coefficient XOR restores 0. Negating only the phase-C
coefficient also restores 0. The reverse local-cover walk negates every
coefficient and undoes the completed integer image; it is not the coefficient
stored in the forward record. The eight-bank local step uses +1 forward and
-1 reverse, and the identity fails if the reverse step is also +1.

Python 3.12 standard library only. No selected-word replay.
"""
import json
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPORTER = ROOT / "research/e8-bit-carrier-skeleton/code/bit/export_records.py"
CONSUMER = (
    ROOT
    / "research/e8-bit-p111-tuned/vendor/pr510/e8-r480-nine-stage"
    / "vendor/e8-r715-eleven-stage-whole/code/global_k.py"
)
MARKER = "PASS_PHASE_C_ADD_COEFFICIENT"

# One phase-B source write and its literal phase-C reverse.
# Registers: x0=0, x1=1, y0=2, y1=3, helper=4. Frames: 0 empty, 1 span{e1},
# 2 span{e2}, 3 the plane. h=2 labels (2,0) and (0,2).
WORD = {
    "h": 2,
    "v": 2,
    "R": 1,
    "form": "<x,y>/2",
    "lines": [[2, 0], [0, 2]],
    "frames": [[], [0], [1], [0, 1]],
    "start": [1, 2, 0, 0, 0],
    "final": [3, 3, 0, 0, 3],
    "D": [],
    "A": [],
    "ret": [],
    "scatter": [[], []],
    "B": [[1, 0, [4]]],
    "C": [[3, 0, [4]]],
}
EXPECTED_RECORDS = (
    (0, 4, 0, 1, 1, 0),
    (1, 0, 4, 1, 1, 4),
    (0, 0, 1, 3, 1, 0),
    (0, 4, 1, 3, 1, 0),
    (1, 0, 4, 1, 3, 5),
    (0, 1, 2, 3, 1, 0),
)


def fail(message):
    raise SystemExit(message)


def need(condition, message):
    if not condition:
        fail(message)


def signed_replay(adds, coefficients, start=0, source=1):
    dest = start
    for (op, x, y, _c, _f, _ph), coef in zip(adds, coefficients):
        need(op == 1 and x == 0 and y == 4, "unexpected ADD operands")
        dest += coef * source
    return dest


def f2_replay(adds, coefficients, start=0, source=1):
    dest = start
    for coef in coefficients:
        if coef & 1:
            dest ^= source
    return dest


def norm_replay(adds, coefficients):
    """Cancellation-free magnitude, as global_k.py accumulates abs(c)."""
    norm = [1, 1, 1, 1, 1]
    trace = []
    for (op, x, y, _c, _f, _ph), coef in zip(adds, coefficients):
        norm[x] += abs(coef) * norm[y]
        trace.append(norm[x])
    return trace


def recipe(stages_pairs):
    out = [{"kind": "local", "stage": 0, "pair": 0, "reverse": False}]
    stage = 1
    for j in range(stages_pairs):
        out.append({"kind": "local", "stage": stage, "pair": j, "reverse": True})
        stage += 1
        if j < stages_pairs - 1:
            out.append({"kind": "bridge", "dst": j, "src": j + 1, "coefficient": 1})
        out.append({"kind": "local", "stage": stage, "pair": j, "reverse": False})
        stage += 1
        if j < stages_pairs - 1:
            out.append({"kind": "bridge", "dst": j, "src": j + 1, "coefficient": -1})
    for j in reversed(range(stages_pairs - 1)):
        out.append({"kind": "bridge", "dst": j + 1, "src": j, "coefficient": 1})
    out.append({"kind": "exchange"})
    return out


def bank(pairs, events, reverse_sign=-1, skip=-1):
    """Transcription of global_k.recipe / small for the integer eight-bank step."""
    size = 2 * pairs
    matrix = [[int(i == j) for j in range(size)] for i in range(size)]
    count = 0

    def add(dest, src, coef):
        matrix[dest] = [a + coef * b for a, b in zip(matrix[dest], matrix[src])]

    for event in events:
        kind = event["kind"]
        if kind == "local":
            pair = event["pair"]
            if event["reverse"]:
                add(2 * pair, 2 * pair + 1, reverse_sign)
            else:
                add(2 * pair + 1, 2 * pair, 1)
        elif kind == "bridge":
            dest, src, coef = event["dst"], event["src"], event["coefficient"]
            for row, col, sign in (
                (2 * dest, 2 * src, coef),
                (2 * src + 1, 2 * dest + 1, -coef),
            ):
                if count != skip:
                    add(row, col, sign)
                count += 1
        else:
            need(kind == "exchange", "unknown bank event")
            for j in range(pairs):
                matrix[2 * j], matrix[2 * j + 1] = (
                    matrix[2 * j + 1],
                    [-entry for entry in matrix[2 * j]],
                )
    return matrix, count


def identity(pairs):
    size = 2 * pairs
    return [[int(i == j) for j in range(size)] for i in range(size)]


def main():
    exporter = EXPORTER.read_text()
    consumer = CONSUMER.read_text()
    need(
        "for s in srcs: rec.append((1,d,s,1,f,ph))" in exporter
        and "run(c['B'],4); run(c['C'],5)" in exporter
        and "ADD(1,dst,src,1,frame,phase)" in exporter,
        "exporter no longer writes every ADD at coefficient +1",
    )
    need(
        "if c&1: val[x]^=val[y]" in consumer
        and "norm[x]+=abs(c)*norm[y]" in consumer
        and "events.append([1,x,y,-c if reverse else c,f,int(reverse)])" in consumer
        and "add(2*p,2*p+1,-1) if e['reverse'] else add(2*p+1,2*p,1)" in consumer
        and "dict(kind='bridge',dst=j,src=j+1,coefficient=-1)" in consumer,
        "consumer no longer matches the pinned XOR, abs-norm, and reverse-sign rules",
    )

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        word_path = folder / "word.json"
        word_path.write_text(json.dumps(WORD))
        out = folder / "records"
        run = subprocess.run(
            ["python3", "-B", str(EXPORTER), str(word_path), str(out)],
            check=False,
            capture_output=True,
            text=True,
        )
        need(run.returncode == 0, "exporter failed: " + run.stderr)
        raw = (out / "249-records.bin").read_bytes()
    need(len(raw) % 24 == 0, "record file is not a sequence of 24-byte tuples")
    records = tuple(struct.unpack_from("<6i", raw, offset) for offset in range(0, len(raw), 24))
    need(records == EXPECTED_RECORDS, "exported records differ: %s" % (records,))
    adds = [row for row in records if row[0] == 1]
    need(len(adds) == 2, "expected the phase-B ADD and its phase-C ADD")
    need(adds[0][5] == 4 and adds[1][5] == 5, "phases are not 4 then 5")
    need(adds[0][3] == 1 and adds[1][3] == 1, "a cleanup coefficient is not +1")
    need(adds[0][1] < WORD["v"], "the phase-B destination is not a source register")
    need(adds[0][1:3] == adds[1][1:3] == (0, 4), "cleanup is not the same source write")

    forward = [1, 1]
    integer_image = signed_replay(adds, forward)
    f2_image = f2_replay(adds, forward)
    subtracted = signed_replay(adds, [1, -1])
    even_cleanup = f2_replay(adds, [1, 2])
    norms = norm_replay(adds, forward)
    need(integer_image == 2, "two +1 additions did not double, got %s" % integer_image)
    need(f2_image == 0, "odd XOR did not restore, got %s" % f2_image)
    need(subtracted == 0, "negated phase-C coefficient did not restore")
    need(even_cleanup == 1, "even cleanup coefficient was not ignored by the parity rule")
    need(norms == [2, 3], "cancellation-free norm did not grow through both +1 gates: %s" % norms)

    # Reverse-orientation walk: negate every coefficient and reverse the ADDs.
    # Started from the forward integer image, it is the inverse. Started from 0,
    # it is not a second copy of the forward update.
    reverse_coefs = [-row[3] for row in reversed(adds)]
    need(reverse_coefs == [-1, -1], "reverse orientation did not negate both ADD coefficients")
    need(signed_replay(list(reversed(adds)), reverse_coefs, start=integer_image) == 0,
         "negated reverse walk did not undo the integer image")
    need(signed_replay(list(reversed(adds)), reverse_coefs, start=0) == -2,
         "negated reverse walk from zero was not a distinct map")

    for pairs, bridges in ((1, 0), (2, 6)):
        events = recipe(pairs)
        got, count = bank(pairs, events)
        need(count == bridges and got == identity(pairs),
             "published signs failed for K=%s" % pairs)
        broken, _ = bank(pairs, events, reverse_sign=1)
        need(broken != identity(pairs), "reverse +1 unexpectedly restored K=%s" % pairs)
        if pairs == 2:
            need(all(bank(pairs, events, skip=i)[0] != identity(pairs) for i in range(bridges)),
                 "an omitted bridge still restored the identity")
    need(bank(1, recipe(1), reverse_sign=1)[0] == [[3, 2], [-2, -1]],
         "K=1 reverse-+1 witness moved")

    print(MARKER)
    print(json.dumps({
        "status": MARKER,
        "phase_b_record": list(adds[0]),
        "phase_c_record": list(adds[1]),
        "integer_after_two_plus_one": integer_image,
        "f2_after_two_odd_xor": f2_image,
        "integer_after_phase_c_negated": subtracted,
        "f2_after_even_phase_c": even_cleanup,
        "cancellation_free_norm": norms,
        "reverse_orientation_coefficients": reverse_coefs,
        "kappa": None,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
