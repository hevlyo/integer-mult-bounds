#!/usr/bin/env python3
"""Reproduce the #741 JSON type-coercion gap and check the type-strict successor.

Finite fixture checks only. Not a cold replay and not a multiplication theorem.
Rejection does not rely on Python assertions.
"""
from hashlib import sha256
import gzip
import importlib.util
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREDECESSOR = ROOT / 'research/complex741-parallel-replay/compare_replays.py'
SUCCESSOR = HERE / 'compare_type_strict.py'
PINNED_SHA256 = '2841bb60acfae21c0c5c4a17533dea78c34b420b7b0bb87be18411f406665781'
MARKER = 'PASS_REPLAY_JSON_TYPE_STRICT'


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_tree(root, files):
    root.mkdir(parents=True)
    for name, payload in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(payload, bytes):
            path.write_bytes(payload)
        else:
            path.write_text(payload, encoding='utf-8')


def compare_pair(module, left, right):
    with tempfile.TemporaryDirectory() as tmp:
        a = Path(tmp) / 'a'
        b = Path(tmp) / 'b'
        write_tree(a, left)
        write_tree(b, right)
        return module.compare(a, b)


def accepted_empty(report, name='RESULT.json'):
    return report['other'] == {} and report['accepted'].get(name) == []


def rejected_paths(report, name, paths):
    return report['other'].get(name) == paths


def main():
    digest = sha256(PREDECESSOR.read_bytes()).hexdigest()
    require(digest == PINNED_SHA256, 'predecessor comparator hash drifted: ' + digest)

    predecessor = load_module('compare_replays_predecessor', PREDECESSOR)
    successor = load_module('compare_type_strict', SUCCESSOR)

    type_cases = [
        ('int-true', '{"kappa": 1}\n', '{"kappa": true}\n', ['/kappa']),
        ('int-false', '{"ok": 0}\n', '{"ok": false}\n', ['/ok']),
        ('int-float', '{"n": 1}\n', '{"n": 1.0}\n', ['/n']),
        ('nested-true', '{"flags": {"byte_identical": true}}\n',
         '{"flags": {"byte_identical": 1}}\n', ['/flags/byte_identical']),
        ('list-true', '{"rows": [true, 2]}\n', '{"rows": [1, 2]}\n', ['/rows/0']),
        ('admission-flag',
         '{"byte_identical": true, "assertions": 4}\n',
         '{"byte_identical": 1, "assertions": 4}\n',
         ['/byte_identical']),
    ]

    predecessor_accepted = 0
    successor_rejected = 0
    for label, left, right, paths in type_cases:
        pred = compare_pair(predecessor, {'RESULT.json': left}, {'RESULT.json': right})
        succ = compare_pair(successor, {'RESULT.json': left}, {'RESULT.json': right})
        require(accepted_empty(pred), 'predecessor did not accept ' + label + ': ' + json.dumps(pred))
        require(rejected_paths(succ, 'RESULT.json', paths),
                'successor did not reject ' + label + ': ' + json.dumps(succ))
        predecessor_accepted += 1
        successor_rejected += 1

    identical = compare_pair(successor, {'RESULT.json': '{"kappa": "1/2", "ok": true}\n'},
                             {'RESULT.json': '{"kappa": "1/2", "ok": true}\n'})
    require(identical['other'] == {} and identical['identical_bytes'] == 1,
            'identical JSON was not accepted: ' + json.dumps(identical))

    string_change = compare_pair(successor, {'RESULT.json': '{"kappa": "1/2"}\n'},
                                 {'RESULT.json': '{"kappa": "1/3"}\n'})
    require(rejected_paths(string_change, 'RESULT.json', ['/kappa']),
            'kappa string change was not rejected: ' + json.dumps(string_change))
    pred_string = compare_pair(predecessor, {'RESULT.json': '{"kappa": "1/2"}\n'},
                               {'RESULT.json': '{"kappa": "1/3"}\n'})
    require(rejected_paths(pred_string, 'RESULT.json', ['/kappa']),
            'predecessor lost the kappa string rejection')

    timing = compare_pair(successor,
                          {'RESULT.json': '{"kappa": "1/2", "seconds": 1}\n'},
                          {'RESULT.json': '{"kappa": "1/2", "seconds": 2}\n'})
    require(timing['other'] == {} and timing['accepted'].get('RESULT.json') == ['/seconds'],
            'timing-only difference was not accepted: ' + json.dumps(timing))

    payload = b'{"w": 1}'
    gzip_left = gzip.compress(payload, mtime=1)
    gzip_right = gzip.compress(payload, mtime=2)
    require(gzip_left != gzip_right, 'gzip mtime fixture did not change container bytes')
    gzip_report = compare_pair(successor, {'local/W.json.gz': gzip_left},
                               {'local/W.json.gz': gzip_right})
    require(gzip_report['other'] == {} and gzip_report['identical_payload'] == 1,
            'gzip payload identity was not accepted: ' + json.dumps(gzip_report))

    gzip_mut = gzip.compress(b'{"w": 2}', mtime=2)
    gzip_bad = compare_pair(successor, {'local/W.json.gz': gzip_left},
                            {'local/W.json.gz': gzip_mut})
    require('local/W.json.gz' in gzip_bad['other'],
            'changed gzip payload was not rejected: ' + json.dumps(gzip_bad))

    print(f'{MARKER} predecessor_sha256={PINNED_SHA256} '
          f'predecessor_accepted={predecessor_accepted} '
          f'successor_rejected={successor_rejected} '
          f'positive=identical,timing,gzip-payload '
          f'negative=kappa-string,gzip-payload no_new_kappa')


if __name__ == '__main__':
    main()
