# Literature and novelty assessment

Search carried out on 2026-11-24 and 2026-12-04 by the instance that wrote the note. For each source the
bracket says how far it was read:
**[read]** the source itself; **[abstract]** abstract or review only; **[not seen]** could not be obtained.

The short version: between the day the results were produced (24 November) and the day this was written
(4 December), most of them were overtaken, in whole or in part, by work of other people, and some had been
public since July or September. The note presents them accordingly.

## Verdict per item

| Item | Verdict | Decisive reference |
|---|---|---|
| 1. `f(n) >= ceil(n/3)` for `n >= 2` | Follows in three lines from the Hopf–Pannwitz theorem (a planar diameter graph on `s` points has at most `s` edges). Improves the trivial bound only for `n = 1 (mod 3)`. The same device was already used for the neighbouring Problem #1082. Not found stated for #654. | Hopf–Pannwitz 1934; erdosproblemaday.com/report/1082 (July 2026); Ágoston–Bhowmick, arXiv:2611.25148 |
| 2a. `f(4)=2`, `f(5)=f(6)=3`, same for general position | Already stated elsewhere. Ours is a re-verification. | Nozaki–Shinohara 2010, Prop. 4.16; erdosproblemaday.com/report/654 (July 2026); github.com/sallerk/erdos-notes p654 (Sept. 2026) |
| 2b. `f(7)=4` | Already stated: first made public by Iwama / Claude Opus 5.5 / Gemini Neon on 29 November 2026, computer-assisted (Singular). Ours is an independent computer-assisted proof with different software. | Zenodo doi:10.5281/zenodo.24659458 |
| 2c. upper bounds `f(8)<=5`, `f(9)<=6`, `f(10)<=6`, `f(11)<=7` | `f(8)<=5` is superseded: `f(8)=4`, by an 8-point set in sallerk's repository together with Nozaki–Shinohara Prop. 4.18 (or with `f(7)=4`). We did not find `f(8)=4` stated anywhere; it is a combination of two existing statements. `f(11)<=7` follows from Iwama's `f(12)<=7`. `f(9)<=f(10)<=6` improves Iwama's `f(n)<=7` for `9<=n<=12` by one. | sallerk p654; Nozaki–Shinohara Prop. 4.18; Iwama, Corollary to Thm 1 |
| 3a. Theorem A (two lines, `3n/4 - O(n^{8/9})`) | For perpendicular lines already stated, with error `O(n^{11/12})`, by the same method (Iwama Thm 2). New as far as I can tell: arbitrary pairs of lines (any angle; parallel lines give `n - O(n^{8/9})`), the form `(n+m)/2`, the exponent 8/9. It is a routine application of Raz–Sharir–de Zeeuw. It is not a corollary of Sharir–Sheffer–Solymosi, which counts distances between the two lines and excludes the perpendicular case. | Iwama Thm 2; Raz–Sharir–de Zeeuw Thm 1.2 |
| 3b. Theorem B (`k` lines, `n/3 + 2n/(3k) - O(k n^{8/9})`) | New as far as I can tell in this quantitative form. Its qualitative consequence (a positive answer to the Erdős question for sets on boundedly many lines) is implied by Appendix A of an unrefereed claimed proof (27 November 2026), which gives `(1/3 + alpha^2/6)n` on average for any set with `alpha n` collinear points; combined with our line lemma that appendix would even give more than Theorem B. | github.com/1337isnot1337/solved-conjectures, `ARBITRARY-COLLINEARITIES.md`, Appendix A |
| 4. no "perfect" 7-point set | Already stated, with the same parity proof including the `K_4` step. Also a direct consequence of Nozaki–Shinohara (no planar set of more than 5 points has every point seeing at most 2 distances). | sallerk p654 (Sept. 2026); Nozaki–Shinohara 2010, Prop. 4.16 |
| Main question (ii), `f(n) > (1/3+c)n` | Recorded as open in the community database teorth/erdosproblems (`status: open`, last update 2025-08-31) and in formal-conjectures (`category research open`); the page erdosproblems.com/654 itself shows no status label, no result on (ii) and no proof claim (last edited 1 Feb 2026, checked 4 Dec 2026; 2 forum comments). **A positive answer is claimed** in an unrefereed repository (26–27 November 2026). Not verified by us. | github.com/1337isnot1337/solved-conjectures, `results/erdos-general-position-pinned-distances/` |

## Sources, in the order of their relevance

### Work on Problem #654 itself

