#!/usr/bin/env python3
"""todo_report.py -- why are the remaining records still TODO?

The last line of analysis2.py's summary says how many records are TODO; it
says nothing about what is blocking them.  This report classifies every TODO
record of analysis2.txt into the bucket that stopped the pipeline, so a change
to the analysis can be measured against the same taxonomy before and after.

    python3 todo_report.py                # counts per bucket
    python3 todo_report.py -n 5           # + 5 examples per bucket
    python3 todo_report.py --json         # machine-readable

Buckets (first match wins):

  no_parent                 no parent record was identified
  parent_not_substantive    the parent is a VERB/ICF/SEE record
  hub_no_parent_match       a '@'/'~' boundary exists but the parent does not
                            match the part before it
  hub_tail_unresolved       parent matches the hub boundary, the rest does not
                            resolve as a headword
  hub_resolvable            parent + headword both match at a hub  (cpd_hub
                            should have taken it -- >0 means a gap)
  stem_variant              the parent is not even a prefix of key2
  boundary_mismatch         the parent is a prefix but the '-' boundary does
                            not fall where the parent ends
  tail_verb_only            split ok, the second part is only a VERB record
  tail_absent               split ok, the second part is no headword at all
  split_ok_tail_ok          split ok and the tail is a headword -- cpd1 should
                            have taken it (>0 means a gap)
"""
import argparse
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import analysis2 as A  # noqa: E402  (local module, sets up hwcpd_dict)


def hub_candidates(key2):
    """(first, last) pairs implied by the hubs in key2, without guessing."""
    out = []
    for m in re.finditer(r'~', key2):
        i = m.start()
        out.append((re.sub(r'[~@-]', '', key2[:i]),
                    re.sub(r'[~@-]', '', key2[i + 1:])))
    for m in re.finditer(r'@', key2):
        i = m.start()
        pre = re.sub(r'[~@-]', '', key2[:i])
        post = re.sub(r'[~@-]', '', key2[i + 1:])
        if not pre or pre[-1] not in A.presandhi_hash:
            continue
        for (end, beg) in A.presandhi_hash[pre[-1]]:
            out.append((pre[0:-1] + end, beg + post))
    return out


def classify(rec, drec, bykey1):
    pr = rec.parent
    if not pr:
        return 'no_parent'
    if not pr.substantiveP():
        return 'parent_not_substantive'
    parts = re.split(r'-', rec.key2)
    found = []
    for i in range(1, len(parts)):
        fp = re.sub(r'[~@-]', '', ''.join(parts[:i]))
        lp = re.sub(r'[~@-]', '', ''.join(parts[i:]))
        if fp == pr.key1 or A.compound_pairP(pr.key1, fp, lp):
            found.append((fp, lp))
    if found:
        fp, lp = found[-1]
        if lp in drec:
            return 'split_ok_tail_ok'
        if lp in bykey1:
            return 'tail_verb_only'
        return 'tail_absent'
    if '@' in rec.key2 or '~' in rec.key2:
        cands = hub_candidates(rec.key2)
        if any(x == pr.key1 for (x, y) in cands):
            if any((x == pr.key1) and (y in drec) for (x, y) in cands):
                return 'hub_resolvable'
            return 'hub_tail_unresolved'
        return 'hub_no_parent_match'
    key2flat = re.sub(r'[~@-]', '', rec.key2)
    if pr.key1 in key2flat:
        return 'boundary_mismatch'
    return 'stem_variant'


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('analysis', nargs='?',
                    default=os.path.join(HERE, 'analysis2.txt'))
    ap.add_argument('-n', '--examples', type=int, default=0,
                    help='show N examples per bucket')
    ap.add_argument('--json', action='store_true', help='machine-readable')
    args = ap.parse_args()

    recs = A.init_analysis(args.analysis, 'prev')
    A.init_parents(recs)
    A.init_parentsa(recs)
    drec = A.init_hwcpd_dict(recs)
    bykey1 = collections.defaultdict(list)
    for r in recs:
        bykey1[r.key1].append(r)

    counts = collections.Counter()
    examples = collections.defaultdict(list)
    for rec in recs:
        if rec.status != 'TODO':
            continue
        bucket = classify(rec, drec, bykey1)
        counts[bucket] += 1
        if len(examples[bucket]) < args.examples:
            parent = rec.parent.key1 if rec.parent else None
            examples[bucket].append({'L': rec.L, 'key1': rec.key1,
                                     'key2': rec.key2, 'parent': parent})

    if args.json:
        print(json.dumps({'total_todo': sum(counts.values()),
                          'buckets': counts,
                          'examples': examples}, ensure_ascii=False,
                         indent=1))
        return 0
    print('%d TODO records in %s' % (sum(counts.values()), args.analysis))
    for bucket, n in counts.most_common():
        print('%7d  %s' % (n, bucket))
        for ex in examples[bucket]:
            print('         L=%s %s  key2=%s  parent=%s'
                  % (ex['L'], ex['key1'], ex['key2'], ex['parent']))
    for gap in ('split_ok_tail_ok', 'hub_resolvable'):
        if counts[gap]:
            print('\nNOTE: %d records in %r -- a step should have taken them'
                  % (counts[gap], gap), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
