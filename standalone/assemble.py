"""Compare the single-file proof with the modular sources, or rebuild it with --write.

This script only assembles text. Run Lean separately to check the proof.
"""
import argparse
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROOF = HERE / "Proof.lean"
IMPORT = re.compile(r"^(?:public )?import +([\w.]+)\s*$", re.M)
HEADER = """/-!
# Erdős problem 89 — single-file proof

This file combines the Lean89 modules in dependency order. Each source is
delimited by its relative path. The final section states the Euclidean
theorem and checks its transitive axioms. See LICENSE for the external
square-grid and incidence bounds, whose credits are retained below.
-/

/-- The target with only Mathlib in scope. The metric and cardinalities are
fixed before any of the proof's definitions or instances are introduced. -/
def Erdos89Check.target : Prop :=
  ∃ c : ℝ, 0 < c ∧ ∀ n : ℕ, 2 ≤ n →
    ∀ points : Set (EuclideanSpace ℝ (Fin 2)), points.ncard = n →
      c * (n : ℝ) / Real.sqrt (Real.log (n : ℝ)) ≤
        (({d : ℝ | ∃ x ∈ points, ∃ y ∈ points, x ≠ y ∧ dist x y = d}).ncard : ℝ)
"""
FOOTER = """
/-- The full proof inhabits the statement declared at the top of this file. -/
theorem Erdos89Check.checked : Erdos89Check.target := Erdos89.erdos_89

#print axioms Erdos89Check.checked
"""


def closure():
    """Return exactly the project's sources reachable from Audit, imports first."""
    order = []
    seen = set()

    def visit(name):
        if name in seen or name == "Mathlib" or name.startswith("Mathlib."):
            return
        if name not in ("Erdos89", "Audit") and not name.startswith("Erdos89."):
            raise ValueError(f"Unexpected dependency {name}")
        seen.add(name)
        path = Path(*name.split(".")).with_suffix(".lean")
        text = (ROOT / path).read_text(encoding="utf-8")
        for dep in IMPORT.findall(text):
            visit(dep)
        order.append((path, IMPORT.sub("", text).strip()))

    visit("Audit")
    return order


def trailing_sections(body):
    """Allow the project convention of an implicit end for a noncomputable section."""
    code = re.sub(r"/\-[\s\S]*?\-/", "", body)
    stack = []
    for line in code.splitlines():
        line = line.split("--", 1)[0].strip()
        if line == "section" or line.startswith(
            ("noncomputable section", "namespace ", "section ", "public section", "mutual")
        ):
            stack.append(line)
        elif line == "end" or line.startswith("end "):
            stack.pop()
    if stack not in ([], ["noncomputable section"]):
        raise ValueError(f"Unexpected unclosed sections {stack!r}")
    return len(stack)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace standalone/Proof.lean")
    args = parser.parse_args()

    modules = closure()
    lines = ["import Mathlib", "", *HEADER.splitlines()]
    for path, body in modules:
        lines.extend(["", f"/- ===== {path.as_posix()} ===== -/", "section", ""])
        lines.extend(body.splitlines())
        lines.extend([""] + ["end"] * (1 + trailing_sections(body)))
    lines.extend(FOOTER.splitlines())
    source = "\n".join(lines) + "\n"
    if args.write:
        PROOF.write_bytes(source.encode("utf-8"))
        print(f"Wrote {PROOF}. Check it with Lean.")
    elif not PROOF.is_file() or PROOF.read_text(encoding="utf-8") != source:
        raise SystemExit("The modular and single-file versions differ.")
    else:
        print(f"Matched {len(modules)} sources including Audit.lean ({len(lines)} lines).")


if __name__ == "__main__":
    main()