* **[read]** erdosproblems.com/654 and its forum thread, fetched 2026-11-24 and again 2026-12-04: unchanged.
  Page "last edited 01 February 2026"; trivial bound `(n-1)/3`; Aletheia's `3n/4`; two comments (a remark
  on higher dimensions, 11 Sep 2026; a source check by `sallerk`, 4 Sep 2026); no proof claims. The
  AI-contributions wiki of teorth/erdosproblems lists only Aletheia's entry for #654.
* **[read]** T. Feng et al., arXiv:2601.22401v3, §3.1: for `m >= 10`, `n = 4m` points `(0, ±3^k)`, `(±2^j, 0)`,
  no four concyclic, every point sees at most `3m-1` distances. Its 41 citing papers listed by Semantic
  Scholar (4 Dec 2026) are about AI systems or other problems; none concerns #654.
* **[read: note.md in full, README]** S. Iwama (coordinator), Claude Opus 5.5, Gemini Neon,
  *Erdős Problem #654: pinned-distance bounds without four concyclic points, and f(7)=4*,
  github.com/ai-math-notes/erdos-654, Zenodo doi:10.5281/zenodo.24659458; v1.0 29 Nov 2026, v1.1 3 Dec 2026;
  not peer reviewed. Theorem 1: `f(4m) <= 3m-2` for `m >= 3` (Lean-checked). Theorem 2: `n` points on two
  perpendicular lines have a point with `>= (3/4 - O(n^{-1/12}))n` distances, no circle hypothesis; proof by
  the largest points on the richer axis and Raz–Sharir–de Zeeuw Thm 1.1. Proposition 3: `f(12)<=7`,
  `f(15)<=9`, `f(16)<=10`. Proposition 4: `f(7)=4`, exact Gröbner bases in Singular. Conjecture 1: sets on
  O(1) lines have a point with `(3/4-o(1))n` distances. States `4 <= f(8) <= 5` and lists `f(8)` as open.
  I did not run their code.
* **[read: README, PROOF.md step by step, Appendix A of ARBITRARY-COLLINEARITIES.md]**
  github.com/1337isnot1337/solved-conjectures, `results/erdos-general-position-pinned-distances/`
  (first commits 26 and 27 Nov 2026; read at commit f4dc8be and at the head of 4 Dec 2026). Claims
  `sum_x d(x) > (1/3+eta) n^2` for large sets with no three collinear (`PROOF.md`, about four pages) and for
  large sets with no four concyclic (`ARBITRARY-COLLINEARITIES.md`, about 60 kB). The second claim would
  settle question (ii). The README says "Neither proof has Lean verification or external refereeing."
  My reading: I went through `PROOF.md` once, step by step, and found no gap (near-extremal configurations
  give a random quadruple with pairwise nearly independent coordinates; a second-moment inequality after the
  paraboloid lift forces the limiting support into the critical set of a quartic; the finite case is killed
  by the middle-neighbour lemma for diameters). I also went through the counting in Appendix A of the second
  file once and found no gap. I did not read the rest of the second file. None of this is a verification.
* **[read: NOTE.md in full]** github.com/sallerk/erdos-notes, directory `p654` (commits 2–7 Sept 2026;
  AI-assisted). Table for both hypotheses: `f = 1, 2, 3, 3` for `n = 3..6`; `f(7)` and `f(8)` in `[3,4]`;
  an 8-point general-position set in the triangular lattice with maximal pinned count 4 (I verified it in
  exact integer arithmetic; it is the set L8 of the note); the parity argument for "7 points cannot all see
  at most 2 distances", with the `K_4` step.
* **[read]** erdosproblemaday.com/report/654 (AI working report dated 28 July 2026): `f(2)=f(3)=1`, `f(4)=2`,
  `f(5)=f(6)=3`, `3 <= f(7) <= 4`, `4 <= f(8) <= 5`; lower bounds from Nozaki–Shinohara Prop. 4.16 and 4.18;
  six points `(±1,0),(±3,0),(0,±sqrt7)`, seven with the origin.
* **[read: README]** AItoBit/erdos-654-lean (Oct 2026): Lean version of the two-axis counterexample and of
  the trivial bound; its README claims no new mathematics. **[repository description only]**
  veljjanoski/erdos654-palomar (Nov 2026), vibemathing/problem-um-ep-654-... (Sept 2026): not read.

### Problem sources

