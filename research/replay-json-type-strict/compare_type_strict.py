#!/usr/bin/env python3
"""Type-strict successor of the pinned #741 replay comparator.

The predecessor compares JSON leaves with Python ==, so True == 1, False == 0
and 1 == 1.0. Those pairs are distinct JSON values. This opt-in successor keeps
the predecessor's byte, gzip-payload, timing-key and digest rules, and requires
JSON leaves to have the same type as well as the same value.

The predecessor file is left unchanged: historical CONTENT-COVERAGE records pin
its SHA-256. Import it and replace only the leaf comparison.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREDECESSOR = ROOT / 'research/complex741-parallel-replay/compare_replays.py'


def load_predecessor():
    spec = importlib.util.spec_from_file_location('compare_replays_predecessor', PREDECESSOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def diff(x, y, at=''):
    """[(path, x_value, y_value)] for every differing leaf, with JSON types kept."""
    if type(x) is dict and type(y) is dict:
        out = [(at + '/' + k, x.get(k), y.get(k)) for k in sorted(set(x) ^ set(y))]
        for k in sorted(set(x) & set(y)):
            out += diff(x[k], y[k], at + '/' + k)
        return out
    if type(x) is list and type(y) is list and len(x) == len(y):
        return [d for i, (a, b) in enumerate(zip(x, y)) for d in diff(a, b, f'{at}/{i}')]
    if type(x) is type(y) and x == y:
        return []
    return [(at or '/', x, y)]


def compare(a, b):
    predecessor = load_predecessor()
    predecessor.diff = diff
    return predecessor.compare(a, b)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('first', type=Path)
    ap.add_argument('second', type=Path)
    ap.add_argument('--out', type=Path)
    a = ap.parse_args()
    report = compare(a.first, a.second)
    text = json.dumps(report, indent=1, sort_keys=True) + '\n'
    if a.out:
        a.out.write_text(text, encoding='utf-8')
    else:
        sys.stdout.write(text)
    print(f"{report['files']} files: {report['identical_bytes']} identical bytes, "
          f"{report['identical_payload']} identical decompressed, {len(report['accepted'])} JSON files differ "
          f"only in timing or digests of such files, {len(report['logs'])} logs differ only in elapsed "
          f"times or such digests, {len(report['other'])} other differences", file=sys.stderr)
    sys.exit(1 if report['other'] else 0)


if __name__ == '__main__':
    main()
