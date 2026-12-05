#!/usr/bin/env python3
"""Exact certificate for the cold residual's width-8 tensor identity.

The C-gate formula is the one stated in
research/hyperplane-end-lean/HyperplaneEnd/Clifford.lean.  Circuits run in list
order, matching ``cL (g :: c) = cL c ∘ gL g``.  This file does not import the
hyperplane-end package.
"""
from fractions import Fraction
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
EXACT = ROOT / "research/hyperplane-end-lean/HyperplaneEnd/Exact.lean"
CLIFFORD = ROOT / "research/hyperplane-end-lean/HyperplaneEnd/Clifford.lean"
MULTI = ROOT / "research/hyperplane-end-lean/HyperplaneEnd/Multi.lean"
PROOF = ROOT / "research/hyperplane-end-lean/PROOF.md"

C = tuple[Fraction, Fraction]
Vec = list[C]


def require(ok: bool, message: str) -> None:
    if not ok:
        raise SystemExit("FAIL: " + message)


def add(z: C, w: C) -> C:
    return z[0] + w[0], z[1] + w[1]


def scale(z: C, a: Fraction) -> C:
    return z[0] * a, z[1] * a


def zero() -> C:
    return Fraction(0), Fraction(0)


def basis(n: int, index: int) -> Vec:
    return [(Fraction(1), Fraction(0)) if i == index else zero() for i in range(n)]


def apply_c(v: Vec, q: int, positive: bool) -> Vec:
    """One ``C q s`` gate.  ``positive`` is Lean's ``s = true`` (coefficient +i)."""
    n = len(v)
    half = Fraction(1, 2)
    out: Vec = []
    for z in range(n):
        a = v[z]
        b = v[z ^ q]
        if positive:
            # ((1+i) a + (1-i) b) / 2
            re = a[0] - a[1] + b[0] + b[1]
            im = a[0] + a[1] - b[0] + b[1]
        else:
            # ((1-i) a + (1+i) b) / 2
            re = a[0] + a[1] + b[0] - b[1]
            im = -a[0] + a[1] + b[0] + b[1]
        out.append(scale((re, im), half))
    return out


def fourier(n: int, r: int, v: Vec, signs: tuple[bool, ...] | None = None) -> Vec:
    for i in range(r):
        positive = True if signs is None else signs[i]
        v = apply_c(v, 1 << i, positive)
    return v


def mass(v: Vec) -> Fraction:
    return sum(z[0] * z[0] + z[1] * z[1] for z in v)


def same(v: Vec, w: Vec) -> bool:
    return v == w


def bind_sources() -> dict[str, str]:
    exact = EXACT.read_text()
    clifford = CLIFFORD.read_text()
    multi = MULTI.read_text()
    proof = PROOF.read_text()
    require(
        "def fourierC (r : ℕ) : List Gate := (List.range r).map fun i => .cg (2 ^ i) true" in exact,
        "Exact.lean no longer defines fourierC as positive C gates on 2^i",
    )
    require("theorem rTensor_C7" in exact, "rTensor_C7 missing")
    require("rTensor_C8" not in exact and "fourierC 8" not in exact, "width-8 tensor theorem appeared in Exact.lean")
    require(
        "((1 + s i) v(x) + (1 - s i) v(x ⊕ q)) / 2" in clifford,
        "Clifford.lean no longer states the C-gate formula used here",
    )
    require("cL N (g :: c) = cL N c ∘ₗ gL N g" in clifford, "circuit order theorem missing")
    require("frameRank U - frameRank ⊥ = 8" in multi, "cold width 8 statement missing")
    require("9 - (frameRank U - frameRank ⊥) = 1" in multi, "cold spectator count missing")
    require("that script is not shipped in this package" in proof, "PROOF.md cold-check sentence missing")
    files = {
        "Exact.lean": EXACT,
        "Clifford.lean": CLIFFORD,
        "Multi.lean": MULTI,
        "PROOF.md": PROOF,
    }
    return {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in files.items()}


def hand_gate() -> None:
    out = apply_c(basis(2, 0), 1, True)
    require(out[0] == (Fraction(1, 2), Fraction(1, 2)), "hand value at 0")
    require(out[1] == (Fraction(1, 2), Fraction(-1, 2)), "hand value at 1")
    require(mass(out) == 1, "one-gate mass")
    out1 = apply_c(basis(2, 1), 1, True)
    require(out1[0] == (Fraction(1, 2), Fraction(-1, 2)), "hand value e1 at 0")
    require(out1[1] == (Fraction(1, 2), Fraction(1, 2)), "hand value e1 at 1")


