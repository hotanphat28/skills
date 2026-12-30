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
│   │   └── ADF.md            Shared Atlassian workflow, Two-Bucket rule, and ADF reference (write-*)
│   ├── designer/              UI/UX, brand, design systems (Strict Dark Mode & A11y)
│   │   └── SKILL.md
│   ├── builder/               Implementation (scope-routed SOLID, DI, Repository, TDD)
│   │   ├── SKILL.md
│   │   └── REFERENCES.md
│   ├── inspector/             Testing strategy, integration/contract/E2E automation, security testing
│   │   └── SKILL.md
│   ├── prover/                Formal verification: TLA+/PlusCal model checking & Lean 4 theorem proving
│   │   ├── SKILL.md
│   │   ├── TLA-PLUS.md
│   │   └── LEAN4.md
│   ├── reviewer/              Adversarial PR diff review and release readiness gate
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
| builder | build, implement, code, fix, refactor, deploy, TDD, unit test |
| inspector | test, coverage, BDD, test automation, security testing, vulnerabilities |
| prover | TLA+, PlusCal, TLC, Apalache, Lean 4, formal specification, model checking, theorem proving, concurrency/state-machine/math invariants |
| reviewer | PR review, code diff audit, release readiness, go-live and rollback gate |
| naval / tony | "Hey [Name]", coaching, goals, habits, wealth |
| maker-lyric-video | lyric video, music video with synced text |
| maker-karaoke-video | karaoke video, sing-along video with timed lyrics highlighting |
| maker-podcast-video | podcast video, kinetic typography, audio clip reel |
| spotlight-clips | vertical spotlight clips, short-form talking-head clips (<=60s, 1080x1920) |
| numerologist | numerology, life path, birth chart, destiny number, compatibility, Sifu |
| transfer-context | hand off conversation, package context for a new thread |
| write-story | JIRA story, user story, acceptance criteria, sub-tasks |
| write-bug | JIRA bug, defect report, repro steps |
| write-epic | JIRA epic, capability scope, OKR alignment |
| write-initiative | JIRA initiative, strategic theme, portfolio epics |
| write-design-doc | Confluence design doc, customer journey, technical changes |

## Software Delivery Lifecycle

```mermaid
flowchart TD
    Start["Idea / Problem / Request"] --> Analyst["analyst: Depth Router -> Analysis -> 4-Risk Validation Gate"]

    subgraph PlanDesign ["Design & Work Tracking"]
        Analyst -->|"Prototype Handoff Brief + Alignment Gate"| Proto["builder: Throwaway HTML/CSS/JS Prototype"]
        Proto -->|"Intent Sketch"| Designer["designer: Pencil.dev / 3-Tier Tokens / Design QA Gate"]
        Analyst -->|"Fresh Session"| Write["write-* + ADF.md (Initiative / Epic / Story / Bug / Design Doc)"]
    end

    subgraph BuildVerify ["Build & Verify"]
        Designer -->|"Finalized UI Specs"| Build["builder: Scope Router -> DDD + TDD + Unit Tests + AI Evals"]
        Analyst -->|"ADRs & Behavioral Specs"| Build
        Analyst -->|"High-Risk Protocols / Invariants"| Prover["prover: TLA+ Model Checking & Lean 4 Proofs"]
        Prover -->|"Counterexamples / Spec Gaps"| Analyst
        Prover -->|"Verified Invariants / Assertions"| Build
        Prover -->|"Concurrency / Property Test Specs"| Inspector
        Write -->|"Approved Tickets"| Build
        Build -->|"Code + Unit Tests"| Inspector["inspector: Integration / Contract / E2E / WCAG 2.2 AA / SAST-DAST"]
        Inspector -->|"Defects / Flaky Root Cause"| Build
    end

    subgraph ReviewShip ["Independent Review & Go-Live"]
        Build -->|"PR / Diff"| Reviewer["reviewer: 6-Lens PR Review + Release Readiness Gate"]
        Inspector -->|"QA Verified"| Reviewer
        Reviewer -->|"Request Changes (Blocker / Major)"| Build
        Reviewer -->|"Missing Test Coverage"| Inspector
        Reviewer -->|"Approve & Ship"| Prod["Production"]
    end

    subgraph Learn ["Close the Loop"]
        Prod -->|"30/60/90d Telemetry"| Outcome["analyst: Post-Launch Outcome Review (Scale / Iterate / Kill)"]
        Prod -->|"Production Incident"| Postmortem["analyst: Blameless Postmortem (RCA -> Action Items)"]
        Outcome -->|"Iterate / Scale"| Write
        Outcome -->|"New Discovery"| Analyst
        Postmortem -->|"Fix / Prevent"| Write
    end
```
