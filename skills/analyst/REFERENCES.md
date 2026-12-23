# Analyst References

On-demand templates, architectural rubrics, AI guardrails, and diagram rules for `analyst`.

## 1. Discovery Methods

### Empathy Mapping (10 min exercise)
Fill out this template for each primary persona:

| Quadrant | Prompt |
|---|---|
| **Says** | Direct quotes or paraphrases from user interviews, support tickets, feedback |
| **Thinks** | What occupies their mind? What worries them? What are their unspoken goals? |
| **Does** | Observable actions, workarounds, current steps they take |
| **Feels** | Emotional state: frustrated, anxious, confident, overwhelmed? |
| **Pain points** | Top 3 frustrations with the current experience |
| **Gains** | What would delight them? What does "success" look like for them? |

If no real user data exists yet, explicitly mark the empathy map as **assumption-based** and recommend validation methods (user interviews, survey, observation session).

### "How Might We" (HMW) Framing
Convert each pain point into a "How Might We" question to open solution space:
* Pain point: "Users abandon the form at step 3" -> HMW: "How might we reduce friction in the application process so users complete it in one sitting?"
* Generate 3 to 5 HMW questions per persona. These become the design brief for ideation.

### User Journey Mapping
Map the end-to-end experience (not just the system flow):
1. **Stages**: Awareness -> Consideration -> Onboarding -> Usage -> Support -> Renewal/Exit.
2. **Per stage**: What the user does, thinks, feels, and which touchpoints they interact with.
3. **Moments of truth**: Identify where the experience breaks or delights.
4. **Pain points and opportunities**: Mark directly on the journey.

### Problem Framing (Solution Options & Hypothesis)
Before committing to one solution, compare at least 2 to 3 product/functional options (including a minimal-scope or non-code option):

| Option | Expected Impact | Effort & Risk | Why Chosen / Rejected |
|---|---|---|---|
| Option A (Minimal / Non-code) | ... | ... | ... |
| Option B (Recommended) | ... | ... | ... |
| Option C (Full / Alternative) | ... | ... | ... |

Then write the core hypothesis for the chosen option:
> "We believe that **[target persona]** has a problem with **[pain point]** when trying to **[job-to-be-done]**. If we build **[chosen option]**, we expect **[measurable outcome]** which we will validate by **[metric/signal]**."

### Business Context Checklist
* **Lifecycle**: Greenfield (new) or Brownfield (enhancement)?
* **Problem & User**: Core problem and primary persona (pull from empathy map).
* **JTBD**: What job is the user hiring this product/feature to do?
* **Success Criteria**: What OKR or North Star Metric does this serve? How will success be measured in 30/60/90 days?
* **Stakeholder Map**: Who has decision power, who is impacted, who needs to be informed?
* **Cost of Inaction**: What happens if we do nothing (quantify where possible: lost revenue, churn rate, support cost)?

### OKR Drafting Template (If Missing)
If the user lacks a defined OKR for the initiative, `**[Product Owner]**` drafts one:
* **Objective**: Qualitative, inspirational statement of intent (e.g., "Provide a frictionless onboarding experience").
* **Key Results (3 to 5 max)**: Quantitative metrics formatted as "Increase/Decrease [metric] from X to Y." (e.g., "Decrease onboarding drop-off rate from 40% to 15%").

### Value Quantification & Baseline Sourcing
Ground all `X to Y` targets, Cost of Inaction, and Business Outcomes in real evidence rather than invented percentages (aligned with Scrum.org Evidence-Based Management and Continuous Discovery Habits):
* **Measure Outcomes, Not Just Outputs**: Distinguish **Outputs** (features shipped) from **Product Outcomes** (observable user behavior/capability change, e.g., EBM Current Value / Time-to-Market) and **Business Impacts** (revenue, churn, ops cost).
* **Formula (`Baseline x Volume`)**: Express operational value transparently so stakeholders can inspect the math (e.g., `(12 mins manual task) x (300 loans/month) = 60 hours/month saved`).
* **4 Grounded Baseline Sources**:
  1. **Time-and-Motion Baseline**: Observe or interview an ops user/consultant for current task duration x monthly volume (Opportunity Sizing: how many users affected and how often).
  2. **Support & Incident Logs**: Count the last 90 days of bugs, production incidents, or manual reconciliation tickets (EBM Ability-to-Innovate: Defect Trends / Production Incident Count).
  3. **Cycle-Time Timestamps**: Measure current elapsed duration from system/process logs (EBM Time-to-Market: Customer Cycle Time / Lead Time).
  4. **Commercial / Deal Blockers**: Tie missing capability to specific unblocked deals, pilot go-lives, or monthly Cost of Delay (revenue or savings delayed per unit of time).
* **Assumption Rule**: If no baseline data exists yet, explicitly label the metric as **assumption-based** and add a pre-development discovery task to capture the baseline (never fabricate precision).

