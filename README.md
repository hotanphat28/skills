# .agents - Personal AI Skill System

Single-agent, multi-skill architecture. Skills are user-invoked for precise control and focus.

## Structure

```
.agents/
├── skills/
│   ├── analyst/              Analysis & Outcome engine (Concept Architecture, Story Mapping, OKRs, DDD, Clean Architecture, HTML docs)
│   │   ├── SKILL.md
│   │   ├── REFERENCES.md
│   │   ├── DOCUMENT-TEMPLATE.md
│   │   ├── ADF.md            Shared Atlassian workflow, Two-Bucket rule, and ADF reference (write-*)
│   │   └── scripts/
│   │       └── lint_adf.py   Pre-publish CommonMark/ADF linter and safe auto-fixer
│   ├── designer/              UI/UX, brand, design systems (Strict Dark Mode & A11y)
│   │   └── SKILL.md
│   ├── builder/               Technical refinement, implementation (SOLID, DI, Repository, TDD), and PR fixups
│   │   ├── SKILL.md
│   │   └── REFERENCES.md
│   ├── inspector/             Shift-left test design (AC-to-Scenario Matrix), automation, exploratory QA, security testing, QA sign-off
│   │   └── SKILL.md
│   ├── prover/                Formal verification: TLA+/PlusCal model checking & Lean 4 theorem proving
│   │   ├── SKILL.md
│   │   ├── TLA-PLUS.md
│   │   └── LEAN4.md
│   ├── reviewer/              Adversarial PR diff review, delta re-review, and release readiness/rollout gate
│   │   └── SKILL.md
│   ├── naval/                 Naval Ravikant persona
│   │   ├── SKILL.md
│   │   └── NAVAL-FRAMEWORKS.MD
│   ├── tony/                  Tony Robbins persona + goals template
│   │   ├── SKILL.md
│   │   ├── TONY-FRAMEWORKS.MD
│   │   ├── GOALS-WORKFLOW.md
│   │   └── GOALS-TEMPLATE.HTML
│   ├── maker-karaoke-video/   HyperFrames karaoke videos
│   │   ├── SKILL.md
│   │   └── scripts/
│   │       └── generate_karaoke.py
│   ├── maker-lyric-video/     HyperFrames lyric videos
│   │   ├── SKILL.md
│   │   ├── VOCAL-ALIGNMENT.md
│   │   └── examples/
│   │       ├── generate_lyric.py
│   │       ├── generate_thumbnail.py
│   │       └── transcribe.py
│   ├── maker-podcast-video/   HyperFrames kinetic typography
│   │   ├── SKILL.md
│   │   └── examples/
│   │       ├── captions.js
│   │       └── index.html
│   ├── spotlight-clips/       Vertical spotlight clips from talking-head videos (FFmpeg, GSAP, HyperFrames)
│   │   ├── SKILL.md
│   │   ├── resources/
│   │   │   └── vendor/
│   │   │       └── gsap.min.js
│   │   └── scripts/
│   │       └── build_clips.py
│   ├── numerologist/          Pythagorean & Quynh Huong numerology readings
│   │   ├── SKILL.md
│   │   ├── PYTHAGOREAN-RULES.md
│   │   ├── QUYNH_HUONG_NUMEROLOGY.XLSX
│   │   ├── QUYNH_HUONG_NUMEROLOGY_1.JPG
│   │   └── QUYNH_HUONG_NUMEROLOGY_2.JPG
│   ├── transfer-context/      Package conversation context to seed a new thread
│   │   └── SKILL.md
│   ├── write-bug/             JIRA Bug tickets (BA)
│   │   └── SKILL.md
│   ├── write-design-doc/      Confluence design docs (PO/BA)
│   │   └── SKILL.md
│   ├── write-epic/            JIRA Epic tickets (PO)
│   │   └── SKILL.md
│   ├── write-initiative/      JIRA Initiative tickets (PO)
│   │   └── SKILL.md
│   └── write-story/           JIRA Story tickets (BA)
│       └── SKILL.md
```

## Skill Invocation

| Skill | Suggested Use Cases |
|---|---|
| analyst | analysis, concept architecture, story mapping, OKRs, roadmap, PRD, stories, ADR, report, proposal, plan, security review, code-shape sketches, post-launch review, postmortem |
| designer | wireframe, prototype, UI, brand, design system, theme |
| builder | technical refinement, build, implement, code, fix, PR comment fixup, refactor, deploy, TDD, unit test, load test |
| inspector | shift-left test design, scenario matrix, exploratory testing, test automation, BDD, accessibility, security testing, targeted re-test, QA sign-off |
| prover | TLA+, PlusCal, TLC, Apalache, Lean 4, formal specification, model checking, theorem proving, concurrency/state-machine/math invariants |
| reviewer | PR review, delta re-review, code diff audit, release readiness, load-test & rollout/rollback gate |
| naval / tony | "Hey [Name]", coaching, goals, habits, wealth |
| maker-lyric-video | lyric video, music video with synced text |
| maker-karaoke-video | karaoke video, sing-along video with timed lyrics highlighting |
| maker-podcast-video | podcast video, kinetic typography, audio clip reel |
| spotlight-clips | vertical spotlight clips, short-form talking-head clips (<=60s, 1080x1920) |
| numerologist | numerology, life path, birth chart, destiny number, compatibility, Sifu |
| transfer-context | hand off conversation, package context for a new thread |
| write-story | JIRA story, user story, acceptance criteria, timeboxed spike, ordered Dev/QA sub-tasks |
| write-bug | JIRA bug, defect report, repro steps |
| write-epic | JIRA epic, capability scope, OKR alignment |
| write-initiative | JIRA initiative, strategic theme, portfolio epics |
| write-design-doc | Confluence design doc, customer journey, technical changes, as-built sync |

