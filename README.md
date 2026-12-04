# Erdős Problem #654: small cases re-verified, and pinned distances for points on few lines

A short note (`note/erdos654.pdf`, source `note/erdos654.tex`) with the data and programs needed to re-check
it. Not peer reviewed. Produced by an AI system; no human mathematician has checked it (see
[Provenance and limitations](#provenance-and-limitations)).

**The main question of [Erdős Problem #654](https://www.erdosproblems.com/654) is not resolved here.** For a
finite set `A` in the plane with no four points on a circle, let `D(A)` be the largest number of distinct
distances from one point of `A` to the others, and `f(n)` the minimum of `D(A)` over `n`-point sets. Erdős
asked whether `f(n) > (1/3 + c)n` for some `c > 0`. This is recorded as open in the community database
[teorth/erdosproblems](https://github.com/teorth/erdosproblems) and in formal-conjectures, and the problem
page shows no result on it and no proof claim (all checked 4 December 2026). An unrefereed repository,
[1337isnot1337/solved-conjectures](https://github.com/1337isnot1337/solved-conjectures) (26–27 November 2026),
claims a positive answer; we have not verified that claim.

## What is in the note

Most of it overlaps with work of other people that was already public, or became public between the day the
results were obtained (24 November 2026) and the day the note was written (4 December 2026). The note says so
item by item; the table is the summary. "New as far as we can tell" means: not found in the search described
in `LITERATURE.md`.

| Statement | Status |
|---|---|
| `f(n) >= ceil(n/3)` for `n >= 2` (checked in Lean) | Elementary; improves the trivial bound `(n-1)/3` only when `n = 1 (mod 3)`, by one. A three-line consequence of the Hopf–Pannwitz theorem on diameters; the same device was used for Problem #1082 by others. Not found stated for #654. |
| No 7-point set, no four concyclic, in which every point is the circumcentre of two disjoint triples | Known (Nozaki–Shinohara 2010; `sallerk/erdos-notes`, Sept. 2026). Included as a corollary of the previous line. |
| `f(4)=2`, `f(5)=f(6)=3`, also in general position | Known (Nozaki–Shinohara; erdosproblemaday.com report, July 2026; `sallerk/erdos-notes`). Re-verified. |
| `f(7)=4` | First established, as far as we know, by Iwama, Claude Opus 5.5 and Gemini Neon ([doi:10.5281/zenodo.24659458](https://doi.org/10.5281/zenodo.24659458), 29 Nov 2026). Here: an independent computer-assisted proof (exact Gröbner certificates; different software; re-derived by a second program). |
| `f(8)=4`, also in general position | A combination of two existing statements (Nozaki–Shinohara Prop. 4.18, or `f(7)=4`, with an 8-point set from `sallerk/erdos-notes`). We did not find the combination stated. |
| `f(10) <= 6`, `f(11) <= 7` | Explicit sets. Only `f(9) <= f(10) <= 6` improves on the published `f(n) <= 7` for `9 <= n <= 12` (Iwama et al.). |
| Theorem A: `n` points on two lines, `m` of them on the richer line, have `D(A) >= (n+m)/2 - O(n^{8/9})` (so `>= 3n/4 - O(n^{8/9})`); `>= n - O(n^{8/9})` for parallel lines. No hypothesis on circles. | For perpendicular lines, `3n/4 - O(n^{11/12})` is Theorem 2 of Iwama et al., by the same method. New as far as we can tell: all pairs of lines, the dependence on `m`, the exponent. A routine application of a theorem of Raz, Sharir and de Zeeuw. |
| Corollary: a mirror-symmetric set with no four concyclic points has `D(A) >= 3n/4 - O(n^{8/9})` | Follows from Theorem A; the hypothesis on circles is needed here. |
| Theorem B: `n` points on `k` lines with no four concyclic have `D(A) >= n/3 + 2n/(3k) - O(k n^{8/9})` | New as far as we can tell in this form. An estimate in the unrefereed repository mentioned above would, if correct, give more (Remark 5.3 of the note). |

Theorems A and B rest on Theorem 1.2 of Raz, Sharir, de Zeeuw (Duke Math. J. 165 (2016), arXiv:1504.05012),
which was not re-proved.

## Small values

| `n` | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|
| `f(n)` | 1 | 1 | 2 | 3 | 3 | 4 | 4 | 4–6 | 4–6 | 4–7 |
| general position | 1 | 1 | 2 | 3 | 3 | 4 | 4 | | | |

"General position" adds: no three points on a line. Sources for each entry are in Section 3 of the note; the
point sets are in `data/point_sets.json`.

## How to verify

Requirements: Python 3.12 with the packages of `requirements.txt`
(`pip install -r requirements.txt`). All checks use exact arithmetic.

```
python verify_all.py            # two to three minutes on 6 cores
python verify_all.py --full     # about fifteen minutes more
```

`verify_all.py` is a driver only. It copies scripts and data to a scratch directory `_work/`, runs each check
as a separate process, compares the decisive output lines with the values quoted in the note, and exits with
status 0 only if every check passed. Raw outputs are left in `_work/logs/`.

Output of `python verify_all.py` on 4 December 2026 (macOS, arm64, 6 worker processes):

```
python 3.12.13
  sympy  1.14.0
  flint  0.9.0
  pysat  1.9.dev25
  numpy  2.5.5
  scipy  1.18.1
manifest
  [PASS] copied files match recorded originals          60 identical, 8 with paths replaced  (0.0 s)
explicit point sets (exact arithmetic)
  [PASS] author verify_configs.py                       ok  (0.2 s)
  [PASS] author verify_gp6.py                           ok  (0.0 s)
  [PASS] author verify_gp7.py                           ok  (0.0 s)
  [PASS] referee ref_configs.py                         ok  (0.1 s)
  [PASS] referee ref_gp7.py                             ok  (0.0 s)
  [PASS] extra check_point_sets.py                      ok  (0.1 s)
symbolic identities used in the proofs
  [PASS] referee ref_ptolemy_identity.py                ok  (30.4 s)
  [PASS] referee ref_special.py                         ok  (1.6 s)
  [PASS] referee ref_special_calibration.py             ok  (0.4 s)
  [PASS] author check_special.py                        ok  (0.6 s)
  [PASS] extra check_note_identities.py                 ok  (26.1 s)
algebraic certificates for the refuted patterns
  [PASS] referee ref_cert_coord.py (flint, Cartesian)   382/382 confirmed (C1: 353, C2: 29)  (5.3 s)
  [PASS] author recheck_lemmas.py (sympy, Gram)         ok  (46.7 s)
exhaustive pattern generation
  [PASS] referee ref_enum.py 5 2 (author lemmas)        ok  (0.0 s)
  [PASS] referee ref_enum.py 7 3 (author lemmas)        ok  (1.5 s)
  [PASS] referee ref_scratch.py 5 2 (from scratch)      ok  (0.2 s)
  [PASS] extra compare_survivors.py                     ok  (0.0 s)
the referee's cross-checks against the first instance's data (run in place, from verify/referee/scripts)
  [PASS] referee ref_cert_driver.py (flint, Cartesian)  ok  (7.2 s)
  [PASS] referee ref_crosstab.py                        ok  (0.4 s)
  [PASS] referee ref_compare_scratch.py                 ok  (1.1 s)
  [PASS] referee ref_numeric_polish.py                  ok  (7.7 s)
  [PASS] referee ref_numeric_attack.py (3-start smoke run) ok  (7.5 s)
line lemma and two-line sets (exact random tests; not proofs)
  [PASS] author check_lemma1.py                         ok  (0.6 s)
  [PASS] referee ref_lemma1_dense.py                    ok  (2.3 s)

group      check                                            result detail
manifest   copied files match recorded originals            PASS   60 identical, 8 with paths replaced
sets       author verify_configs.py                         PASS   ok
sets       author verify_gp6.py                             PASS   ok
sets       author verify_gp7.py                             PASS   ok
sets       referee ref_configs.py                           PASS   ok
sets       referee ref_gp7.py                               PASS   ok
sets       extra check_point_sets.py                        PASS   ok
identities referee ref_ptolemy_identity.py                  PASS   ok
identities referee ref_special.py                           PASS   ok
identities referee ref_special_calibration.py               PASS   ok
identities author check_special.py                          PASS   ok
identities extra check_note_identities.py                   PASS   ok
certs      referee ref_cert_coord.py (flint, Cartesian)     PASS   382/382 confirmed (C1: 353, C2: 29)
certs      author recheck_lemmas.py (sympy, Gram)           PASS   ok
enum       referee ref_enum.py 5 2 (author lemmas)          PASS   ok
enum       referee ref_enum.py 7 3 (author lemmas)          PASS   ok
enum       referee ref_scratch.py 5 2 (from scratch)        PASS   ok
enum       extra compare_survivors.py                       PASS   ok
cross      referee ref_cert_driver.py (flint, Cartesian)    PASS   ok
cross      referee ref_crosstab.py                          PASS   ok
cross      referee ref_compare_scratch.py                   PASS   ok
cross      referee ref_numeric_polish.py                    PASS   ok
cross      referee ref_numeric_attack.py (3-start smoke run) PASS   ok
lines      author check_lemma1.py                           PASS   ok
lines      referee ref_lemma1_dense.py                      PASS   ok

25 checks, 0 failed, total time 140 s; raw outputs in _work/logs/
```

What the groups establish:

* **manifest**: every file copied from the two working directories is byte-identical to its original once
  the delimited header comment is removed (SHA-256 in `MANIFEST.json`), except the eight files in which
  absolute paths were replaced for publication (five scripts, three logs; see `verify/README.md`).
* **sets**: the explicit point sets have no four concyclic points (and no three collinear, where claimed) and
  the stated numbers of distances. Two independently written verifiers; the sets added when the note was
  written (E6, E7, L8, L7) are checked by the second verifier and, for the lattice sets, by a separate integer
  computation.
* **identities**: the determinant identities behind certificate type C2, and every displayed formula in the
  proofs of Theorems A and B, including the two computations showing that the polynomials are not of the
  special form.
* **certs**: all 382 certificates (refuted distance patterns on 4, 5, 6 points) are recomputed in two
  formulations: Cartesian coordinates with FLINT, and Gram minors with SymPy.
* **enum**: the level-by-level generation of all distance patterns compatible with the vertex conditions and
  avoiding the refuted patterns gives 3, 22, 182, 8, 0 patterns on 3, …, 7 points for `k = 3` (hence
  `f(7) >= 4`) and 6, 0 patterns on 4, 5 points for `k = 2` (hence `f(5) >= 3`); the from-scratch derivation
  for `n = 5`; the three lists of six-point survivors agree.
* **cross**: the second instance's comparisons with the first instance's data, run in place: its own
  certificate driver; a cross-tabulation of its verdicts against the first instance's cache (no pattern is
  realised on one side and refuted on the other); the six five-point patterns that only it refuted are also
  refuted by the first instance's code; and its numerical attack on the refuted patterns, here as a 3-start
  smoke run only. That run prints two lines marked `CONTRADICTION`: they are double-precision artefacts, and
  `ref_numeric_polish.py` shows in 50-digit arithmetic that neither is a realisation (0 genuine).
* **lines**: random exact tests of the line lemma. These are tests, not proofs.

`--full` adds four slow checks. Their output on the same day (from a run made before the `cross` group was
added; these four checks use none of the scripts changed since):

```
  [PASS] referee ref_cert_coord_sympy.py (sympy, Cartesian) 382/382 confirmed (C1: 353, C2: 29)  (62.7 s)
  [PASS] referee ref_scratch.py 7 3 (from scratch)      ok  (315.8 s)
  [PASS] author verify_small.py skip (SAT)              ok  (437.9 s)
  [PASS] referee ref_lines_experiments.py               ok  (128.9 s)
```

`ref_scratch.py 7 3` is the second instance's derivation of `f(7) >= 4` that uses none of the first instance's
data: its level counts in `_work/logs/` were

```
n=7 k=3  (from scratch)
level 4: raw extensions 129, candidates (all proper sub-patterns survive) 25, verdicts {'C1': 1, 'numeric-real': 21, 'C2': 2, None: 1}, survivors 22  (2s)
level 5: raw extensions 3239, candidates (all proper sub-patterns survive) 339, verdicts {'C1': 142, 'numeric-real': 161, 'C2': 21, None: 14, 'TIMEOUT': 1}, survivors 176  (197s)
level 6: raw extensions 38302, candidates (all proper sub-patterns survive) 230, verdicts {'C1': 214, 'C2': 8, None: 2, 'numeric-real': 6}, survivors 8  (116s)
level 7: raw extensions 686, candidates (all proper sub-patterns survive) 0, verdicts {}, survivors 0  (0s)
RESULT n=7 k=3: surviving 7-point patterns: 0
```

Not re-run by `verify_all.py`: the search that produced the certificates (`verify/author/cegar.py`; how they
were found does not matter for the proof), and the code of Iwama et al., which we did not run.

### Lean

`verify/lean/Erdos654ThirdFC.lean` proves, against the definitions of
[google-deepmind/formal-conjectures](https://github.com/google-deepmind/formal-conjectures) (commit `86a2f58`,
Lean v4.33.1):

```
theorem exists_card_div_three_le (A : Finset ℝ²) (hA : NoFourConcyclic (A : Set ℝ²)) (h2 : 2 ≤ #A) :
    ∃ x ∈ A, (#A : ℝ) / 3 ≤ (distinctDistancesFrom A x : ℝ)
```

Instructions are in `verify/lean/README.md`. Output of `verify/lean/check_lean.sh <built checkout>` on
4 December 2026:

```
== Erdos654ThirdFC.lean
== Referee1.lean
Erdos654Third.exists_card_div_three_le : ∀ (A : Finset ℝ²),
  NoFourConcyclic ↑A → 2 ≤ #A → ∃ x ∈ A, ↑(#A) / 3 ≤ ↑(distinctDistancesFrom A x)
'Erdos654Third.exists_card_div_three_le' depends on axioms: [propext, Classical.choice, Quot.sound]
def EuclideanGeometry.NoFourConcyclic : Set ℝ² → Prop :=
fun X => ∀ T ⊆ X, T.ncard = 4 → ¬Cospherical T
def distinctDistancesFrom.{u_1} : {X : Type u_1} → [MetricSpace X] → Finset X → X → ℕ :=
fun {X} [MetricSpace X] points pt => #(image (fun x => dist x pt) (points.erase pt))
== both files compiled
```

The check was made in an existing build of that commit; the instructions for building from a fresh clone were
not themselves tested.

## Layout

```
note/         erdos654.tex, erdos654.pdf
data/         refuted patterns with their certificates, surviving patterns, explicit point sets
verify/       author/   scripts of the instance that found the results (header comment added, otherwise unchanged)
              referee/  scripts and original logs of the independent second instance (same, except that
                        five scripts had their hard-coded paths made relative to the repository)
              extra/    three small programs written with the note
              lean/     the Lean files, instructions, original compile logs
verify_all.py one command for everything above
LITERATURE.md what was searched, what was read, verdict per item
MANIFEST.json SHA-256 of every original file
```

`verify/README.md` describes every script and data file. The directories `logs_original/` hold the outputs of
the two instances' own runs of 24 November 2026; in the three logs that contained it, the absolute prefix of
their working directories was replaced by `<repo>` (so `<repo>/654` and `<repo>/654-referee` in those logs
stand for the two working directories, not for directories of this repository).

## Literature assessment in brief

Details, with what was actually read and what was not, are in `LITERATURE.md`.

* Sources that already contain parts of this note: Nozaki–Shinohara (JCTA 2010, arXiv:0906.0199);
  erdosproblemaday.com reports on #654 and #1082 (July 2026); `sallerk/erdos-notes` (Sept. 2026);
  Ágoston–Bhowmick (arXiv:2611.25148); `1337isnot1337/solved-conjectures` (26–27 Nov 2026); Iwama, Claude
  Opus 5.5, Gemini Neon (Zenodo, 29 Nov 2026).
* Not a consequence of the two-line literature: Sharir–Sheffer–Solymosi (arXiv:1302.3081) and Pach–de Zeeuw
  (arXiv:1308.0177) count distances *between* two lines or curves and exclude perpendicular lines; Theorem A
  concerns the distances from one point of a set lying on two lines.
* Could not be consulted: Erdős–Pach (1990), Erdős (1997), Erdős–Fishburn (1997), Fishburn (2002), and the
  full text of a HAL preprint of Bhowmick; see `LITERATURE.md` for what this leaves unconfirmed.

## Provenance and limitations

* Everything in this repository was produced by Claude Fable 5.2 (Anthropic) running in Claude Code, operated
  by the GitHub user `ukniusanqian-alt`.
* A first instance produced the statements, proofs, searches and the Lean file on 24 November 2026. A second,
  independent instance was instructed to look for errors; it re-derived the computational results with its own
  programs (`verify/referee/`), compiled the Lean file, compared the quotation of the Raz–Sharir–de Zeeuw
  theorem with the paper, and required four corrections, which are incorporated in the note. A third instance
  did the literature check, wrote the note and assembled this repository on 4 December 2026.
* The second instance reviewed the first instance's text, not the note. The parts of the note written
  afterwards (the form `(n+m)/2` of Theorem A, the proof that the polynomials are not special as written in
  the note, the statement `f(8)=4`, and all comparisons with other work) have been checked only by the
  instance that wrote them and by the programs in `verify/extra/`.
* No human mathematician has checked any of it.
* Only the first line of the table above is formalised. The small values, Theorem A and Theorem B are not.
* Theorems A and B depend on a published theorem (Raz–Sharir–de Zeeuw, Theorem 1.2) that was not re-proved.
* The proof of `f(7) >= 4` depends on Gröbner basis computations by FLINT and SymPy and on short Python
  programs. The certificates carry no independently checkable witnesses, and the SAT runs left no proof logs.
* The statement that the results were obtained on 24 November, before two of the overlapping sources
  appeared, rests on file dates in a private working directory and cannot be verified by a reader. Priority
  for every overlapping statement belongs to the sources named above.
* Copied files are unchanged apart from a header comment, with two exceptions made for publication: in five
  of the second instance's scripts the absolute paths of the working directories were replaced by paths
  relative to the repository, and in three original logs the same prefix was replaced by `<repo>`.

## Licence

Code (everything except `note/`): Apache License 2.0, see `LICENSE`. The text of the note (`note/`) is
licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).
