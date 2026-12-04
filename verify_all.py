#!/usr/bin/env python3
"""
verify_all.py -- re-run the checks behind the note in note/erdos654.tex.

Usage (from the repository root, with the packages of requirements.txt installed):

    python verify_all.py              # default set, a few minutes on 6 cores
    python verify_all.py --full       # also the slow independent re-derivations (about 15 more minutes)
    python verify_all.py --jobs 4     # number of worker processes (default 6, never more than 6)
    python verify_all.py --only sets,enum   # run only the named groups

This file is only a driver.  It contains no mathematics.  It
  1. checks that every file copied from the two working directories is byte-identical to its
     original once the delimited header comment is removed (SHA-256 recorded in MANIFEST.json);
     the eight files in which absolute paths were replaced for publication are listed there and
     are exempt from this comparison;
  2. copies the scripts and the data files into a scratch directory `_work/` laid out as the scripts
     expect (the author's scripts look for the lemma lists next to themselves; the referee's write to
     `logs/` next to `scripts/`), so the copies in `verify/` and `data/` are never written to;
  3. runs each check as a separate process, saves its output in `_work/logs/`, and compares the
     decisive output lines with the values quoted in the note;
  4. prints a table and exits with status 0 only if every selected check passed.

What is NOT run here: the search that produced the lemma lists (verify/author/cegar.py, extend.py),
the Lean check (see verify/lean/README.md), and the referee's numerical attack at full strength
(120 starts per pattern, about 8 minutes; only a 3-start smoke run is made, see verify/README.md).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(ROOT, '_work')
LOGS = os.path.join(WORK, 'logs')
PY = sys.executable
RESULTS = []


def sha(path_or_bytes):
    b = path_or_bytes if isinstance(path_or_bytes, bytes) else open(path_or_bytes, 'rb').read()
    return hashlib.sha256(b).hexdigest()


def record(group, name, ok, detail, dt):
    RESULTS.append((group, name, ok, detail, dt))
    print('  [%s] %-46s %s  (%.1f s)' % ('PASS' if ok else 'FAIL', name, detail, dt), flush=True)


def run(group, name, cmd, cwd, expect, timeout=3600, env=None):
    """Run cmd, save its output, and require every regular expression in `expect` to match it."""
    t0 = time.time()
    e = dict(os.environ)
    e['PYTHONDONTWRITEBYTECODE'] = '1'
    if env:
        e.update(env)
    try:
        p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           timeout=timeout, env=e)
        out, rc = p.stdout, p.returncode
    except subprocess.TimeoutExpired as ex:
        out, rc = (ex.stdout or '') + '\nTIMEOUT', -1
    with open(os.path.join(LOGS, re.sub(r'[^A-Za-z0-9_.-]+', '_', name) + '.log'), 'w') as fh:
        shown = ['python' if c == PY else (os.path.relpath(c, ROOT) if os.path.isabs(c) and c.startswith(ROOT) else c)
                 for c in cmd]
        fh.write('$ ' + ' '.join(shown) + '\n' + out)
    missing = [pat for pat in expect if not re.search(pat, out, re.M)]
    ok = (rc == 0) and not missing
    detail = 'ok' if ok else ('exit %d; missing: %s' % (rc, missing[:2]))
    record(group, name, ok, detail, time.time() - t0)
    return out


# ------------------------------------------------------------------ 1. manifest
def check_manifest():
    t0 = time.time()
    man = json.load(open(os.path.join(ROOT, 'MANIFEST.json')))
    bad = []
    changed = 0
    for f in man['files']:
        b = open(os.path.join(ROOT, f['path']), 'rb').read()
        if 'changed_for_publication' in f:
            changed += 1          # absolute paths replaced; not comparable with the original byte for byte
            continue
        if f['header_added']:
            text = b.decode('utf8')
            lean = f['path'].endswith('.lean')
            beg = man['lean_header_begin' if lean else 'header_begin']
            end = man['lean_header_end' if lean else 'header_end']
            i, j = text.find(beg), text.find(end)
            if i < 0 or j < 0:
                bad.append(f['path']); continue
            b = (text[:i] + text[j + len(end):]).encode('utf8')
        if sha(b) != f['original_sha256']:
            bad.append(f['path'])
    record('manifest', 'copied files match recorded originals', not bad,
           '%d identical, %d with paths replaced' % (len(man['files']) - changed, changed) if not bad
           else 'MISMATCH: %s' % bad[:3], time.time() - t0)


# ------------------------------------------------------------------ 2. staging
def stage():
    if os.path.isdir(WORK):
        shutil.rmtree(WORK)
    os.makedirs(LOGS)
    A = os.path.join(WORK, 'author'); os.makedirs(A)
    for f in os.listdir(os.path.join(ROOT, 'verify', 'author')):
        if f.endswith('.py'):
            shutil.copy(os.path.join(ROOT, 'verify', 'author', f), A)
    for f in ('cegar_n5_k2.json', 'cegar_n6_k3.json'):
        shutil.copy(os.path.join(ROOT, 'data', f), A)
    R = os.path.join(WORK, 'referee')
    shutil.copytree(os.path.join(ROOT, 'verify', 'referee', 'scripts'), os.path.join(R, 'scripts'))
    os.makedirs(os.path.join(R, 'logs'))
    shutil.copytree(os.path.join(ROOT, 'verify', 'extra'), os.path.join(WORK, 'extra'))
    return A, R


def lemmas():
    L = {}
    for f in ('cegar_n5_k2.json', 'cegar_n6_k3.json'):
        for l in json.load(open(os.path.join(ROOT, 'data', f)))['lemmas']:
            L[(l[0], tuple(l[1]))] = l
    return [L[k] for k in sorted(L)]


def certificates(group, name, checker, jobs, timeout_each):
    """Call the referee's checker once per certificate (same protocol as ref_cert_driver.py)."""
    t0 = time.time()
    L = lemmas()

    def work(l):
        m, key, kind, info = l
        try:
            r = subprocess.run([PY, checker, 'one', str(m), json.dumps(key), kind, str(info)],
                               capture_output=True, text=True, timeout=timeout_each)
            return (r.stdout.strip() or 'ERR ' + r.stderr.strip()[-200:])
        except subprocess.TimeoutExpired:
            return 'TIMEOUT'
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(work, L))
    conf = sum(1 for r in res if r.startswith('CONFIRMED'))
    kinds = {}
    for l in L:
        kinds[(l[0], l[2])] = kinds.get((l[0], l[2]), 0) + 1
    with open(os.path.join(LOGS, name.replace(' ', '_') + '.log'), 'w') as fh:
        for l, r in zip(L, res):
            fh.write('%d %s %s %s -> %s\n' % (l[0], l[1], l[2], l[3], r))
    c1 = sum(v for (m, k), v in kinds.items() if k == 'C1'); c2 = sum(v for (m, k), v in kinds.items() if k == 'C2')
    record(group, name, conf == len(L) == 382,
           '%d/%d confirmed (C1: %d, C2: %d)' % (conf, len(L), c1, c2), time.time() - t0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--full', action='store_true')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    jobs = max(1, min(6, a.jobs))
    only = set(x for x in a.only.split(',') if x)
    want = lambda g: (not only) or g in only
    t_all = time.time()
    print('python %s' % sys.version.split()[0])
    for mod in ('sympy', 'flint', 'pysat', 'numpy', 'scipy'):
        try:
            m = __import__(mod)
            print('  %-6s %s' % (mod, getattr(m, '__version__', '?')))
        except Exception as ex:
            print('  %-6s MISSING (%s)' % (mod, ex))
    A, R = stage()
    RS = os.path.join(R, 'scripts')
    X = os.path.join(WORK, 'extra')
    D = os.path.join(ROOT, 'data')

    if want('manifest'):
        print('manifest'); check_manifest()

    if want('sets'):
        print('explicit point sets (exact arithmetic)')
        run('sets', 'author verify_configs.py', [PY, 'verify_configs.py'], A, [r'^ALL OK$'])
        run('sets', 'author verify_gp6.py', [PY, 'verify_gp6.py'], A, [r'^VERIFIED$'])
        run('sets', 'author verify_gp7.py', [PY, 'verify_gp7.py'], A, [r'^VERIFIED$'])
        run('sets', 'referee ref_configs.py', [PY, 'ref_configs.py'], RS, [r'^ALL OK$'])
        run('sets', 'referee ref_gp7.py', [PY, 'ref_gp7.py'], RS, [r'^VERIFIED$'])
        run('sets', 'extra check_point_sets.py', [PY, 'check_point_sets.py', os.path.join(D, 'point_sets.json'), RS],
            X, [r'^ALL POINT SETS OK$'])

    if want('identities'):
        print('symbolic identities used in the proofs')
        run('identities', 'referee ref_ptolemy_identity.py', [PY, 'ref_ptolemy_identity.py'], RS,
            [r'det D \+ 4\*incircle\^2 == 0 : True', r'CM3 - 4\*orient\^2 == 0\s+: True'])
        run('identities', 'referee ref_special.py', [PY, 'ref_special.py'], RS,
            [r'equals author\'s ratio:\s+True', r'equals author\'s Psi:\s+True',
             r'intersecting dependent=p: F divides numerator of T \?\s+False'])
        run('identities', 'referee ref_special_calibration.py', [PY, 'ref_special_calibration.py'], RS,
            [r'x\+y\s+test value: 0'])
        run('identities', 'author check_special.py', [PY, 'check_special.py'], A, [r'dist identity: 0'])
        run('identities', 'extra check_note_identities.py', [PY, 'check_note_identities.py'], X,
            [r'^ALL IDENTITIES OK$'])

    if want('certs'):
        print('algebraic certificates for the refuted patterns')
        certificates('certs', 'referee ref_cert_coord.py (flint, Cartesian)', os.path.join(RS, 'ref_cert_coord.py'),
                     jobs, 600)
        run('certs', 'author recheck_lemmas.py (sympy, Gram)', [PY, 'recheck_lemmas.py', str(jobs)], A,
            [r'finished: 382 lemmas, confirmed 382, not confirmed 0'])

    if want('enum'):
        print('exhaustive pattern generation')
        run('enum', 'referee ref_enum.py 5 2 (author lemmas)',
            [PY, os.path.join(RS, 'ref_enum.py'), '5', '2', os.path.join(D, 'cegar_n5_k2.json')], R,
            [r'RESULT n=5 k=2 : surviving 5-point patterns = 0'])
        run('enum', 'referee ref_enum.py 7 3 (author lemmas)',
            [PY, os.path.join(RS, 'ref_enum.py'), '7', '3', os.path.join(D, 'cegar_n6_k3.json')], R,
            [r'level 6: .* surviving patterns up to isomorphism 8 ',
             r'level 7: raw extensions 686, killed by lemmas 686, surviving patterns up to isomorphism 0',
             r'RESULT n=7 k=3 : surviving 7-point patterns = 0'])
        run('enum', 'referee ref_scratch.py 5 2 (from scratch)',
            [PY, os.path.join(RS, 'ref_scratch.py'), '5', '2', PY, '120', str(jobs)], R,
            [r'RESULT n=5 k=2: surviving 5-point patterns: 0'])
        run('enum', 'extra compare_survivors.py',
            [PY, 'compare_survivors.py', D, os.path.join(R, 'logs', 'ref_enum_n7_k3.json'), RS],
            X, [r'^SURVIVOR LISTS AGREE$'])

    if want('cross'):
        print("the referee's cross-checks against the first instance's data (run in place, from verify/referee/scripts)")
        RR = os.path.join(ROOT, 'verify', 'referee', 'scripts')
        nb = {'PYTHONDONTWRITEBYTECODE': '1'}
        run('cross', 'referee ref_cert_driver.py (flint, Cartesian)',
            [PY, os.path.join(RR, 'ref_cert_driver.py'), os.path.join(RR, 'ref_cert_coord.py'), PY, '600', str(jobs),
             os.path.join(LOGS, 'ref_cert_driver_out.json')], ROOT,
            [r'finished: 382 lemmas, confirmed 382, timeout 0, other 0'], env=nb)
        run('cross', 'referee ref_crosstab.py', [PY, os.path.join(RR, 'ref_crosstab.py')], ROOT,
            [r'contradictory cells \(one side has a realisation, the other a refutation\): 0'], env=nb)
        run('cross', 'referee ref_compare_scratch.py', [PY, os.path.join(RR, 'ref_compare_scratch.py')], ROOT,
            [r'level 4: .* common 3 ; only referee 0 ; only author 0 ',
             r'level 5: .* common 157 ; only referee 6 ; only author 0 ',
             r'level 6: .* common 222 ; only referee 0 ; only author 0 '], env=nb)
        run('cross', 'referee ref_numeric_polish.py', [PY, os.path.join(RR, 'ref_numeric_polish.py')], ROOT,
            [r'flagged patterns: 2', r'TOTAL genuine realisations of certified-unrealisable patterns: 0'], env=nb)
        run('cross', 'referee ref_numeric_attack.py (3-start smoke run)',
            [PY, os.path.join(RR, 'ref_numeric_attack.py'), '3', str(jobs)], ROOT,
            [r'lemmas attacked: 382, starts each: 3'], env=nb)

    if want('lines'):
        print('line lemma and two-line sets (exact random tests; not proofs)')
        run('lines', 'author check_lemma1.py', [PY, 'check_lemma1.py'], A, [r'^tests 400 violations 0$'])
        run('lines', 'referee ref_lemma1_dense.py', [PY, 'ref_lemma1_dense.py'], RS, [r'violations\D+0\b'])

    if a.full:
        print('--full: slow independent re-derivations')
        if want('certs'):
            certificates('certs', 'referee ref_cert_coord_sympy.py (sympy, Cartesian)',
                         os.path.join(RS, 'ref_cert_coord_sympy.py'), min(jobs, 3), 1200)
        if want('enum'):
            run('enum', 'referee ref_scratch.py 7 3 (from scratch)',
                [PY, os.path.join(RS, 'ref_scratch.py'), '7', '3', PY, '150', str(min(jobs, 5)), PY], R,
                [r'RESULT n=7 k=3: surviving 7-point patterns: 0'], timeout=7200)
            run('enum', 'author verify_small.py skip (SAT)', [PY, 'verify_small.py', 'skip'], A,
                [r'SAT part: ALL UNSAT'], timeout=7200)
        if want('lines'):
            run('lines', 'referee ref_lines_experiments.py', [PY, 'ref_lines_experiments.py'], RS, [r'.'], timeout=7200)

    print()
    print('%-10s %-48s %-6s %s' % ('group', 'check', 'result', 'detail'))
    for g, n, ok, d, dt in RESULTS:
        print('%-10s %-48s %-6s %s' % (g, n, 'PASS' if ok else 'FAIL', d))
    nfail = sum(1 for r in RESULTS if not r[2])
    print()
    print('%d checks, %d failed, total time %.0f s; raw outputs in _work/logs/' % (len(RESULTS), nfail, time.time() - t_all))
    sys.exit(1 if nfail else 0)


if __name__ == '__main__':
    main()
