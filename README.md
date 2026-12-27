# Erdős problem 89 · Distinct distances in the plane

[Read the paper](paper/89-proof.pdf) · [TeX source](paper/89-proof.tex) · [Main Lean theorem](Erdos89.lean#L43-L57) · [Axiom checks](Audit.lean) · [Challenge](Challenge.lean) · [Solution](Solution.lean) · [Metadata](formalization.yaml)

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

[Section 1 of the paper](paper/89-proof.tex#L85-L110) states the result. The public Lean theorem [`Erdos89.erdos_89`](Erdos89.lean#L43-L57) spells out the set of distances using Mathlib's Euclidean metric.

```lean
∃ c : ℝ, 0 < c ∧ ∀ n : ℕ, 2 ≤ n →
  ∀ P : Set (EuclideanSpace ℝ (Fin 2)), P.ncard = n →
    c * (n : ℝ) / Real.sqrt (Real.log n) ≤
      (({r : ℝ | ∃ x ∈ P, ∃ y ∈ P, x ≠ y ∧ dist x y = r}).ncard : ℝ)
```

Because `n ≥ 2`, the equality `P.ncard = n` implies that `P` is finite. The proof needs no geometric assumptions on the configuration. The [finite-set version](Erdos89.lean#L36-L40) and the [asymptotic bounds](Erdos89.lean#L60-L67) are in the same file.

## Palomar comparison

[Challenge.lean](Challenge.lean) imports only Mathlib. It gives the two statements in full, with a deliberate `by sorry` placeholder for each. [Solution.lean](Solution.lean) proves them in a separate module that imports the proof library. No proof imports the challenge. [comparator.json](comparator.json) selects both declarations.

| Compared declaration in `Erdos89` | Meaning | Proof |
| --- | --- | --- |
| `planar_distinct_distances` | Theorem 1.1, with the constant chosen before the set and its size | [`erdos_89`](Erdos89.lean#L43-L57) |
| `minimal_distinct_distances_theta` | Matching upper and lower bounds on the minimum as $n$ tends to infinity | [`erdos_89_theta`](Erdos89.lean#L64-L67) |

The second statement takes an infimum in the natural numbers. For every $n$, one can choose $n$ distinct points on a line, so the set of attainable counts is nonempty and has a least element. Ordered pairs with unequal entries give the same lengths as unordered pairs. The asymptotic statement places no conditions on the values at zero or one.

[Audit.lean](Audit.lean) guards the transitive axiom lists of twelve declarations, including both compared results. The only permitted axioms are `propext`, `Classical.choice` and `Quot.sound`. The proof library and solution contain no `sorry` or additional axioms.

## Reproduce the checks

The [toolchain](lean-toolchain) and [manifest](lake-manifest.json) pin Lean and Mathlib to **4.35.0**. With Git and [Elan](https://github.com/leanprover/elan) installed, run the following commands.

```sh
git clone https://github.com/Leeham06972452/erdos-89.git
cd erdos-89
lake exe cache get
lake build Erdos89 Solution Audit Challenge
```

The two placeholder warnings in `Challenge.lean` are expected. Use `import Erdos89` to access the library. On a Linux host with Bubblewrap configured, run `lake comparator --config comparator.json` to compare the statements and replay the exported proofs.

For the full mechanical preflight, open [Actions → Palomar preflight](https://github.com/Leeham06972452/erdos-89/actions/workflows/palomar.yml), select **Run workflow** and choose the applicable relationship to the project. The [workflow](.github/workflows/palomar.yml) uses Palomar's pinned verifier with read-only repository permissions. It checks the selected commit without registering it.

The [Palomar submission form](https://submit.palomar-registry.org/) takes the repository URL, the full commit SHA verified by the preflight, and `comparator.json`. The project is at the repository root and the metadata is [formalization.yaml](formalization.yaml).

The [earlier single-file proof](https://github.com/Leeham06972452/erdos-89/blob/9b4da5d0e302d8753bc60bfbcbfda4f76f165882/standalone/Proof.lean) remains available with its Lean 4.33.1 toolchain in Git history.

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

[Erdős (1946)](https://doi.org/10.1080/00029890.1946.11991674) posed the question and gave the square-grid example. [Guth and Katz (2015)](https://doi.org/10.4007/annals.2015.181.1.2) proved a lower bound of order $n/\log n$. The result formalised here improves that lower bound by a factor of $\sqrt{\log n}$ and matches the grid up to constants. The scope is the planar problem. The results give no optimal constant or description of all extremisers. Novelty and priority have not been independently established.

The [Hexagon manuscript](https://hexagonmath.org/2612.03581v1), *A proof of the planar Erdős distinct distances conjecture*, lists Liam Price as contributor. The [local paper](paper/89-proof.pdf) has a revised disclosure on page 113. It credits GPT-6.3 Astra with the result and preparation of the manuscript. Liam Price directed the work and maintains this repository. OpenAI Codex continued an existing Lean development, completed the proof and prepared the verification files. No independent human mathematical review is claimed.

The formalisation proves the stated conclusions. Some intermediate estimates and arguments differ from the paper. The [metadata](formalization.yaml) records the scope, prior work, automation and review status.

The project incorporates two developments adapted from [open-math-agents at the pinned source revision](https://github.com/lefttosolve2/open-math-agents/tree/a3c0a846f03c683d26c9a163a5392861cf84d3c1).

- [Guth–Katz incidence estimates](Erdos89/External/GuthKatz.lean) by Ali Uyar and contributors, including work credited to bUbUsHeD and @marcusbuffett. The Borsuk–Ulam material is adapted from Mario Ullrich's [Lean-ContMeasurements](https://github.com/mario-ullrich/Lean-ContMeasurements/tree/79a7bed5c4335dcef05ed8c2b5da0b7285e37c9c).
- [Square-grid upper bound](Erdos89/External/Grid.lean) credited to @JaviSoto.

The individual source notices and the [Apache 2.0 licence](LICENSE) are included.
