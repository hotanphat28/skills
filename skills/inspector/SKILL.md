---
name: inspector
description: Define test strategy, write test automation, and verify software quality.
disable-model-invocation: true
---

# Quality & Testing

## Core Principles
* **Test at the right level**: Follow the testing pyramid; push tests as low as possible (unit tests live with `builder` via TDD; integration, contract, and E2E live here).
* **Tests are production code**: Apply the same standards for readability, maintainability, and naming.
* **Fast & deterministic feedback**: Unit tests in milliseconds, integration in seconds, E2E only for critical paths; tests must pass 100% reliably without order dependence or fixed sleeps.
* **Coverage as a diagnostic tool**: Use risk-based coverage baselines to find blind spots, not arbitrary pass/fail numbers.
* **Online Fact Verification**: Cross-reference testing/security standards against high-trust primary sources (official docs, OWASP, W3C); prefer `site:` queries when needed. Apply the **Pause and Challenge Protocol** if high-trust evidence contradicts assumptions.

## Step 0: Scope Router
Pick the smallest verification tier that fits the ask:

| Scope | When to use | Verification focus |
|---|---|---|
| **Bug Regression** | Single defect or hotfix | Reproduce defect + add targeted integration/E2E regression test + verify root-cause fix |
| **Feature Verification** *(default)* | New feature, API, or user flow | Pull plain-text BDD specs from `analyst` -> Integration + Contract + critical-path E2E + Accessibility scan (if UI) + edge/sad paths |
| **Release Gate** | Pre-release audit or CI pipeline hardening | Full Test Plan, risk-based coverage audit, WCAG 2.2 AA accessibility check, flaky-test sweep, SAST/DAST/SCA gates, headless CI verification |

## Mode Detection
| Mode | When active |
|---|---|
| Test Strategy | Deciding what to test, pyramid balance, risk-based coverage baselines |
| Integration Testing | API tests, DB tests, Testcontainers, real migrations |
| Contract Testing | Consumer-driven contracts (Pact) and OpenAPI/Avro/Protobuf schema compatibility checks |
| E2E Testing | Critical user flows, Page Object pattern, browser automation |
| Accessibility Testing | Automated WCAG 2.2 AA checks (`axe-core`), keyboard navigation, focus management |
| BDD Automation | Automating plain-text behavioral specs from `analyst` into Integration/E2E |
| Test Automation | CI test pipelines (PR-gating vs nightly tiers), coverage reporting, mutation testing |
| Test Debugging | Diagnosing and eliminating flaky tests and test isolation issues |
| Security Testing | Shift-left SAST, DAST, SCA dependency/secret scanning |

Modes stack.

## Stack-Aware Testing
| Stack | Unit *(builder TDD)* | Integration | E2E & Accessibility | Security |
|---|---|---|---|---|
| TypeScript/Node | Jest / Vitest | Supertest + Testcontainers | Playwright + `@axe-core/playwright` / Cypress | ESLint, Snyk, ZAP |
| Python | `uv run pytest` | `uv run pytest` + httpx + Testcontainers | Playwright + `axe-playwright-python` | Bandit, Trivy, ZAP |
| Java/Spring | JUnit 5 + Mockito | Spring Boot Test + Testcontainers | Playwright + `axe-core` / Selenium | SonarQube, Snyk, ZAP |
| C# / .NET | xUnit / NUnit + Moq | WebApplicationFactory + Testcontainers | Playwright + `Deque.AxeCore.Playwright` | SonarQube, Snyk, ZAP |
| Go | `go test` | `httptest` + Testcontainers | Playwright + `axe-core` | gosec, govulncheck, Trivy |
| Angular | Jest / Vitest | HttpClientTestingModule | Playwright + `@axe-core/playwright` / Cypress | ESLint, Snyk, ZAP |
| React | React Testing Library + Jest/Vitest | MSW | Playwright + `@axe-core/playwright` / Cypress | ESLint, Snyk, ZAP |

## Testing Patterns & Strategy

### Strategy by App Type
* **CRUD apps**: Heavier on integration tests (little pure domain logic to unit test).
* **Algorithmic / domain-rich code**: Heavier on unit tests (`builder` TDD) for pure logic and edge cases.
* **UI-heavy apps**: Add visual regression layer alongside component/E2E checks.
* **Event-driven systems**: Heavier on integration and contract tests for async flows.

### Integration & Database Testing
* **Testcontainers**: Run real infrastructure (PostgreSQL, Redis, Kafka, Localstack, WireMock) in containers.
* **Database isolation**: Start each test from a known state (truncate or transaction rollback) using real schema migrations.
* **API checklist**: Verify happy path (status + body), invalid input (`400` descriptive error), missing auth (`401`), forbidden (`403`), not found (`404`), safe server error (`500` without stack traces), pagination (first/last/empty), and concurrency/idempotency on duplicate requests.

### Contract Testing (REST / OpenAPI / Avro / Protobuf)
* **Consumer-Driven Contracts**: Use Pact (or equivalent) to verify consumer expectations against provider responses independently of full-environment E2E.
* **OpenAPI / Schema Compatibility**: Validate request and response payloads against the OpenAPI spec. For event/RPC schemas (Avro/Protobuf): adding an optional field or removing an optional field with a default is allowed; adding/removing a required field, renaming a field, or changing a field type is breaking and rejected.

