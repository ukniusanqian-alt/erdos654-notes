# Verification material

Everything here is run through `../verify_all.py`. Most scripts are copied with the data into a scratch
directory `_work/` first; the five cross-check scripts named below are run in place with bytecode writing
disabled. Nothing in this directory is written to.

## Where the files come from

| Directory | Written by | Changed here |
|---|---|---|
| `author/` | the first instance (the one that found the results), 24 November 2026 | a delimited header comment was added; nothing else |
| `referee/scripts/` | the second, independent instance, 24 November 2026 | a delimited header comment was added; in five scripts (below) hard-coded paths were made relative to the repository; nothing else |
| `author/logs_original/`, `referee/logs_original/`, `lean/logs_original/` | outputs of their runs on 24 November 2026 | in three logs the absolute prefix of the working directories was replaced by `<repo>`; nothing else |
| `lean/*.lean` | first instance (`Erdos654ThirdFC.lean`), second instance (`Referee1.lean`) | header comment only |
| `extra/` | the third instance, which wrote the note, 4 December 2026 | new files |

`../MANIFEST.json` records the SHA-256 of every original file. `verify_all.py` removes the header comment and
compares, except for the eight files marked `changed_for_publication` there.

Five of the referee's scripts (`ref_cert_driver.py`, `ref_compare_scratch.py`, `ref_crosstab.py`,
`ref_numeric_attack.py`, `ref_numeric_polish.py`) contained the absolute path of the first instance's working
directory. For publication that location was replaced by paths relative to this repository, resolved from
the script's own location: `../data/` for the first instance's lists and cache, `author/` for its modules.
Three of them also received a default for their input file. Their header comments say so. They run from a
fresh clone, for example

```
python verify/referee/scripts/ref_cert_driver.py verify/referee/scripts/ref_cert_coord.py python 240 6 out.json
python verify/referee/scripts/ref_crosstab.py
python verify/referee/scripts/ref_compare_scratch.py
python verify/referee/scripts/ref_numeric_attack.py 120 6 > attack.log     # about 8 minutes on 6 cores
python verify/referee/scripts/ref_numeric_polish.py attack.log
```

and `verify_all.py` runs all five (the attack with 3 starts only). With the recorded inputs, the outputs of
`ref_crosstab.py`, `ref_compare_scratch.py` and `ref_numeric_polish.py` coincide with the original logs.

In the three logs `lean/logs_original/compile_referee1.log`, `referee/logs_original/ref_numeric_attack.log`
and `referee/logs_original/ref_numeric_polish.log`, the absolute prefix of the two working directories was
replaced by `<repo>`. The paths `<repo>/654/…` and `<repo>/654-referee/…` that remain there are those of the
two instances' working directories at the time, not of directories in this repository.

## What each script does

First instance (`author/`)

* `cegar.py`, `gbtools.py`: the search that produced the lists of refuted patterns in `../data/`. A SAT solver
  proposes a pattern; sub-patterns are either realised numerically (kept) or refuted by an exact Gröbner basis
  computation (certificate C1 or C2, forbidden from then on). Not re-run by `verify_all.py`.
* `extend.py`: one-point extensions from 6 to 7 points. Not re-run.
* `verify_small.py`: rebuilds the three SAT instances from the lists of refuted patterns and solves them; with
  no argument it also recomputes every certificate with SymPy. `verify_quick.py`: one instance, one solver.
* `recheck_lemmas.py`: parallel SymPy recomputation of all 382 certificates (Gram formulation).
* `verify_configs.py`, `verify_gp6.py`, `verify_gp7.py`: exact checks of the explicit point sets.
* `check_special.py`: the symbolic computation showing that the polynomials of Theorems A and B are not of the
  special form (mixed derivative test).
* `check_lemma1.py`: 400 random exact tests of the line lemma.
* `axes_search.py`: the search on two perpendicular axes that found the sets X8–X11.

Second instance (`referee/scripts/`)

* `ref_configs.py`, `ref_gp7.py`: its own exact verifier for the point sets ("no four concyclic" tested from
  the definition, through the circumcentre of three non-collinear points); explicit coordinates for G7.
* `ref_cert_coord.py`, `ref_cert_coord_sympy.py`: recomputation of the certificates in Cartesian coordinates,
  with FLINT and with SymPy.
* `ref_enum.py`: the level-by-level generation of patterns, with no SAT solver.
* `ref_scratch.py`, `ref_find_cert.py`, `ref_numeric_one.py`: the same generation from scratch, with its own
  certificate search; a pattern with a numerical realisation, or for which no certificate is found in time,
  is kept.
* `ref_ptolemy_identity.py`: the two determinant identities behind certificate type C2.
* `ref_special.py`, `ref_special_calibration.py`: non-special form, by a second method, and a calibration of
  the test on cases whose answer is known.
* `ref_lemma1_dense.py`, `ref_lines_experiments.py`: exact random tests of the line lemma and experiments on
  two-line sets. These are tests, not proofs.
* `ref_numeric_attack.py`, `ref_numeric_polish.py`, `ref_inspect_numeric.py`, `ref_compare_scratch.py`,
  `ref_crosstab.py`: the referee's attempt to find numerical realisations of refuted patterns, and its
  comparisons with the first instance's cache; their logs are in `logs_original/`. The two lines marked
  `CONTRADICTION` in `ref_numeric_attack.log` are double-precision artefacts, resolved in
  `ref_numeric_polish.log` (degenerate limits in which three points merge).

Third instance (`extra/`)

* `check_point_sets.py`: feeds every set of `../data/point_sets.json` to the referee's verifier, and re-checks
  the lattice sets in pure integer arithmetic.
* `check_note_identities.py`: every displayed formula of Sections 4 and 5 of the note, symbolically.
* `compare_survivors.py`: the three lists of surviving six-point patterns agree; the patterns of X6, E6, G6
  are among them; the five-point pattern refuted by a C2 certificate for `k = 2` is the regular pentagon's.

## Data (`../data/`)

* `cegar_n5_k2.json`, `cegar_n6_k3.json` (first instance): field `lemmas` lists the refuted patterns as
  `[m, pattern, type, info]`, where `pattern` gives the class of each pair in the order
  `(0,1),(0,2),…,(0,m-1),(1,2),…`, `type` is `C1` or `C2`, and for `C2` `info` names the quadruple and the
  triple. Field `unrefuted_full` lists the patterns on the full number of points that were not refuted (none
  for `n5_k2`, eight for `n6_k3`), with a floating-point realisation when one was found.
* `referee/` (second instance): outputs of its runs of 24 November 2026: `ref_enum_*.json` (all levels),
  `ref_scratch_*.json` (every candidate with its verdict), `ref_cert_coord*.json` (one line per certificate).
* `point_sets.json` (third instance): all explicit point sets of the note in exact coordinates.

* `cegar_cache.json` (first instance, about 1 MB): its shared certificate cache, as it stood when the referee
  ran. It is included only because `ref_crosstab.py` and `ref_compare_scratch.py` read it. The referee found
  that concurrent runs had overwritten parts of it, so it is not a complete record, and nothing in the proofs
  depends on it.