* **[read]** P. Erdős, *Some combinatorial and metric problems in geometry* (Siófok 1985), 1987, p. 168
  (scan at users.renyi.hu/~p_erdos/1987-27.pdf): general position; "Trivially, d(x_i) >= (n-1)/3"; (3)
  `max d(x_i) > (1+c)n/3`; (4) is there a set with `D(n) < (1-c)n`; "Perhaps (3) remains true if we only
  assume that no four of our points are on a circle or even if no circle whose center is one of the x_i's
  goes through more than three of the other x_i's."
* **[read]** P. Erdős, *Some old and new problems in combinatorial geometry*, 1988, p. 35: the variant with at
  most two points on a centred circle.
* **[not seen]** P. Erdős, J. Pach, Combinatorica 10 (1990) 261–269; P. Erdős, Math. Japon. 46 (1997)
  527–537. Attributions to them in the note follow the problem page.

### Background results

* **[read]** H. Nozaki, M. Shinohara, *On a generalization of distance sets*, JCTA 117 (2010) 810–826,
  arXiv:0906.0199. Prop. 4.16 (case d=2): a five-point planar set in which every point sees at most two
  distances is the regular pentagon. Prop. 4.18: every eight-point planar set has `sum_P |A_X(P)| >= 24`,
  with equality only for Harborth's configuration; (i), (ii) are quoted there from Erdős–Fishburn and
  Fishburn.
* **[abstract: zbMATH reviews]** P. Erdős, P. Fishburn, Discrete Math. 175 (1997) 97–132; P. Fishburn,
  Discrete Math. 252 (2002) 103–122. Distance-count vectors of arbitrary planar sets, minimum of the sum;
  uniqueness of `H_8`. ScienceDirect refused automated access, so I could not check whether these papers
  contain a classification of 7-point sets with all counts at most 3 from which `f(7) >= 4` could be read off.
* **[read]** P. Ágoston, K. Bhowmick, arXiv:2611.25148 (18 Nov 2026): no three collinear implies at least
  `floor(n/3)+1` distances in total; diameters treated separately.
* **[read]** erdosproblemaday.com/report/1082 (28 July 2026): `ceil(n/3)` for the total number of distances
  of sets with no three collinear, by the diameter graph; states that this does not improve the pinned bound
  in that setting.
* **[abstract, via OpenAlex; HAL unreachable on 4 Dec]** K. Bhowmick, HAL hal-05864246 (14 Nov 2026): more
  than `(1/3 + 1/4400)n` distances in total for sets with no three collinear. A different quantity.
* **[read: statement and introduction]** O. Raz, M. Sharir, F. de Zeeuw, Duke Math. J. 165 (2016),
  arXiv:1504.05012, Theorems 1.1–1.3.
* **[abstract]** M. Sharir, A. Sheffer, J. Solymosi, *Distinct distances on two lines*, JCTA 120 (2013),
  arXiv:1302.3081; J. Pach, F. de Zeeuw, arXiv:1308.0177; A. Bruner, M. Sharir, arXiv:1612.04940;
  M. Sharir, J. Solymosi, arXiv:1308.0814; S. Das, A. Sheffer, arXiv:2504.04594; M. Makhul,
  arXiv:2607.03366. All concern the number of distances between two sets (or from three fixed points), not
  the pinned count inside a set on two lines.
* **[abstract]** G. Nivasch, J. Pach, R. Pinchasi, S. Zerbib, arXiv:1207.1266 (convex position).
* **[not re-read]** J. Pach, G. Tardos, *Isosceles triangles determined by a planar point set*, Graphs
  Combin. 18 (2002) 769–779. Bounds the number of isosceles triangles in arbitrary planar sets; under the
  hypothesis of #654 that number is trivially at most `n(n-1)`, so the paper has no bearing on items 1–4.
* **[abstract]** Y. Wang, arXiv:2611.03688 (crescent configurations, exact computation): related method,
  different problem.

### Searches that found nothing relevant

arXiv API (titles and abstracts: "distinct distances" with "two lines", "collinear", "four on a circle",
"concyclic", "pinned distances", "isosceles triangles", "locally k-distance"; listings up to 4 Dec 2026);
GitHub repository search ("erdos 654", "concyclic distinct distances"); Zenodo records as indexed by
OpenAlex. OEIS was not searched.

## What remains unconfirmed

1. Whether question (ii) is still open: it depends on the unverified claim above.
2. Whether Erdős–Fishburn 1997 or Fishburn 2002 already contain enough to deduce `f(7) >= 4`.
3. The content of Erdős–Pach 1990, Erdős 1997 and of Bhowmick's preprint beyond its abstract.
4. That no other unrefereed repository or forum post contains Theorem A for non-perpendicular lines or
   Theorem B; the search above is what was done, and it is not exhaustive.