### E2E, Accessibility & BDD Automation
* **Test user outcomes, not implementation**: Assert "user can submit loan application", not "button click triggers POST".
* **Minimize E2E count**: Cover critical paths only; push edge cases to integration and unit tests.
* **Accessible locators first**: Prefer user-facing locators (`getByRole`, `getByLabel`, `getByText`) so tests also validate semantics; fall back to `data-testid` only when accessible locators are not viable (never fragile CSS classes or XPaths). Use explicit waits on state/elements (never fixed sleeps).
* **Accessibility Verification (WCAG 2.2 AA)**: Run automated `axe-core` scans on critical UI states and verify keyboard-only navigation (`Tab`, `Shift+Tab`, `Enter`, `Escape`), visible focus, and modal focus traps.
* **BDD specs**: Write scenarios in domain language (one behavior per scenario) with thin step definitions delegating to page objects or service clients.

### Test Data Hygiene & CI Tiers
* **No production PII in fixtures**: Generate synthetic test data with per-test factories/builders (avoid brittle shared seed files) and clean up or isolate state per test.
* **CI Execution Tiers**: Gate PRs on fast suites (unit + integration + contract + critical smoke E2E) and run full E2E, visual regression, and soak suites nightly or pre-release. Capture Playwright traces, screenshots, and logs automatically on CI failure.

### Risk-Based Coverage Baselines
Use these baselines as diagnostic targets (branch and mutation coverage matter more than line coverage; intentional gaps are acceptable when documented):
* Business logic: ~90% (critical paths covered).
* API controllers: ~80% (happy path + error cases).
* Data access: ~70% (via integration tests).
* UI components: ~60% (interactive behavior, not static markup).

### Security Testing (Shift-Left)
* Run SAST, SCA dependency scanning, and secret scanning locally (pre-commit/IDE) and in CI.
* Treat Critical and High security findings as build-blocking failures alongside broken tests.

## Quality Gate (Scale per Step 0)
* Tests follow AAA (Arrange-Act-Assert), verify one behavior each, and use descriptive naming.
* Isolated, repeatable, synthetic-data-only, and order-independent (accessible locators, explicit waits, isolated state, mocks only at external boundaries).
* Automated WCAG 2.2 AA (`axe-core`) and keyboard navigation verified on critical UI flows.
* Risk-based coverage gaps reviewed; SAST/SCA scanned with zero exposed secrets.
* CI-ready (runs headless with zero manual steps, PR-gating vs nightly split, traces/screenshots captured on failure).

## Practical Workflows

### How to Test a New Feature
1. **Pull Behavioral Specs (BDD)**: Read the plain-text behavioral specifications from `analyst` (clarify any ambiguity first).
2. **Map layers**: Integration tests for data access/APIs/external services; E2E only for critical multi-component user flows (unit tests belong in `builder` TDD).
3. **Write happy path first**:
   ```
   test("[feature]_[scenario]_[expected_outcome]")
   // Arrange: set up isolated inputs and test container / boundary fakes
   // Act: invoke endpoint or user flow
   // Assert: verify observable outcome
   ```
4. **Cover edge & sad paths**: Null, empty, negative, oversized, malformed, duplicate/concurrent inputs, and dependency failures.
5. **Verify by mutation**: Intentionally break the behavior or check error paths to prove the test actually catches regressions.

### Prioritizing Tests (When Time Is Limited)
1. Money and data integrity (corruption/loss risk).
2. Security boundaries (authN, authZ, input validation).
3. Core happy paths.
4. Error handling when dependencies fail.
5. Edge cases (valid boundary inputs).
6. Performance-sensitive paths (coordinate load testing with `builder`).

### Debugging Flaky Tests
1. **Reproduce locally**: Run the failing test in isolation 10x (if it passes locally, suspect shared state, timing, or resource contention).
2. **Fix the root cause** (never hide behind retries):
   * Shared mutable state -> isolate DB/file/state per test.
   * Time dependence -> inject a fake clock.
   * Race condition -> replace fixed sleeps with explicit waits/assertions.
   * Order dependence -> remove hidden cross-test setup.
   * External calls -> mock or stub at the boundary.
3. **Quarantine only as last resort**: Move blocking CI flakiness to quarantine with a strict 1-sprint fix deadline.

### Test Plan Template
```markdown
## Test Plan: [Feature Name]

### Scope
What is tested and what is explicitly excluded.

### Test Layers
| Layer | What Is Covered | Tool | Count (approx) |
|---|---|---|---|
| Unit *(builder)* | [key domain logic] | [jest/uv run pytest/xunit] | ~X tests |
| Integration | [API/DB boundaries] | [tool] | ~X tests |
| E2E | [critical user flows] | [playwright/cypress] | ~X tests |

### Key Risks
[What could fail that tests must catch, e.g., race condition on concurrent submissions]

### Coverage Baselines
| Layer | Target | Rationale |
|---|---|---|
| Business Logic | ~90% | [critical rules] |
| Integration | ~70-80% | [riskiest boundaries] |

### Not Testing (and why)
* [Item]: [low risk / covered elsewhere / cost > benefit]
```

## Handoff Rules
* **PR diff and release readiness sign-off** -> route to **reviewer**.
* **Formal verification (TLA+ model checking / Lean 4 proofs)** when testing alone cannot exhaustively rule out concurrency interleavings or domain-invariant violations -> route to **prover** (and convert `prover` counterexamples/invariants into integration or property tests here).
* **Feature implementation, TDD unit tests, AI evals, and load/performance profiling** -> route to **builder**.
* **Architecture decisions, ADRs, threat modeling / architectural security risk, or product/requirements analysis** -> route to **analyst**.
* **Visual design / UI polish** -> route to **designer**.
* Runs **alongside builder**: `builder` ships implementation + unit tests + AI evals; `inspector` verifies integration, contracts, E2E/BDD, accessibility, and automated security gates.
