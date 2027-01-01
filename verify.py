"""Verify the four self-contained research kits offline. CPython >=3.10."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import os

if not __debug__:
    raise RuntimeError('Assertions must be enabled')
ROOT = Path(__file__).resolve().parent


def check_folder(d):
    rows = (d / 'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    files = set()
    for row in rows:
        digest, rel = row.split('  ', 1)
        p = d / rel
        if rel in files or p.is_symlink() or not p.resolve().is_relative_to(d) or not p.is_file():
            raise ValueError(f'Invalid path {rel}')
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Digest failed for {rel}')
        files.add(rel)
    actual = {p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()
              and p.name != 'SHA256SUMS' and '__pycache__' not in p.parts}
    if files != actual:
        raise ValueError(f'Unexpected file set {files ^ actual}')
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--paper', choices=['echo', 'verification', 'trees', 'model'])
    parser.add_argument('--run', action='store_true', help='execute all programs in the selected kits')
    parser.add_argument('--strict', action='store_true', help='require exact bytes even for NumPy output')
    a = parser.parse_args()
    rc = 0
    exact = passed = total = 0
    for study in json.loads((ROOT / 'papers.json').read_text(encoding='utf-8')):
        name = study['id']
        if a.paper and name != a.paper:
            continue
        d = ROOT / 'papers' / name
        assert d.resolve().parent == ROOT / 'papers' and not d.is_symlink()
        print(name, check_folder(d), 'verified files', flush=True)
        if not a.run:
            continue
        programs = study['checks']
        assert sorted(programs) == sorted(p.name for p in d.glob('*.py'))
        for prog in programs:
            total += 1
            env = dict(os.environ, OPENBLAS_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1', OMP_NUM_THREADS='1')
            proc = subprocess.run([sys.executable, '-IB', prog], cwd=d, capture_output=True, env=env)
            if proc.returncode:
                print(name, prog, 'FAILED', proc.stderr.decode(errors='replace')[-550:], flush=True)
                rc = 1
                continue
            expected = d / ('expected.txt' if prog == 'verify.py' else Path(prog).stem + '.txt')
            status = 'program assertions'
            if expected.is_file():
                if proc.stdout == expected.read_bytes():
                    exact += 1
                    status = 'reference bytes match'
                elif prog == 'controls.py' and name in ('echo', 'model') and not a.strict:
                    status = 'internal tolerances passed, output differs from reference'
                else:
                    print(name, prog, 'OUTPUT MISMATCH', flush=True)
                    rc = 1
                    continue
            passed += 1
            print(name, prog, status, flush=True)
        check_folder(d)
    if a.run:
        print(f'{passed}/{total} passed, {exact} byte comparisons matched')
    return rc


if __name__ == '__main__':
    sys.exit(main())
