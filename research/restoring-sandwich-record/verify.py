#!/usr/bin/env python3
"""Priced restoring sandwich on the one- and two-source dirty connector.

The fixed alphabet allows only complete calls B_j: z += B_j x_j and
A_i: y_i += A_i z. This checker adds one record family

    S_j = (B_j, then A, then B_j)

and charges one instruction-record dispatch plus every constituent map
addition. It does not import the predecessor verifier.
"""

from itertools import product


def need(condition, message):
    if not condition:
        raise ValueError(message)


def additions(op):
    return 3 if op.startswith("S") else 1


def ledger(word):
    return len(word) + sum(additions(op) for op in word)


def expand(word):
    shears = []
    for op in word:
        if op == "A":
            shears.append(("A", None))
        elif op.startswith("B"):
            shears.append(("B", 0 if op == "B" else int(op[1:])))
        elif op.startswith("S"):
            index = 0 if op == "S" else int(op[1:])
            shears.extend((("B", index), ("A", None), ("B", index)))
        else:
            raise ValueError("unknown record " + op)
    return tuple(shears)


def prefix(shears, width):
    q = e = m = 0
    for kind, index in shears:
        if kind == "B":
            need(0 <= index < width, "source index out of range")
            q ^= 1 << index
        else:
            m ^= q
            e ^= 1
    return q, e, m


def apply_shear(state, coefficient, source, target):
    need(source in state and target in state and source != target, "aliased or unknown port")
    state[target].symmetric_difference_update(
        {(coefficient,) + term for term in state[source]}
    )


def free_algebra(shears, roles, start=None):
    if start is None:
        state = {role: {(role,)} for role in roles}
    else:
        state = {role: set(start[role]) for role in roles}
    for kind, index in shears:
        if kind == "B":
            coefficient, source, target = f"B{index}", f"x{index}", "z"
        else:
            coefficient, source, target = "A", "z", "y"
        apply_shear(state, coefficient, source, target)
    return state


def expected(width):
    roles = [f"x{j}" for j in range(width)] + ["y", "z"]
    target = {role: {(role,)} for role in roles}
    for j in range(width):
        target["y"].add(("A", f"B{j}", f"x{j}"))
    return roles, target


def words(alphabet, length):
    if length == 0:
        yield ()
        return
    for shorter in words(alphabet, length - 1):
        for op in alphabet:
            yield shorter + (op,)


def optima(alphabet, width, limit):
    """Every word of at most `limit` records, classified by ledger cost.

    Every legal record contains at least one map addition, so a word of
    length L costs at least 2L. Costs below 2*(limit+1) are therefore
    completely represented by words of length at most `limit`.
    """
    roles, target = expected(width)
    found = []
    for length in range(1, limit + 1):
        for word in words(alphabet, length):
            shears = expand(word)
            need(len(shears) == ledger(word) - len(word), "addition price drifted")
            if free_algebra(shears, roles) == target:
                need(prefix(shears, width) == (0, 0, (1 << width) - 1),
                     "free algebra and prefix state disagreed")
                found.append((ledger(word), word, shears))
    need(found, "no correct word in the searched record bound")
    best = min(cost for cost, _, _ in found)
    return best, sorted(word for cost, word, _ in found if cost == best)


def invert_shears(shears, roles):
    initial = {role: {(role,)} for role in roles}
    forward = free_algebra(shears, roles)
    _, target = expected(len([role for role in roles if role.startswith("x")]))
    need(forward == target, "forward map missed the target")
    restored = free_algebra(tuple(reversed(shears)), roles, forward)
    need(restored == initial, "reverse shears did not restore")
    need(free_algebra(shears + shears, roles) == initial, "word was not an involution")


def matvec(rows, vector):
    image = 0
    for bit, row in enumerate(rows):
        if (row & vector).bit_count() % 2:
            image |= 1 << bit
    return image


def dense(word, maps, length, trials):
    width = len(maps) - 1
    checked = 0
    for values in product(range(1 << length), repeat=width + 2):
        xs = list(values[:width])
        y, z = values[width], values[width + 1]
        start = (tuple(xs), y, z)
        for op in word:
            if op == "A":
                y ^= matvec(maps[-1], z)
            else:
                index = 0 if op in ("B", "S") else int(op[1:])
                if op.startswith("B"):
                    z ^= matvec(maps[index], xs[index])
                else:
                    z ^= matvec(maps[index], xs[index])
                    y ^= matvec(maps[-1], z)
                    z ^= matvec(maps[index], xs[index])
        expect_y = values[width]
        for j, vector in enumerate(values[:width]):
            expect_y ^= matvec(maps[-1], matvec(maps[j], vector))
        need((tuple(xs), y, z) == (tuple(values[:width]), expect_y, values[width + 1]),
             "dense state missed")
        # The reverse shear list restores every initial state.
        back_y, back_z = y, z
        for kind, index in reversed(expand(word)):
            if kind == "A":
                back_y ^= matvec(maps[-1], back_z)
            else:
                back_z ^= matvec(maps[index], xs[index])
        need((tuple(xs), back_y, back_z) == start, "dense inverse missed")
        checked += 1
    need(checked == trials, "dense trial count")
    return checked


