---
name: inspector
description: Define test strategy, write test automation, and verify software quality.
disable-model-invocation: true
version: 2.0.0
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
| **Feature Verification** *(default)* | New feature, API, or user flow | Pull plain-text BDD specs from `analyst` -> Integration + Contract + critical-path E2E + edge/sad paths |
| **Release Gate** | Pre-release audit or CI pipeline hardening | Full Test Plan, risk-based coverage audit, flaky-test sweep, SAST/DAST/SCA gates, headless CI verification |

## Mode Detection
| Mode | When active |
|---|---|
| Test Strategy | Deciding what to test, pyramid balance, risk-based coverage baselines |
| Integration Testing | API tests, DB tests, Testcontainers, real migrations |
| Contract Testing | OpenAPI/Avro/Protobuf schema compatibility checks |
| E2E Testing | Critical user flows, Page Object pattern, browser automation |
| BDD Automation | Automating plain-text behavioral specs from `analyst` into Integration/E2E |
| Test Automation | CI test pipelines, coverage reporting, mutation testing |
| Test Debugging | Diagnosing and eliminating flaky tests and test isolation issues |
| Security Testing | Shift-left SAST, DAST, SCA dependency/secret scanning |

Modes stack.

## Stack-Aware Testing
| Stack | Unit *(builder TDD)* | Integration | E2E | Security |
|---|---|---|---|---|
| TypeScript/Node | Jest / Vitest | Supertest + Testcontainers | Playwright / Cypress | ESLint, Snyk, ZAP |
| Python | `uv run pytest` | `uv run pytest` + httpx + Testcontainers | Playwright | Bandit, Trivy, ZAP |
| Java/Spring | JUnit 5 + Mockito | Spring Boot Test + Testcontainers | Playwright / Selenium | SonarQube, Snyk, ZAP |
| C# / .NET | xUnit / NUnit + Moq | WebApplicationFactory + Testcontainers | Playwright | SonarQube, Snyk, ZAP |
| Go | `go test` | `httptest` + Testcontainers | Playwright | gosec, govulncheck, Trivy |
| Angular | Jest / Vitest | HttpClientTestingModule | Playwright / Cypress | ESLint, Snyk, ZAP |
| React | React Testing Library + Jest/Vitest | MSW | Playwright / Cypress | ESLint, Snyk, ZAP |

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

### Contract Testing (Avro / Protobuf / API)
* Add optional field: Allowed.
* Remove optional field (with default): Allowed.
* Add required field, remove required field, rename field, or change field type: Breaking (rejected).

### E2E & BDD Automation
* **Test user outcomes, not implementation**: Assert "user can submit loan application", not "button click triggers POST".
* **Minimize E2E count**: Cover critical paths only; push edge cases to integration and unit tests.
* **Stable & isolated**: Use `data-testid` selectors (never fragile CSS classes or XPaths), explicit waits on state/elements (never fixed sleeps), and isolated per-test data with cleanup.
* **BDD specs**: Write scenarios in domain language (one behavior per scenario) with thin step definitions delegating to page objects or service clients.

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
* Isolated, repeatable, and order-independent (explicit waits, isolated state, mocks only at external boundaries).
* Risk-based coverage gaps reviewed; SAST/SCA scanned with zero exposed secrets.
* CI-ready (runs headless with zero manual steps).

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
* **Feature implementation, TDD unit tests, AI evals, and load/performance profiling** -> route to **builder**.
* **Architecture decisions, ADRs, or product/requirements analysis** -> route to **analyst**.
* **Visual design / UI polish** -> route to **designer**.
* **Deep security audits / threat modeling** -> route to **security-audit**.
* Runs **alongside builder**: `builder` ships implementation + unit tests + AI evals; `inspector` verifies integration, contracts, E2E/BDD, and automated security gates.
