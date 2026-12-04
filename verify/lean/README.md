# Lean check of Observation 2.1 (`f(n) >= ceil(n/3)`)

Files

* `Erdos654ThirdFC.lean` (first instance): the theorem
  `Erdos654Third.exists_card_div_three_le (A : Finset ℝ²) (hA : NoFourConcyclic (A : Set ℝ²)) (h2 : 2 ≤ #A) :
  ∃ x ∈ A, (#A : ℝ) / 3 ≤ (distinctDistancesFrom A x : ℝ)`.
  It imports `FormalConjecturesUtil`, so `NoFourConcyclic`, `distinctDistancesFrom` and `ℝ²` are the
  definitions of google-deepmind/formal-conjectures, the ones used in
  `FormalConjectures/ErdosProblems/654.lean`. The file defines nothing of its own.
* `Referee1.lean` (second instance): the same file followed by `#print axioms`, `#print` of the two
  definitions, and three `example`s with fully qualified names: the statement again, the form
  `⌈#A / 3⌉₊ ≤ distinctDistancesFrom A x`, and the case `#A = 7` (some point sees at least 3 distances).
* `logs_original/`: the second instance's compile logs of 24 November 2026 (in one of them the absolute
  prefix of its working directory was replaced by `<repo>`).
* `check_lean.sh`: the two commands below.

How to compile

```
git clone https://github.com/google-deepmind/formal-conjectures
cd formal-conjectures
git checkout 86a2f58a4d7a3a0637d15d5b2ce627592b54b956     # Lean v4.33.1, Mathlib as pinned in lake-manifest.json
lake exe cache get                                        # Mathlib binaries
lake build FormalConjecturesUtil
/path/to/this/repository/verify/lean/check_lean.sh .
```

Expected: both commands exit with status 0; the first prints nothing; the second prints the statement of the
theorem, then

```
'Erdos654Third.exists_card_div_three_le' depends on axioms: [propext, Classical.choice, Quot.sound]
```

and the two definitions. This is what was obtained on 4 December 2026 with the files of this directory (the
copies with the header comment) in a build of that commit; see the main README for the output.

Not formalised: everything else in the note.
