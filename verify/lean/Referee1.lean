-- >>> 654-pub header (added when the file was copied into this repository; nothing else changed)
-- Origin : written by the independent referee instance of Claude Fable 5.2 on 2026-11-24.
-- Source : 654-referee/lean/Referee1.lean   (working directory of that instance)
-- SHA-256 of the original file: fed8ff9b9b549751e4767f8f7ea40b0da0cc461cfe111dfffe4b4636d8437a7f
-- Licence: Apache-2.0 (see LICENSE).  Author file plus the referee's additional checks at the end.
-- <<< 654-pub header
import FormalConjecturesUtil

/-!
# Erdős Problem 654: the trivial bound `(n-1)/3` is never attained

Checked against the definitions of google-deepmind/formal-conjectures
(`NoFourConcyclic`, `distinctDistancesFrom` from `FormalConjecturesForMathlib/Geometry`), i.e. the
same definitions as in `FormalConjectures/ErdosProblems/654.lean`.

For a finite set `A ⊂ ℝ²` with no four points on a circle and `|A| ≥ 2`, some point of `A` has at
least `|A|/3` distinct distances to the other points (compare `erdos_654.variants.trivial_bound`,
which gives `(|A|-1)/3` for every point).  In particular `f(n) ≥ ⌈n/3⌉`.
-/

open Finset EuclideanGeometry
open scoped Classical

noncomputable section

namespace Erdos654Third

lemma sq_dist (P Q : ℝ²) : dist P Q ^ 2 = (P 0 - Q 0) ^ 2 + (P 1 - Q 1) ^ 2 := by
  rw [EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.sq_sqrt (by positivity)]
  simp [Real.dist_eq, sq_abs]