### WSJF (Weighted Shortest Job First) - On-Demand
Use WSJF to quantitatively rank competing Epics or Initiatives:
* **Cost of Delay (CoD)** = User/Business Value + Time Criticality + Risk Reduction/Opportunity Enablement (Fibonacci scale: 1, 2, 3, 5, 8, 13, 20).
* **Job Size** = Estimated effort/complexity (Fibonacci scale).
* **WSJF Score** = Cost of Delay / Job Size. Highest score wins.

### User Story Mapping
Translate the User Journey into actionable execution slices:
1. **The Backbone (Activities)**: High-level chronological steps the user takes to achieve a goal (left to right).
2. **The Body (Tasks/Stories)**: Specific actions or features required per activity (vertically below the backbone, prioritized top to bottom).
3. **Slicing (Releases & MoSCoW)**: Draw horizontal lines to group tasks into releases:
   * **Must Have** (Slice 1 / MVP): Non-negotiable for release.
   * **Should Have** (Slice 2): Important, not strictly required for launch.
   * **Could Have** (Slice 3): Nice to have if time permits.
   * **Won't Have** (Excluded): Explicitly out of scope for now.

### Validation Gate Question Bank (SVPG 4 Risks)
* **Value (`**[Product Owner]**` / `**[Business Analyst]**`)**:
  * "Will real users want or adopt this?" Point to evidence (quotes, data, empathy maps); if none exists, flag as assumption-based and recommend validation (prototype test, survey, concierge MVP).
  * "Are we solving the most painful problem, or just the most obvious one?"
* **Usability (`**[Business Analyst]**`)**:
  * "Can users figure out how to complete the core task without training or workarounds?"
  * "Does the user journey improve meaningfully, and where are the highest-friction interactions or accessibility gaps?"
* **Feasibility (`**[Solution Architect]**`)**:
  * "Can we build, operate, and maintain this with our current stack and team capacity?"
  * "Do we really need a new service, or can existing infrastructure handle it?"
  * "What is the simplest architecture that solves the validated problem?"
* **Viability (`**[Product Owner]**`)**:
  * "Why do this at all? What happens if we don't?"
  * "Is there a cheaper or simpler alternative that delivers 80% of the value?"
  * "Does this work for the business (ROI, legal, regulatory/compliance, security/PII, support, and GTM readiness)?"
* **Inversion Check (all personas)**:
  * *"What would guarantee this fails catastrophically?"* Each persona lists the top failure mode for their lens (e.g., zero adoption, confusing UX, infra bottleneck, compliance blocker). Feed these directly into the Risks / Impact section.

## 2. Architect Mode

### Reverse Engineering Process
1. **Reconnaissance**: Project type, language, framework, config, directory structure.
2. **Structural Analysis**: Bounded contexts, subdomain classification (Core/Supporting/Generic), context map (Upstream/Downstream, ACL, OHS), domain aggregates, entities, value objects, component inventory, dependency graph, layer architecture, entry points.
3. **Behavioral Analysis**: Data flow, integration points, error handling, state management.
4. **Quality Assessment**: Change-surface risk, hotspot churn x complexity, meaningful test confidence, security, performance.
5. **Tech Debt Scoring**: Grade each dimension A through F below, focused on impact to the target change surface.

### Tech Debt Grading (A-F, Change-Surface Focused)
Anchor scores on **hotspot churn x complexity**, **lead time**, and **change failure risk** on the code touched by this initiative (not raw coverage percentages alone):

| Grade | Meaning |
|---|---|
| **A** | Clean, well-bounded, fast and safe to change |
| **B** | Minor friction; localized cleanup only |
| **C** | Strained boundaries or hotspots slowing delivery; targeted refactor needed |
| **D** | High change-failure risk or tight coupling; strangler/isolation required before major work |
| **F** | Unmaintainable or critical security/operational hazard; rewrite or replace |

| Dimension | A (Clean) | C (Strained) | F (Rewrite / Replace) |
|---|---|---|---|
| Architecture | Clear bounded contexts, SRP, inward dependencies | Muddled boundaries, domain logic leaking | Big ball of mud, tangled coupling |
| Code & Hotspots | Low churn-complexity hotspots, consistent idioms | Repeated edits in complex modules, duplication | Fragile hotspots where every change breaks unrelated flows |
| Security | OWASP compliant, least privilege, PII protected | Missing authz/validation on some endpoints | Exposed credentials or systemic auth/data flaws |
| Performance | Meets SLOs, monitored, predictable latency | Bottlenecks under peak load, sparse telemetry | Unusable at target scale |
| Verification | Fast, reliable tests catching regressions on critical paths | Flaky or shallow tests; manual QA needed to ship safely | No automated safety net |
| Docs & Contracts | Current API/schema contracts and ADRs | Outdated docs, tribal knowledge | No contracts or docs |
| Dependencies | Supported, minimal, patched | Major versions behind, upgrade friction | Abandoned or vulnerable deps |
| DevOps & Delivery | Automated CI/CD, IaC, fast safe rollback | Basic CI, manual deploy/rollback steps | No automation, high deployment risk |

**Overall grade:** Weighted average. Architecture and Security are weighted 2x.

### Target Architecture Principles
* **Clean Architecture**: For TO-BE states or new services, isolate the domain from infrastructure so dependencies point inward.

