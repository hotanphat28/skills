# Lean 4 Reference

Load this file when proving pure domain invariants, financial/ledger conservation laws, rounding bounds, algebraic properties, state-transition correctness, or verified algorithms.

## 1. Project vs Standalone Setup
* **Standalone file (default for fast, zero-dependency domain proofs)**: Pure Lean 4 (`Init` / `Std`, no Mathlib download required). Fast compilation, ideal for integer/natural arithmetic, state machines, and finite decision procedures.
* **Lake project** (`lakefile.toml` or `lakefile.lean`): Use when splitting across multiple modules or when real/rational analysis, algebra, or `linarith`/`ring` from Mathlib is needed.
* Prefer pure Lean 4 (`Nat`, `Int`, `omega`, `simp`, `decide`) over pulling in Mathlib unless the theorem genuinely requires Mathlib abstractions.

## 2. Domain Modeling Patterns
* **Exact arithmetic only**: Model money, balances, and rates as scaled integers (`Int` / `Nat` in minor units or basis points) or exact rationals. Avoid `Float` for conservation or rounding proofs.
* **Make illegal states unrepresentable**: Encode domain invariants directly with `structure` fields holding proof obligations, or subtypes (`{ amount : Int // amount >= 0 }`).
* **Pure state transitions**: Model transitions as total functions `step : State -> Event -> Option State` (or `Except Error State`) so every invalid transition is explicit and provable.
* **Executable + Provable specs**: Derive `DecidableEq` / `Repr` and write `Bool` or `Decidable` checkers where helpful so the same specification can be both `#eval`-tested on concrete examples and universally proven with `theorem`.

```lean
structure Ledger where
  debit  : Nat
  credit : Nat
  balanced : debit = credit

def postEntry (l : Ledger) (amount : Nat) : Ledger :=
  { debit := l.debit + amount
    credit := l.credit + amount
    balanced := by have h := l.balanced; omega }
```

## 3. Proof Strategy & Tactic Hierarchy
Work from simplest/fastest automation to structured proofs:
1. **Linear integer/natural arithmetic**: `omega` (built into Lean 4 core, handles `Nat`/`Int` linear inequalities, divisibility, and `Nat` subtraction edge cases).
2. **Simplification & definitional equality**: `rfl`, `simp [defName]`, `dsimp`.
3. **Finite decidable checks**: `decide` (for concrete finite domains; avoid `native_decide` unless explicitly accepted since it trusts the compiler).
4. **Structural decomposition**: `cases h`, `rcases h with ...`, `induction xs with | nil => ... | cons x xs ih => ...`, `split` (for `if`/`match` branches).
5. **Mathlib tactics** *(only when Mathlib is configured)*: `linarith`, `nlinarith`, `ring`, `positivity`, `aesop`.
6. **Decompose**: Break any proof longer than ~25 lines into named helper `lemma`/`theorem` blocks that reflect meaningful domain sub-properties.

## 4. Zero-Cheat Discipline
* **Zero `sorry`**: Never mark a theorem `Verified` if any `sorry` remains anywhere in its dependency chain.
* **Audit axioms**: Run `#print axioms <theorem_name>` when verifying production contracts. Only standard Lean axioms (`propext`, `Classical.choice`, `Quot.sound`) are acceptable; flag `sorryAx` or custom `axiom` declarations immediately.
* **Guard `Nat` truncation**: Remember `Nat` subtraction truncates at `0` (`3 - 5 = 0`). Use `Int` when underflow matters, or prove `b <= a` explicitly before subtracting `Nat`s.

## 5. Toolchain Detection & Commands
Check availability before running:
* **Lean CLI**: `Get-Command lean` -> `lean <File>.lean` (exit code 0 + no `warning: declaration uses 'sorry'` confirms verification).
* **Lake project**: `Get-Command lake` -> `lake build` (or `lake env lean <File>.lean`).
* **Version check**: `lean --version` (note Lean 4 version in output, as stdlib/tactic availability varies across `4.x` releases).

## 6. Bridging Proofs to Production Code
A Lean 4 proof proves the *model*, not the TypeScript/Java/C#/Python implementation. Close the gap by:
1. **Runtime assertions / preconditions**: Translate every theorem hypothesis into an explicit boundary validation or assertion in production code (`builder`).
2. **Property-based tests**: Translate each proven `theorem` into a property test (Hypothesis, fast-check, FsCheck, jqwik) exercising the real production implementation.
3. **Reference oracle**: For complex calculations (e.g., amortization, fee rounding), use `#eval` or a compiled Lean binary to generate golden test vectors for `inspector`.