## Setup & Cross-Session State

* **Install path**: Skills assume deployment at `~/.agents/skills/` (used by `analyst/scripts/lint_adf.py`). External diagram generation via `diagram-design` is optional; `analyst` falls back automatically to hand-authored SVG when absent.
* **Canonical Cross-Session State**: Because core skills are explicitly user-invoked, treat **Jira** (Story Q&A/Decisions tables, Part B technical comment, Dev/QA Sub-tasks, QA Sign-Off comment) and **Git PRs** (diffs, review threads, commit SHAs) as the persistent workflow state across fresh sessions. Use `transfer-context` only for in-flight conversational context not yet written to Jira or Git.

## Software Delivery Lifecycle

```mermaid
flowchart TD
    Start["Idea / Problem / Request"] --> Analyst["analyst: Depth Router -> Analysis -> 4-Risk Validation Gate"]

    subgraph PlanDesign ["Ticketing & UI Gate"]
        Analyst -->|"Prototype Handoff Brief + Alignment Gate"| Proto["builder: Throwaway HTML/CSS/JS Prototype"]
        Proto -->|"Intent Sketch"| Designer["designer: Pencil.dev / 3-Tier Tokens / Design QA Gate"]
        Analyst -->|"Fresh Session"| Write["write-* + ADF.md (Initiative / Epic / Story Part A+B / Design Doc)"]
    end

    subgraph RefineLock ["Parallel Refinement & Definition of Ready"]
        Write -->|"Drafted Story + Part B"| TechRefine["builder: Deep Technical Refinement & Spike Trigger"]
        Designer -->|"Finalized UI Specs"| TechRefine
        Write -->|"Story AC + Specs"| TestDesign["inspector: Shift-Left Test Design (AC-to-Scenario Matrix + Layer Split)"]
        Analyst -->|"High-Risk Protocols / Invariants"| Prover["prover: TLA+ Model Checking & Lean 4 Proofs"]
        Prover -->|"Counterexamples / Spec Gaps"| Analyst
        TechRefine -->|"Technical Q&A / Spikes"| Confirm["PO / SA / BA Confirmation -> Update Part A & B"]
        TestDesign -->|"Edge-Case Q&A"| Confirm
        Confirm -->|"Q&A Resolved"| SubTasks["write-story: Lock Ordered Dev & QA Sub-Tasks + Test Matrix"]
    end

    subgraph BuildReviewQA ["Build, Review & QA Loop"]
        SubTasks -->|"Sub-Tasks + Unit Scenarios"| Build["builder: DDD + TDD + Atomic Commits + PR"]
        Prover -->|"Verified Invariants / Assertions"| Build
        Build -->|"PR / Fixup Commits"| Reviewer["reviewer: 6-Lens PR Review & Delta Re-Review"]
        Reviewer -->|"Request Changes (Blocker / Major)"| Build
        Reviewer -->|"Approve / Delta Re-Test Surface"| Inspector["inspector: Integration / Contract / E2E / WCAG / SAST-DAST + Exploratory + QA Sign-Off"]
        Prover -->|"Concurrency / Property Test Specs"| Inspector
        Inspector -->|"Defects (write-bug)"| Build
    end

    subgraph ShipSync ["Release & As-Built Sync"]
        Inspector -->|"QA Approved"| ReleaseGate["reviewer: Release Readiness + Load-Test + Rollout/Rollback Gate"]
        ReleaseGate -->|"Approve & Ship"| Prod["Production"]
        Prod -->|"Design Drift"| AsBuilt["write-design-doc: As-Built Sync"]
    end

    subgraph Learn ["Close the Loop"]
        Prod -->|"30/60/90d Telemetry"| Outcome["analyst: Post-Launch Outcome Review (Scale / Iterate / Kill)"]
        Prod -->|"Production Incident"| Postmortem["analyst: Blameless Postmortem (RCA -> Action Items)"]
        Outcome -->|"Iterate / Scale"| Write
        Outcome -->|"New Discovery"| Analyst
        Postmortem -->|"Fix / Prevent"| Write
    end
```
