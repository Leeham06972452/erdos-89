# Erdős problem 89 · Distinct distances in the plane

[Read the paper](paper/89-proof.pdf) · [TeX source](paper/89-proof.tex) · [Main Lean theorem](Erdos89.lean#L39-L53) · [Axiom checks](Audit.lean) · [Single-file proof](standalone/Proof.lean)

How few different distances can $n$ points in the Euclidean plane determine?
[Erdős problem 89](https://www.erdosproblems.com/89) asks whether the square grid gives the correct order of magnitude.

**Theorem 1.1.** There is an absolute constant $c>0$ such that every set $P$ of $n\ge 2$ distinct points in the plane satisfies

```math
D(P) = \bigl\lvert \bigl\lbrace \lVert x-y\rVert_2 \mid x,y\in P,\quad x\ne y \bigr\rbrace \bigr\rvert
\ge \frac{c n}{\sqrt{\log n}}.
```

Each positive length counts once, regardless of how many pairs realise it. The logarithm is natural. The constant is uniform in both $n$ and $P$.

The Lean formalisation also combines this bound with the square-grid construction. For the minimum $D(n)$ over all $n$-point sets, this gives

```math
D(n) = \Theta\left(\frac{n}{\sqrt{\log n}}\right).
```

## What Lean checks

[Section 1 of the paper](paper/89-proof.tex#L85-L110) states the result. The public Lean theorem [`Erdos89.erdos_89`](Erdos89.lean#L39-L53) spells out the set of distances using Mathlib's Euclidean metric.

```lean
∃ c : ℝ, 0 < c ∧ ∀ n : ℕ, 2 ≤ n →
  ∀ P : Set (EuclideanSpace ℝ (Fin 2)), P.ncard = n →
    c * (n : ℝ) / Real.sqrt (Real.log n) ≤
      (({r : ℝ | ∃ x ∈ P, ∃ y ∈ P, x ≠ y ∧ dist x y = r}).ncard : ℝ)
```

Because `n ≥ 2`, the equality `P.ncard = n` implies that `P` is finite. The proof needs no geometric assumptions on the configuration. The [finite-set version](Erdos89.lean#L32-L36) and the [asymptotic bounds](Erdos89.lean#L56-L63) are in the same file.

Both the modular and single-file proofs have been checked with **Lean 4.33.1** and **Mathlib v4.33.1**. [Audit.lean](Audit.lean) guards the transitive axiom lists for ten declarations, including the four main ingredients and both final results. Each uses only `propext`, `Classical.choice` and `Quot.sound`. There is no `sorry` dependency.

The formalisation establishes the main theorem. Some intermediate estimates and arguments differ from the exposition in the paper.

## Reproduce the checks

With Git and [Elan](https://github.com/leanprover/elan) installed, clone the repository and fetch the Mathlib cache. The [toolchain](lean-toolchain) and [dependency manifest](lake-manifest.json) pin the versions used here.

```sh
git clone https://github.com/Leeham06972452/erdos-89.git
cd erdos-89
lake exe cache get
```

### Single-file check

```sh
lake env lean -j3 -s65536 standalone/Proof.lean
```

[Proof.lean](standalone/Proof.lean) imports only Mathlib. It declares `Erdos89Check.target` before introducing any project definitions. After the proof and axiom checks, Lean checks that `Erdos89.erdos_89` inhabits this original target. This route requires no compiled project modules.

### Modular build

```sh
lake build Erdos89
lake env lean -s65536 Audit.lean
```

Use `import Erdos89` to access the results from other Lean files. The modular sources are the editable version. Run `python3 standalone/assemble.py` to check that the single-file version matches them. Add `--write` to regenerate it after edits, then rerun Lean.

## Reading the proof

Section 1.2 of the paper reduces the lower bound to four assertions. The Lean development uses $L=\log(2n)$ internally and writes the box scale as $t=\log T$.

| Step | Lean source | Role |
| --- | --- | --- |
| A · Degree | [DegreeBound](Erdos89/DegreeBound.lean) | Place a configuration with few distances in a number field of controlled degree after a similarity. |
| B · First box | [FirstBox](Erdos89/FirstBox.lean) | Find a positive proportion of the points in a number-field box. |
| C · Improvement | [BoxImprovement](Erdos89/BoxImprovement.lean) | Reduce the box parameter from $T$ to $\sqrt T$ with a summable loss of points. |
| D · Terminal count | [NormalizeBox](Erdos89/NormalizeBox.lean) | Use a sieve over large prime ideals to give a lower bound at the terminal scale. |
| Conclusion | [Iteration](Erdos89/Iteration.lean), [Reduction](Erdos89/Reduction.lean), [Asymptotics](Erdos89/Asymptotics.lean) | Iterate the improvement, apply the terminal count and pass to $\log n$ for all $n\ge 2$. |

For the sieve in step C, [WindowSpectrum](Erdos89/WindowSpectrum.lean) separates characters on the progression, and [MediumMoments](Erdos89/MediumMoments.lean) controls their total error. [SieveWeights](Erdos89/SieveWeights.lean) and [PrimitiveSheets](Erdos89/PrimitiveSheets.lean) supply the weights and denominator bounds for [JointSieve](Erdos89/JointSieve.lean), which brings the two discriminant cases together.

## Paper and credits

The manuscript, *A proof of the planar Erdős distinct distances conjecture*, lists Liam Price as author. Its AI disclosure on page 113 credits GPT-6.3 Astra with the result and preparation of the manuscript. OpenAI Codex was used for the Lean formalisation and verification.

The project incorporates two developments adapted from [open-math-agents at the pinned source revision](https://github.com/lefttosolve2/open-math-agents/tree/a3c0a846f03c683d26c9a163a5392861cf84d3c1).

- [Guth–Katz incidence estimates](Erdos89/External/GuthKatz.lean) by Ali Uyar and contributors, including work credited to bUbUsHeD and @marcusbuffett. The Borsuk–Ulam material is adapted from Mario Ullrich's [Lean-ContMeasurements](https://github.com/mario-ullrich/Lean-ContMeasurements/tree/79a7bed5c4335dcef05ed8c2b5da0b7285e37c9c).
- [Square-grid upper bound](Erdos89/External/Grid.lean) credited to @JaviSoto.

The individual source notices and the [Apache 2.0 licence](LICENSE) are included.
