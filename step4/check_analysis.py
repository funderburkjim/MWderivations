#!/usr/bin/env python3
"""check_analysis.py -- regression check for the step4 analysis pipeline.

Re-runs

    python3 analysis2.py all all.txt <tmp>/analysis2.txt

and compares the result with the committed analysis2.txt.  The committed file
is the oracle: it is the output this pipeline produced, and every number in
readme.org (the TODO count, the cpd1 count, ...) is derived from it.

A silent regression is the failure mode this guards against.  Porting the
code from python2 to python3 once dropped 96%% of the analyses with exit code
0 and no error message: `zipped = zip(options, functions)` was a reusable
list in python2 but is a one-shot iterator in python3, so only the first
record was ever analyzed.  The summary line alone would not have caught it --
hence the byte-level comparison.

Usage:
    python3 check_analysis.py            # run and compare
    python3 check_analysis.py -v         # also print the summary table
    python3 check_analysis.py --keep OUT # keep the regenerated file

Exit status: 0 = identical to the oracle, 1 = mismatch or run failure.
"""
import argparse
import collections
import difflib
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ORACLE = os.path.join(HERE, 'analysis2.txt')
INPUT = os.path.join(HERE, 'all.txt')


def summarize(path):
    """status/note counts, with the ':detail' suffix and trailing '?' folded."""
    status = collections.Counter()
    note = collections.Counter()
    with open(path, encoding='utf-8') as f:
        for line in f:
            parts = line.rstrip('\n').split('\t')
            status[parts[6]] += 1
            note[parts[7].split(':')[0].rstrip('?')] += 1
    return status, note


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('-v', '--verbose', action='store_true',
                    help='print the status/note summary table')
    ap.add_argument('--keep', metavar='OUT',
                    help='write the regenerated analysis to OUT and keep it')
    args = ap.parse_args()

    for path in (ORACLE, INPUT):
        if not os.path.exists(path):
            print('missing input: %s' % path, file=sys.stderr)
            return 1

    tmpdir = tempfile.mkdtemp(prefix='mw_analysis_')
    out = args.keep or os.path.join(tmpdir, 'analysis2.txt')
    print('running: %s analysis2.py all all.txt %s' % (sys.executable, out))
    run = subprocess.run([sys.executable, 'analysis2.py', 'all', 'all.txt', out],
                         cwd=HERE, capture_output=True, text=True)
    if run.returncode != 0:
        print(run.stdout[-2000:])
        print(run.stderr[-4000:], file=sys.stderr)
        print('FAIL: analysis2.py exited %d' % run.returncode, file=sys.stderr)
        return 1

    with open(ORACLE, encoding='utf-8') as f:
        want = f.read().splitlines()
    with open(out, encoding='utf-8') as f:
        got = f.read().splitlines()

    wstatus, wnote = summarize(ORACLE)
    gstatus, gnote = summarize(out)
    if args.verbose:
        print('\n%-10s %8s %8s' % ('status', 'oracle', 'regen'))
        for k in sorted(set(wstatus) | set(gstatus)):
            print('%-10s %8d %8d' % (k, wstatus[k], gstatus[k]))
        print('\n%-12s %8s %8s' % ('note', 'oracle', 'regen'))
        for k in sorted(set(wnote) | set(gnote)):
            print('%-12s %8d %8d' % (k, wnote[k], gnote[k]))

    if want == got:
        print('OK: %d records, identical to analysis2.txt (%d TODO)'
              % (len(got), gstatus['TODO']))
        return 0

    print('FAIL: output differs from analysis2.txt', file=sys.stderr)
    print('  oracle: %d records, %d TODO' % (len(want), wstatus['TODO']),
          file=sys.stderr)
    print('  regen : %d records, %d TODO' % (len(got), gstatus['TODO']),
          file=sys.stderr)
    for line in list(difflib.unified_diff(want, got, 'analysis2.txt', out,
                                         n=0, lineterm=''))[:40]:
        print(line, file=sys.stderr)
    return 1


if __name__ == '__main__':
    sys.exit(main())