def tensor_agrees(ambient: int, residual: int, spectator_bits: int) -> int:
    """Return the number of unequal columns.  0 means f_r = C_r ⊗ id."""
    r = residual.bit_length() - 1
    require(residual == 1 << r and spectator_bits * residual == ambient, "bad split")
    mismatches = 0
    for b in range(spectator_bits):
        for a in range(residual):
            got = fourier(ambient, r, basis(ambient, a + residual * b))
            expect = [zero() for _ in range(ambient)]
            local = fourier(residual, r, basis(residual, a))
            for a2, coeff in enumerate(local):
                expect[a2 + residual * b] = coeff
            if not same(got, expect):
                mismatches += 1
            for index, coeff in enumerate(got):
                if coeff != zero() and index // residual != b:
                    mismatches += 1
    return mismatches


def escapes_width7_split() -> Fraction:
    """Squared mass of f_8(e_0) on addresses >= 128.  The width-7 split keeps that mass at 0."""
    wide = fourier(512, 8, basis(512, 0))
    narrow = fourier(512, 7, basis(512, 0))
    high = sum(z[0] * z[0] + z[1] * z[1] for z in wide[128:])
    low_only = sum(z[0] * z[0] + z[1] * z[1] for z in narrow[128:])
    require(high > 0, "eight gates did not leave the width-7 coordinate block")
    require(low_only == 0, "seven gates moved the width-7 spectator")
    require(mass(wide) == 1 and mass(narrow) == 1, "basis-column mass")
    return high


def mutants_fail(identity_mismatches: int) -> None:
    require(identity_mismatches == 0, "width-8 identity failed before mutants")
    # Last gate uses s = false.  Compare with the positive tensor product.
    mismatches = 0
    signs = (True, True, True, True, True, True, True, False)
    for b in range(2):
        for a in range(256):
            got = fourier(512, 8, basis(512, a + 256 * b), signs)
            local = fourier(256, 8, basis(256, a))
            expect = [zero() for _ in range(512)]
            for a2, coeff in enumerate(local):
                expect[a2 + 256 * b] = coeff
            if got != expect:
                mismatches += 1
                break
        if mismatches:
            break
    require(mismatches > 0, "sign-flipped eighth gate was accepted")
    # An extra gate on qubit 8 moves the spectator bit.
    leaked = 0
    for b in range(2):
        got = fourier(512, 8, basis(512, 256 * b))
        got = apply_c(got, 256, True)
        if any(coeff != zero() and index // 256 != b for index, coeff in enumerate(got)):
            leaked += 1
    require(leaked == 2, "qubit-8 gate did not leave its spectator slice")


def main() -> None:
    hashes = bind_sources()
    hand_gate()
    width8 = tensor_agrees(512, 256, 2)
    width7 = tensor_agrees(512, 128, 4)
    require(width7 == 0, "width-7 tensor pattern failed")
    require(width8 == 0, "width-8 tensor identity failed")
    high = escapes_width7_split()
    mutants_fail(width8)
    # Each single gate i < 8 is already a tensor id on the 256|2 split.
    for i in range(8):
        q = 1 << i
        for b in range(2):
            for a in (0, 1, 17, 255):
                got = apply_c(basis(512, a + 256 * b), q, True)
                local = apply_c(basis(256, a), q, True)
                expect = [zero() for _ in range(512)]
                for a2, coeff in enumerate(local):
                    expect[a2 + 256 * b] = coeff
                require(got == expect, f"single gate {i} left the spectator")
    report = {
        "status": "PASS_COLD_WIDTH8_RESIDUAL_TENSOR",
        "identity": "fourierC(8) on C^512 equals C8 tensor id on C^256 tensor C^2",
        "columns": 512,
        "width8_mismatches": width8,
        "width7_split_mismatches": width7,
        "e0_mass_outside_width7_block": str(high),
        "hand_gate": "C(q=1) e_0 = ((1+i)/2, (1-i)/2) on C^2",
        "rejected": ["last gate s=false", "extra gate on qubit 8"],
        "source_sha256": hashes,
        "lean_kernel": "not run",
        "kappa": "unchanged",
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    print(report["status"])


if __name__ == "__main__":
    main()