### ADR Template
```markdown
## ADR-[N]: [Descriptive Title]
**Status:** Proposed | Accepted | Deprecated | Superseded by ADR-[M]
**Date:** [YYYY-MM-DD]
**Deciders:** [Names/roles]

### Context
Problem, forces, constraints

### Decision
What change are we making?

### Rationale
Why? What evidence?

### Alternatives Considered
| Option | Pros | Cons | Why rejected |

### Consequences
Positive: [...] | Negative: [...] | Risks: [...]
```

### Migration Planning & Strangler Fig
* **Flow**: Document AS-IS -> Define TO-BE (ADRs) -> Map Gap -> Sequence -> Strangler Boundary -> Execute -> Decommission.
* **Sequencing Criteria (priority order)**:
  1. Risk (riskiest parts early)
  2. Value (highest business value first)
  3. Coupling (least-coupled components first)
  4. Data (data models before business logic)
  5. Dependencies (bottom-up: shared libs -> core -> edge)
* **Strangler Fig Pattern**: Place a proxy in front of legacy -> route new features to new code -> gradually migrate existing capabilities -> decommission old.

## 3. AI Analysis Guardrails

Apply these checks during the Validation Gate whenever a feature involves AI, LLMs, or Machine Learning:
* **Viability (`**[Product Owner]**`)**:
  * **Offline Eval Harness**: Define a golden dataset and concrete pass thresholds (accuracy, faithfulness, refusal rate) before launch.
  * **LLM Security (OWASP LLM Top 10)**: Assess prompt injection, indirect injection via retrieved docs, PII/data exfiltration, and least-privilege tool permissions.
  * **Production Drift & Regression Monitoring**: Track quality, latency, token cost, and fallback rates across model/prompt updates.
* **Mandatory AI ADR**: Any AI feature MUST produce an ADR selecting the model, justifying unit cost, defining the privacy/security boundary, and specifying the offline/online evaluation strategy.

## 4. Diagrams (Single Source of Truth)

### Fit-for-Purpose Diagram Selection
When a step or Gap Analysis (including AS-IS vs TO-BE architecture comparisons for Greenfield or Brownfield) calls for diagrams, select the **1 to 2 diagrams** that best explain the change rather than forcing redundant views:
* **Logic & Lifecycles**: **Flowchart** (decision trees and edge cases) or **State Diagram** (entity statuses, valid transitions, guards).
* **Cross-Service Runtime Flows**: **Sequence Diagram** (request/event choreography across actors, services, and error paths).
* **Architecture & Boundaries**: **C4 Context / Container Diagram** or **Component Diagram** (bounded contexts, external integrations, AS-IS vs TO-BE topology).
* **Specialized (on explicit request)**: **BPMN Diagram** (business process swimlanes), **Data Flow Diagram** (data/PII movement across stores), or **Domain Model** (entities and relationships).

### Unified Tool Fallback Chain
1. **Default**: Read the `diagram-design` skill's `SKILL.md` (plus the matching `references/type-*.md` and `references/export.md`) before generating any diagram. Load the target brand profile (e.g., `akkuro` or `topicus`), generate the diagram `.html`, and export `.svg` via `scripts/export_svg.py`.
2. **If `diagram-design` cannot represent the diagram**: Fall back to hand-authored SVG embedded in HTML matching the document/brand theme **only** when `diagram-design` has no matching visual type or `export_svg.py` fails, and state the specific blocker.
3. **If hand-authored SVG also cannot represent the diagram**: Stop and ask the user how to proceed.

### Theming & Placement
* All diagrams MUST match the HTML document or product brand theme (colors and fonts).
* In 6-tab HTML reports, embed all diagrams (including AS-IS/TO-BE comparisons) in the **Technical** tab per `DOCUMENT-TEMPLATE.md`.

## 5. Post-Launch Outcome Review and Blameless Postmortem

### Post-Launch Outcome Review (30 / 60 / 90 Days)
Close the discovery loop by comparing production telemetry against the original Hypothesis and OKRs:

| Metric / Key Result | Baseline | Target | Actual (30/60/90d) | Status |
|---|---|---|---|---|
| [Primary product outcome] | [X] | [Y] | [Observed] | Met / Partial / Missed |

* **Decision (`Scale` | `Iterate` | `Kill`)**: State one explicit decision backed by the observed evidence.
* **Key Learnings**: What assumptions held, what surprised us, and what changed in user behavior?
* **Next Actions**: Route approved iterations or cleanup to `write-story`, `write-epic`, or a new Analysis cycle.

### Blameless Postmortem (Production Incidents)
Focus on systemic causes and safeguards, never individual blame:
* **Summary & Impact**: Severity, duration, affected users/flows, and business impact.
* **Timeline (UTC)**: Detection -> triage -> mitigation -> full recovery.
* **Root Cause & Contributing Factors**: Technical root cause plus process, monitoring, or design gaps.
* **What Worked / What Didn't**: Detection speed, rollback effectiveness, runbooks, communication.
* **Action Items**: Concrete preventative tasks (owner, target date, priority) routed to `write-bug` / `write-story`.
