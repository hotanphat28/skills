# TLA+ & PlusCal Reference

Load this file when modeling concurrency, distributed protocols, sagas, retries, idempotency, or stateful workflows.

## 1. Choosing PlusCal vs Raw TLA+
* **Use PlusCal** (`--algorithm ...`) for multi-process sequential workflows, sagas, retry loops, and locking protocols where control flow and program counters (`pc`) matter.
* **Use Raw TLA+** for state machines, distributed consensus, message-passing protocols, and event-driven systems where atomic transitions on state variables are cleaner than process labels.

## 2. Standard Spec Anatomy
Keep every `.tla` spec self-contained with these sections in order:
1. `EXTENDS Naturals, Sequences, FiniteSets, TLC` (import only what is used).
2. `CONSTANTS` (small finite sets, e.g., `Clients`, `MaxRetries`, `NULL`).
3. `VARIABLES` and `vars == <<...>>`.
4. `TypeOK`: Type invariant constraining every variable's domain (catches modeling bugs immediately).
5. `Init`: Initial state predicate (must be satisfiable).
6. **Actions**: Named next-state actions (`SendRequest(c)`, `Commit(tx)`, `Retry(tx)`). Every action must explicitly bind every variable or list untouched variables in `UNCHANGED <<...>>`.
7. `Next == ...`: Disjunction of all actions.
8. `Spec == Init /\ [][Next]_vars` (add fairness `WF_vars(Action)` or `SF_vars(Action)` *only* when checking liveness).
9. **Safety Invariants**: State predicates (`NoDoubleCharge`, `ValidTransitions`) checked in every reachable state.
10. **Liveness / Temporal Properties**: `<>P`, `P ~> Q` (leads-to), checked under explicit fairness.

### Matching `.cfg` File
Always emit a paired `<Spec>.cfg` file:
```tla
SPECIFICATION Spec
CONSTANTS
    Clients = {c1, c2}
    MaxRetries = 2
    NULL = NULL
INVARIANTS
    TypeOK
    NoDoubleCharge
PROPERTIES
    EventuallyTerminates
CHECK_DEADLOCK TRUE
```
* Set `CHECK_DEADLOCK FALSE` only when terminal "done" states are intentional (or add a stuttering `Terminated` self-loop action so real deadlocks are still caught).

## 3. State-Space Discipline
* Start with minimal finite bounds (2-3 actors, 1-2 messages/retries, 2-3 values) to catch 95%+ of concurrency bugs in seconds.
* Use `SYMMETRY` sets for interchangeable model values (`Clients = {c1, c2}`) when checking safety invariants (omit `SYMMETRY` when checking liveness with TLC, as symmetry can hide liveness counterexamples).
* Bound unbounded structures (queues, logs, retry counters, logical clocks) via `STATE_CONSTRAINT` or action guards; document every bound in **Model-to-Reality Gaps**.
* Verify reachability: confirm TLC explores >1 distinct state and that target terminal/error paths are actually reachable (use a temporary negated invariant or `TLCGet("stats")` if unsure).

## 4. Toolchain Detection & Commands
Check availability before running:
* **TLC (CLI wrapper)**: `Get-Command tlc` -> `tlc -config <Spec>.cfg <Spec>.tla`
* **TLC (JAR)**: `java -XX:+UseParallelGC -cp tla2tools.jar tlc2.TLC -workers auto -config <Spec>.cfg <Spec>.tla`
* **PlusCal translation**: `java -cp tla2tools.jar pcal.trans <Spec>.tla` (must run before TLC after editing PlusCal).
* **Apalache (symbolic bounded model checker)**: `Get-Command apalache-mc` -> `apalache-mc check --inv=NoDoubleCharge --length=10 <Spec>.tla` (requires Snowcat type annotations `@type: ...;`).

## 5. Counterexample Translation
When TLC or Apalache produces a counterexample trace:
1. Extract the minimal state sequence (`State 1 -> State 2 -> ... -> State N`).
2. Name the exact interleaving that triggered the violation (e.g., "Retry arrives after timeout while original handler is paused before commit").
3. Distinguish a **spec bug** (missing guard in model that exists in real code) from a **real design bug** (interleaving is genuinely possible in production).
4. After fixing the design in the spec, re-run TLC to confirm the counterexample disappears and no new invariant breaks.

## 6. Common Pitfalls Checklist
* **Missing `UNCHANGED`**: An unmentioned primed variable `x'` takes an arbitrary value, exploding the state space or creating fake counterexamples.
* **Vacuous `Init` or dead `Next`**: Always verify TLC reports meaningful `states generated` and `distinct states found`.
* **False liveness failures**: Without `WF_vars(Next)` or per-action `WF_vars(Act)`, infinite stuttering trivially violates `<>Done`.
* **Modeling implementation noise**: Do not model JSON parsing, HTTP headers, or DB column types; model the abstract state transitions and failure modes (crash, duplicate delivery, reordering, timeout).
