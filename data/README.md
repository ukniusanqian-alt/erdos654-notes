# Data

* `cegar_n6_k3.json` (first instance): the 382 refuted distance patterns used for `f(7) >= 4`, field `lemmas`,
  each as `[m, pattern, type, info]`. `pattern` gives the class of each pair of points in the order
  `(0,1), (0,2), …, (0,m-1), (1,2), …`; `type` is `C1` or `C2`; for `C2`, `info` names the quadruple that is
  forced to be concyclic and the triple that is never collinear (Definition 3.5 of the note). Field
  `unrefuted_full` lists the eight six-point patterns that were not refuted, with a floating-point realisation
  when the search found one (these realisations are not used in any proof).
* `cegar_n5_k2.json` (first instance): the same for `f(5) >= 3`: ten refuted patterns, no survivor.
* `cegar_cache.json` (first instance): its shared cache of verdicts, as it stood on 24 November 2026. Read
  only by the referee's comparison scripts `ref_crosstab.py` and `ref_compare_scratch.py`. It is not a
  complete record (parts were overwritten by concurrent runs) and no proof depends on it.
* `point_sets.json` (third instance): every explicit point set of the note, in exact coordinates in a real
  quadratic field, with the claimed value of `D` and whether the set is in general position.
* `referee/` (second instance), outputs of its runs of 24 November 2026:
  `ref_enum_n5_k2.json`, `ref_enum_n7_k3.json`: all levels of the pattern generation with the first
  instance's refuted patterns; `ref_scratch_n5_k2.json`, `ref_scratch_n7_k3_prescreen.json`: every candidate
  pattern of the from-scratch derivation with its verdict (`C1`, `C2`, `numeric-real`, `null` = not refuted,
  `TIMEOUT` = not refuted); `ref_cert_coord_results.json`, `ref_cert_coord_sympy_all.json`,
  `ref_cert_coord_sympy_sample.json`: one line per certificate recomputed in Cartesian coordinates.

A certificate here is a pattern together with its type (and, for `C2`, two index sets). It is checked by
recomputing a Gröbner basis; no cofactors are stored. `python verify_all.py` recomputes all of them.
