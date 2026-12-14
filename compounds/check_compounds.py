#!/usr/bin/env python3
"""check_compounds.py -- regression check for the compounds stage.

Runs both outputs of compounds.py on step4/all.txt

    python3 compounds.py txt  ../step4/all.txt <tmp>/compounds.txt
    python3 compounds.py html ../step4/all.txt <tmp>/compounds.html

and compares each with the committed compounds.txt / compounds.html.  The
committed files are the oracle: they are this script's own output and the
source of the counts in readme.txt and the root README.

compounds.py already runs under Python 3 -- this check exists so a future
edit (or a python2-era leftover such as a one-shot zip/iterator) cannot
change the output silently.

Usage:
    python3 check_compounds.py           # run and compare
    python3 check_compounds.py --keep DIR # keep the regenerated files

Exit status: 0 = both identical to the oracle, 1 = mismatch or run failure.
"""
import argparse
import difflib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
INPUT = os.path.join(HERE, '..', 'step4', 'all.txt')
TARGETS = ('txt', 'html')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--keep', metavar='DIR',
                    help='write the regenerated files to DIR and keep them')
    args = ap.parse_args()

    if not os.path.exists(INPUT):
        print('missing input: %s' % INPUT, file=sys.stderr)
        return 1
    tmpdir = args.keep or tempfile.mkdtemp(prefix='mw_compounds_')
    os.makedirs(tmpdir, exist_ok=True)

    failed = False
    for kind in TARGETS:
        oracle = os.path.join(HERE, 'compounds.%s' % kind)
        out = os.path.join(tmpdir, 'compounds.%s' % kind)
        print('running: %s compounds.py %s ../step4/all.txt %s'
              % (sys.executable, kind, out))
        run = subprocess.run([sys.executable, 'compounds.py', kind,
                              os.path.join('..', 'step4', 'all.txt'), out],
                             cwd=HERE, capture_output=True, text=True)
        if run.returncode != 0:
            print(run.stdout[-2000:])
            print(run.stderr[-4000:], file=sys.stderr)
            print('FAIL: compounds.py %s exited %d'
                  % (kind, run.returncode), file=sys.stderr)
            failed = True
            continue
        with open(oracle, encoding='utf-8') as f:
            want = f.read().splitlines()
        with open(out, encoding='utf-8') as f:
            got = f.read().splitlines()
        if want == got:
            print('OK: compounds.%s identical (%d lines)'
                  % (kind, len(got)))
            continue
        failed = True
        print('FAIL: compounds.%s differs from the committed file'
              % kind, file=sys.stderr)
        for line in list(difflib.unified_diff(want, got, 'committed', out,
                                             n=0, lineterm=''))[:40]:
            print(line, file=sys.stderr)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