def reject(name, action, accepted):
    try:
        action()
    except ValueError:
        accepted.append(name)
    else:
        raise ValueError("negative control accepted: " + name)


def main():
    one_alpha = ("B", "A", "S")
    two_alpha = ("B0", "B1", "A", "S0", "S1")
    one_best, one_words = optima(one_alpha, 1, 3)
    two_best, two_words = optima(two_alpha, 2, 4)
    old_one, _ = optima(("B", "A"), 1, 4)
    old_two, old_two_words = optima(("B0", "B1", "A"), 2, 6)
    need(one_best == 6, "one-source extended optimum")
    need(set(one_words) == {("A", "S"), ("S", "A")}, "one-source witnesses")
    need(two_best == 8, "two-source extended optimum")
    need(set(two_words) == {("S0", "S1"), ("S1", "S0")}, "two-source witnesses")
    need(old_one == 8 and old_two == 12, "old-alphabet optima")
    need(("B", "A", "B", "A") in optima(("B", "A"), 1, 4)[1], "missing BABA witness")
    need(("B0", "B1", "A", "B0", "B1", "A") in old_two_words, "missing six-call witness")
    need(expand(("S", "A")) == expand(("B", "A", "B", "A")), "one-source packing")
    need(expand(("S0", "S1")) != expand(("B0", "B1", "A", "B0", "B1", "A")),
         "two-source word should be a different shear sequence")
    for word in one_words:
        invert_shears(expand(word), expected(1)[0])
    for word in two_words:
        invert_shears(expand(word), expected(2)[0])
    # Both orientations of each witness are the other optimal word.
    need(tuple(reversed(("S0", "S1"))) == ("S1", "S0"), "reverse records")
    identity = ((1,), (1,), (1,))
    singular = ((0b11, 0b00), (0b10, 0b11), (0b01, 0b11))
    need(matvec(singular[0], 0b01) == 0b01 and matvec(singular[0], 0b10) == 0b01,
         "singular fixture changed")
    need(matvec(singular[2], matvec(singular[0], 0b11))
         != matvec(singular[0], matvec(singular[2], 0b11)),
         "matrix fixture commutes")
    dense_cases = (
        dense(("S", "A"), identity[:2], 1, 8)
        + dense(("S0", "S1"), identity, 1, 16)
        + dense(("S0", "S1"), singular, 2, 256)
        + dense(("S1", "S0"), singular, 2, 256)
    )
    controls = []

    def require_shears(shears, width):
        roles, target = expected(width)
        need(prefix(shears, width) == (0, 0, (1 << width) - 1), "prefix miss")
        need(free_algebra(shears, roles) == target, "algebra miss")

    def require_full_price(op, declared):
        need(declared == len(expand((op,))), "undercharged constituent additions")

    reject("single_sandwich_leaves_dirt", lambda: require_shears(expand(("S0",)), 2), controls)
    reject("dropped_restoring_toggle",
           lambda: require_shears((("B", 0), ("A", None), ("B", 1), ("A", None), ("B", 1)), 2),
           controls)
    reject("read_then_toggle_body",
           lambda: require_shears(
               (("A", None), ("B", 0), ("A", None), ("A", None), ("B", 1), ("A", None)), 2),
           controls)
    reject("one_addition_price", lambda: require_full_price("S0", 1), controls)
    reject("aliased_source_and_target",
           lambda: apply_shear({"z": {("z",)}}, "B0", "z", "z"),
           controls)
    need(ledger(("S0", "S1")) - 2 == 6, "two-source addition count")
    need(len(controls) == 5, "control count")
    both = 2 * two_best
    additions_two = ledger(("S0", "S1")) - len(("S0", "S1"))
    print(
        "PASS_RESTORING_SANDWICH_RECORD"
        f" one_source={one_best} two_source={two_best}"
        f" old_one={old_one} old_two={old_two} both_two={both}"
        f" additions_two={additions_two} dense={dense_cases}"
        f" controls={len(controls)} no_new_kappa"
    )


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