/-- Core planar lemma, in coordinates relative to `x = 0`.  `p, q, m` have norm `Δ`, the inner product
`⟨p,q⟩` is the smallest of the three inner products and is `≥ Δ²/2`; then a point `z` within distance
`Δ` of `p` and `q` and at distance exactly `Δ` from `m` is the origin. -/
lemma core {Δ p0 p1 q0 q1 m0 m1 z0 z1 : ℝ} (hΔ : 0 < Δ)
    (hp : p0 ^ 2 + p1 ^ 2 = Δ ^ 2) (hq : q0 ^ 2 + q1 ^ 2 = Δ ^ 2) (hm : m0 ^ 2 + m1 ^ 2 = Δ ^ 2)
    (hg : Δ ^ 2 / 2 ≤ p0 * q0 + p1 * q1)
    (h1 : p0 * q0 + p1 * q1 ≤ m0 * p0 + m1 * p1) (h2 : p0 * q0 + p1 * q1 ≤ m0 * q0 + m1 * q1)
    (hmp : ¬(m0 = p0 ∧ m1 = p1)) (hmq : ¬(m0 = q0 ∧ m1 = q1))
    (hzp : (z0 - p0) ^ 2 + (z1 - p1) ^ 2 ≤ Δ ^ 2) (hzq : (z0 - q0) ^ 2 + (z1 - q1) ^ 2 ≤ Δ ^ 2)
    (hzm : (z0 - m0) ^ 2 + (z1 - m1) ^ 2 = Δ ^ 2) : z0 = 0 ∧ z1 = 0 := by
  have hΔ2 : 0 < Δ ^ 2 := by positivity
  -- strict Cauchy–Schwarz for (m,p) and (m,q)
  have hposp : 0 < (m0 - p0) ^ 2 + (m1 - p1) ^ 2 := by
    rcases eq_or_ne m0 p0 with h | h
    · have h' : m1 - p1 ≠ 0 := sub_ne_zero.2 (fun h' => hmp ⟨h, h'⟩)
      have : 0 < (m1 - p1) ^ 2 := by positivity
      linarith [sq_nonneg (m0 - p0)]
    · have h' : m0 - p0 ≠ 0 := sub_ne_zero.2 h
      have : 0 < (m0 - p0) ^ 2 := by positivity
      linarith [sq_nonneg (m1 - p1)]
  have hposq : 0 < (m0 - q0) ^ 2 + (m1 - q1) ^ 2 := by
    rcases eq_or_ne m0 q0 with h | h
    · have h' : m1 - q1 ≠ 0 := sub_ne_zero.2 (fun h' => hmq ⟨h, h'⟩)
      have : 0 < (m1 - q1) ^ 2 := by positivity
      linarith [sq_nonneg (m0 - q0)]
    · have h' : m0 - q0 ≠ 0 := sub_ne_zero.2 h
      have : 0 < (m0 - q0) ^ 2 := by positivity
      linarith [sq_nonneg (m1 - q1)]
  have hapl : m0 * p0 + m1 * p1 < Δ ^ 2 := by linarith
  have haql : m0 * q0 + m1 * q1 < Δ ^ 2 := by linarith
  -- the Gram determinant of three planar vectors vanishes
  have key : (p0 ^ 2 + p1 ^ 2) * (q0 ^ 2 + q1 ^ 2) * (m0 ^ 2 + m1 ^ 2)
      + 2 * (p0 * q0 + p1 * q1) * (m0 * p0 + m1 * p1) * (m0 * q0 + m1 * q1)
      - (m0 ^ 2 + m1 ^ 2) * (p0 * q0 + p1 * q1) ^ 2 - (q0 ^ 2 + q1 ^ 2) * (m0 * p0 + m1 * p1) ^ 2
      - (p0 ^ 2 + p1 ^ 2) * (m0 * q0 + m1 * q1) ^ 2 = 0 := by ring
  -- ⟨z,m⟩ through ⟨z,p⟩, ⟨z,q⟩ (Cramer's rule, multiplied out)
  have hzmid : ((p0 ^ 2 + p1 ^ 2) * (q0 ^ 2 + q1 ^ 2) - (p0 * q0 + p1 * q1) ^ 2) * (z0 * m0 + z1 * m1)
      = ((m0 * p0 + m1 * p1) * (q0 ^ 2 + q1 ^ 2) - (m0 * q0 + m1 * q1) * (p0 * q0 + p1 * q1))
          * (z0 * p0 + z1 * p1)
      + ((m0 * q0 + m1 * q1) * (p0 ^ 2 + p1 ^ 2) - (m0 * p0 + m1 * p1) * (p0 * q0 + p1 * q1))
          * (z0 * q0 + z1 * q1) := by
    ring
  have hZp : z0 ^ 2 + z1 ^ 2 ≤ 2 * (z0 * p0 + z1 * p1) := by linarith
  have hZq : z0 ^ 2 + z1 ^ 2 ≤ 2 * (z0 * q0 + z1 * q1) := by linarith
  have hZm : z0 ^ 2 + z1 ^ 2 = 2 * (z0 * m0 + z1 * m1) := by linarith
  rw [hp, hq, hm] at key
  rw [hp, hq] at hzmid
  -- now forget the coordinates of p, q, m
  generalize p0 * q0 + p1 * q1 = g at *
  generalize m0 * p0 + m1 * p1 = ap at *
  generalize m0 * q0 + m1 * q1 = aq at *
  generalize z0 * p0 + z1 * p1 = zp at *
  generalize z0 * q0 + z1 * q1 = zq at *
  generalize z0 * m0 + z1 * m1 = zm at *
  have hg0 : 0 < g := by linarith
  have hgl : g < Δ ^ 2 := lt_of_le_of_lt h1 hapl
  have hGram : Δ ^ 6 + 2 * g * ap * aq - Δ ^ 2 * (g ^ 2 + ap ^ 2 + aq ^ 2) = 0 := by
    linear_combination key
  have hLD : 0 < ap * Δ ^ 2 - aq * g := by
    have e1 := mul_le_mul_of_nonneg_right h1 hΔ2.le
    have e2 := mul_lt_mul_of_pos_right haql hg0
    linarith
  have hMD : 0 < aq * Δ ^ 2 - ap * g := by
    have e1 := mul_le_mul_of_nonneg_right h2 hΔ2.le
    have e2 := mul_lt_mul_of_pos_right hapl hg0
    linarith
  have hD4 : 0 < Δ ^ 4 - g ^ 2 := by
    have := mul_pos (sub_pos.2 hgl) (by linarith : (0 : ℝ) < Δ ^ 2 + g)
    linarith
  have hprod : (Δ ^ 4 - g ^ 2) * (ap * aq - g * Δ ^ 2)
      = (ap * Δ ^ 2 - aq * g) * (aq * Δ ^ 2 - ap * g) := by
    linear_combination (-g) * hGram
  have hP : g * Δ ^ 2 < ap * aq := by
    have h := mul_pos hLD hMD
    rw [← hprod] at h
    have := (mul_pos_iff_of_pos_left hD4).1 h
    linarith
  have hs : Δ ^ 2 + g < ap + aq := by
    by_contra hcon
    rw [not_lt] at hcon
    have hs0 : 0 ≤ ap + aq := by linarith
    have hsq : (ap + aq) ^ 2 ≤ (Δ ^ 2 + g) ^ 2 := by
      have := mul_self_le_mul_self hs0 hcon
      linarith
    have e1 : Δ ^ 2 * (ap + aq) ^ 2 = Δ ^ 6 - Δ ^ 2 * g ^ 2 + 2 * (ap * aq) * (g + Δ ^ 2) := by
      linear_combination (-1 : ℝ) * hGram
    have e2 := mul_lt_mul_of_pos_right hP (by linarith : (0 : ℝ) < g + Δ ^ 2)
    have e3 := mul_le_mul_of_nonneg_left hsq hΔ2.le
    have e4 : Δ ^ 2 * (Δ ^ 2 + g) ^ 2 = Δ ^ 6 - Δ ^ 2 * g ^ 2 + 2 * (g * Δ ^ 2) * (g + Δ ^ 2) := by ring
    linarith
  have hS : 0 < (ap * Δ ^ 2 - aq * g) + (aq * Δ ^ 2 - ap * g) - (Δ ^ 4 - g ^ 2) := by
    have e : (ap * Δ ^ 2 - aq * g) + (aq * Δ ^ 2 - ap * g) - (Δ ^ 4 - g ^ 2)
        = (Δ ^ 2 - g) * (ap + aq - Δ ^ 2 - g) := by ring
    rw [e]
    exact mul_pos (by linarith) (by linarith)
  have hZ : z0 ^ 2 + z1 ^ 2 ≤ 0 := by
    have h3 : (Δ ^ 4 - g ^ 2) * (z0 ^ 2 + z1 ^ 2)
        = 2 * ((ap * Δ ^ 2 - aq * g) * zp) + 2 * ((aq * Δ ^ 2 - ap * g) * zq) := by
      rw [hZm]; linear_combination 2 * hzmid
    have h4 := mul_le_mul_of_nonneg_left hZp hLD.le
    have h5 := mul_le_mul_of_nonneg_left hZq hMD.le
    by_contra hcon
    rw [not_le] at hcon
    have h7 := mul_pos hS hcon
    linarith
  have hz0 : z0 ^ 2 = 0 := le_antisymm (by linarith [sq_nonneg z1]) (sq_nonneg z0)
  have hz1 : z1 ^ 2 = 0 := le_antisymm (by linarith [sq_nonneg z0]) (sq_nonneg z1)
  exact ⟨by simpa using hz0, by simpa using hz1⟩

/-- Version of `core` for points of `ℝ²` and an arbitrary centre `x`. -/
lemma middle_aux {x p q m z : ℝ²} {Δ : ℝ} (hΔ : 0 < Δ)
    (hp : dist p x = Δ) (hq : dist q x = Δ) (hm : dist m x = Δ)
    (hpq : dist p q ≤ Δ)
    (h1 : (p 0 - x 0) * (q 0 - x 0) + (p 1 - x 1) * (q 1 - x 1)
        ≤ (m 0 - x 0) * (p 0 - x 0) + (m 1 - x 1) * (p 1 - x 1))
    (h2 : (p 0 - x 0) * (q 0 - x 0) + (p 1 - x 1) * (q 1 - x 1)
        ≤ (m 0 - x 0) * (q 0 - x 0) + (m 1 - x 1) * (q 1 - x 1))
    (hmp : m ≠ p) (hmq : m ≠ q)
    (hzp : dist z p ≤ Δ) (hzq : dist z q ≤ Δ) (hzm : dist z m = Δ) : z = x := by
  have sp := sq_dist p x; rw [hp] at sp
  have sq := sq_dist q x; rw [hq] at sq
  have sm := sq_dist m x; rw [hm] at sm
  have spq : dist p q ^ 2 ≤ Δ ^ 2 := by
    have := mul_self_le_mul_self dist_nonneg hpq
    nlinarith
  rw [sq_dist] at spq
  have szp : dist z p ^ 2 ≤ Δ ^ 2 := by
    have := mul_self_le_mul_self dist_nonneg hzp
    nlinarith
  rw [sq_dist] at szp
  have szq : dist z q ^ 2 ≤ Δ ^ 2 := by
    have := mul_self_le_mul_self dist_nonneg hzq
    nlinarith
  rw [sq_dist] at szq
  have szm := sq_dist z m; rw [hzm] at szm
  have coord : ∀ u v : ℝ², u 0 = v 0 → u 1 = v 1 → u = v := by
    intro u v e0 e1
    ext i
    fin_cases i
    · exact e0
    · exact e1
  have hmp' : ¬(m 0 - x 0 = p 0 - x 0 ∧ m 1 - x 1 = p 1 - x 1) := by
    rintro ⟨e0, e1⟩
    exact hmp (coord m p (by linarith) (by linarith))
  have hmq' : ¬(m 0 - x 0 = q 0 - x 0 ∧ m 1 - x 1 = q 1 - x 1) := by
    rintro ⟨e0, e1⟩
    exact hmq (coord m q (by linarith) (by linarith))
  have hc := core (Δ := Δ) (p0 := p 0 - x 0) (p1 := p 1 - x 1) (q0 := q 0 - x 0) (q1 := q 1 - x 1)
    (m0 := m 0 - x 0) (m1 := m 1 - x 1) (z0 := z 0 - x 0) (z1 := z 1 - x 1) hΔ
    (by linarith) (by linarith) (by linarith) (by linarith) h1 h2 hmp' hmq'
    (by linarith) (by linarith) (by linarith)
  exact coord z x (by linarith [hc.1]) (by linarith [hc.2])

/-- Among three distinct points `a, b, c` at distance `Δ` from `x` and pairwise at distance `≤ Δ`,
one (the "middle" one) has the property that `x` is the only point at distance `Δ` from it among the
points within distance `Δ` of `a`, `b` and `c`. -/
lemma exists_middle {x a b c : ℝ²} {Δ : ℝ} (hΔ : 0 < Δ)
    (ha : dist a x = Δ) (hb : dist b x = Δ) (hc : dist c x = Δ)
    (hab : a ≠ b) (hac : a ≠ c) (hbc : b ≠ c)
    (dab : dist a b ≤ Δ) (dac : dist a c ≤ Δ) (dbc : dist b c ≤ Δ) :
    ∃ m, (m = a ∨ m = b ∨ m = c) ∧
      ∀ z : ℝ², dist z a ≤ Δ → dist z b ≤ Δ → dist z c ≤ Δ → dist z m = Δ → z = x := by
  set gab := (a 0 - x 0) * (b 0 - x 0) + (a 1 - x 1) * (b 1 - x 1) with hgab
  set gac := (a 0 - x 0) * (c 0 - x 0) + (a 1 - x 1) * (c 1 - x 1) with hgac
  set gbc := (b 0 - x 0) * (c 0 - x 0) + (b 1 - x 1) * (c 1 - x 1) with hgbc
  rcases le_total gab gac with h₁ | h₁
  · rcases le_total gab gbc with h₂ | h₂
    · -- gab minimal: m = c, (p,q) = (a,b)
      refine ⟨c, Or.inr (Or.inr rfl), fun z za zb _ zc => ?_⟩
      exact middle_aux hΔ ha hb hc dab (by rw [hgab, hgac] at h₁; nlinarith)
        (by rw [hgab, hgbc] at h₂; nlinarith) (Ne.symm hac) (Ne.symm hbc) za zb zc
    · -- gbc minimal: m = a, (p,q) = (b,c)
      refine ⟨a, Or.inl rfl, fun z _ zb zc za => ?_⟩
      exact middle_aux hΔ hb hc ha dbc (by rw [hgab, hgbc] at h₂; nlinarith)
        (by rw [hgab, hgac] at h₁; rw [hgab, hgbc] at h₂; nlinarith) hab hac zb zc za
  · rcases le_total gac gbc with h₂ | h₂
    · -- gac minimal: m = b, (p,q) = (a,c)
      refine ⟨b, Or.inr (Or.inl rfl), fun z za _ zc zb => ?_⟩
      exact middle_aux hΔ ha hc hb dac (by rw [hgab, hgac] at h₁; nlinarith)
        (by rw [hgac, hgbc] at h₂; nlinarith) (Ne.symm hab) hbc za zc zb
    · -- gbc minimal: m = a
      refine ⟨a, Or.inl rfl, fun z _ zb zc za => ?_⟩
      exact middle_aux hΔ hb hc ha dbc (by rw [hgab, hgac] at h₁; rw [hgac, hgbc] at h₂; nlinarith)
        (by rw [hgac, hgbc] at h₂; nlinarith) hab hac zb zc za

/-- **The trivial bound is never attained.**  If `A ⊂ ℝ²` has no four concyclic points and at least
two points, then some `x ∈ A` has at least `|A|/3` distinct distances to the other points. -/
theorem exists_card_div_three_le (A : Finset ℝ²) (hA : NoFourConcyclic (A : Set ℝ²)) (h2 : 2 ≤ #A) :
    ∃ x ∈ A, (#A : ℝ) / 3 ≤ (distinctDistancesFrom A x : ℝ) := by
  -- at most three points on a circle centred at a point of `A`
  have hfib : ∀ x ∈ A, ∀ d : ℝ, #{y ∈ A.erase x | dist y x = d} ≤ 3 := by
    intro x _ d
    by_contra! h4
    obtain ⟨T, hT, hT4⟩ := Finset.exists_subset_card_eq h4
    refine hA (T : Set ℝ²) (fun y hy ↦ ?_) (by rw [Set.ncard_coe_finset, hT4])
      ⟨x, d, fun y hy ↦ (Finset.mem_filter.1 (hT (Finset.mem_coe.1 hy))).2⟩
    exact Finset.mem_of_mem_erase (Finset.mem_filter.1 (hT (Finset.mem_coe.1 hy))).1
  -- counting: a class of size ≤ 2 forces `|A| ≤ 3 D(x)`
  have hcount : ∀ x ∈ A, ∀ d₀ : ℝ, (∃ y ∈ A.erase x, dist y x = d₀) →
      #{y ∈ A.erase x | dist y x = d₀} ≤ 2 → (#A : ℝ) / 3 ≤ (distinctDistancesFrom A x : ℝ) := by
    intro x hx d₀ ⟨y, hy, hyd⟩ hs
    have hd₀ : d₀ ∈ (A.erase x).image (fun y => dist y x) := Finset.mem_image.2 ⟨y, hy, hyd⟩
    have hsum := Finset.card_eq_sum_card_image (fun y => dist y x) (A.erase x)
    rw [← Finset.add_sum_erase _ _ hd₀] at hsum
    have hrest : ∑ d ∈ ((A.erase x).image (fun y => dist y x)).erase d₀, #{y ∈ A.erase x | dist y x = d}
        ≤ #(((A.erase x).image (fun y => dist y x)).erase d₀) • 3 :=
      Finset.sum_le_card_nsmul _ _ _ (fun d _ => hfib x hx d)
    rw [Finset.card_erase_of_mem hd₀, smul_eq_mul] at hrest
    rw [Finset.card_erase_of_mem hx] at hsum
    have hpos : 1 ≤ #((A.erase x).image (fun y => dist y x)) := Finset.card_pos.2 ⟨d₀, hd₀⟩
    have hA1 : 1 ≤ #A := Finset.card_pos.2 ⟨x, hx⟩
    have hdd : distinctDistancesFrom A x = #((A.erase x).image (fun y => dist y x)) := by
      unfold distinctDistancesFrom
      apply congrArg Finset.card
      ext d
      simp
    have hnat : #A ≤ 3 * distinctDistancesFrom A x := by
      rw [hdd]
      omega
    have : (#A : ℝ) ≤ 3 * (distinctDistancesFrom A x : ℝ) := by exact_mod_cast hnat
    linarith
  -- a diameter pair
  have hne : (A ×ˢ A).Nonempty := by
    have : A.Nonempty := Finset.card_pos.1 (by omega)
    exact this.product this
  obtain ⟨⟨x, y⟩, hxy, hmax⟩ := Finset.exists_max_image (A ×ˢ A) (fun pq : ℝ² × ℝ² => dist pq.1 pq.2) hne
  rw [Finset.mem_product] at hxy
  obtain ⟨hx, hy⟩ := hxy
  have hmax' : ∀ p ∈ A, ∀ q ∈ A, dist p q ≤ dist x y := fun p hp q hq =>
    hmax (p, q) (Finset.mem_product.2 ⟨hp, hq⟩)
  obtain ⟨u, hu, v, hv, huv⟩ := Finset.one_lt_card.1 (by omega : 1 < #A)
  have hΔ : 0 < dist x y := lt_of_lt_of_le (dist_pos.2 huv) (hmax' u hu v hv)
  have hxy' : y ≠ x := fun h => by rw [h, dist_self] at hΔ; exact lt_irrefl _ hΔ
  by_cases hF : #{z ∈ A.erase x | dist z x = dist x y} ≤ 2
  · exact ⟨x, hx, hcount x hx (dist x y) ⟨y, Finset.mem_erase.2 ⟨hxy', hy⟩, dist_comm y x⟩ hF⟩
  · rw [not_le] at hF
    obtain ⟨a, b, c, ha, hb, hc, hab, hac, hbc⟩ := Finset.two_lt_card_iff.1 hF
    rw [Finset.mem_filter, Finset.mem_erase] at ha hb hc
    obtain ⟨m, hm, hmid⟩ := exists_middle hΔ ha.2 hb.2 hc.2 hab hac hbc
      (hmax' a ha.1.2 b hb.1.2) (hmax' a ha.1.2 c hc.1.2) (hmax' b hb.1.2 c hc.1.2)
    have hmA : m ∈ A ∧ m ≠ x ∧ dist m x = dist x y := by
      rcases hm with rfl | rfl | rfl
      · exact ⟨ha.1.2, ha.1.1, ha.2⟩
      · exact ⟨hb.1.2, hb.1.1, hb.2⟩
      · exact ⟨hc.1.2, hc.1.1, hc.2⟩
    refine ⟨m, hmA.1, hcount m hmA.1 (dist x y)
      ⟨x, Finset.mem_erase.2 ⟨hmA.2.1.symm, hx⟩, by rw [dist_comm]; exact hmA.2.2⟩ ?_⟩
    have hsub : {z ∈ A.erase m | dist z m = dist x y} ⊆ ({x} : Finset ℝ²) := by
      intro z hz
      rw [Finset.mem_filter, Finset.mem_erase] at hz
      rw [Finset.mem_singleton]
      exact hmid z (hmax' z hz.1.2 a ha.1.2) (hmax' z hz.1.2 b hb.1.2) (hmax' z hz.1.2 c hc.1.2) hz.2
    calc #{z ∈ A.erase m | dist z m = dist x y} ≤ #({x} : Finset ℝ²) := Finset.card_le_card hsub
      _ = 1 := Finset.card_singleton x
      _ ≤ 2 := by norm_num

end Erdos654Third

end

-- ===== referee additions =====
open Finset EuclideanGeometry in
#check @Erdos654Third.exists_card_div_three_le
#print axioms Erdos654Third.exists_card_div_three_le
#print NoFourConcyclic
#print distinctDistancesFrom
-- the statement, restated by the referee against repository definitions with no `open`s other than notation
open scoped EuclideanGeometry in
example (A : Finset (EuclideanSpace ℝ (Fin 2)))
    (hA : EuclideanGeometry.NoFourConcyclic (A : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : 2 ≤ A.card) :
    ∃ x ∈ A, (A.card : ℝ) / 3 ≤ (_root_.distinctDistancesFrom A x : ℝ) :=
  Erdos654Third.exists_card_div_three_le A hA h2
-- ceiling form: f(n) ≥ ⌈n/3⌉
open scoped EuclideanGeometry in
example (A : Finset (EuclideanSpace ℝ (Fin 2)))
    (hA : EuclideanGeometry.NoFourConcyclic (A : Set (EuclideanSpace ℝ (Fin 2)))) (h2 : 2 ≤ A.card) :
    ∃ x ∈ A, ⌈(A.card : ℝ) / 3⌉₊ ≤ _root_.distinctDistancesFrom A x := by
  obtain ⟨x, hx, h⟩ := Erdos654Third.exists_card_div_three_le A hA h2
  exact ⟨x, hx, Nat.ceil_le.2 h⟩
-- claim 5 as a corollary: seven points, no four concyclic  ==>  some point sees at least 3 distances
-- (an NRB(7,3,2) realisation would have exactly 2 distances from every point)
open scoped EuclideanGeometry in
example (A : Finset (EuclideanSpace ℝ (Fin 2)))
    (hA : EuclideanGeometry.NoFourConcyclic (A : Set (EuclideanSpace ℝ (Fin 2)))) (h7 : A.card = 7) :
    ∃ x ∈ A, 3 ≤ _root_.distinctDistancesFrom A x := by
  obtain ⟨x, hx, h⟩ := Erdos654Third.exists_card_div_three_le A hA (by omega)
  refine ⟨x, hx, ?_⟩
  rw [h7] at h
  by_contra hlt
  have h2 : _root_.distinctDistancesFrom A x ≤ 2 := by omega
  have h2' : (_root_.distinctDistancesFrom A x : ℝ) ≤ 2 := by exact_mod_cast h2
  norm_num at h
  linarith
