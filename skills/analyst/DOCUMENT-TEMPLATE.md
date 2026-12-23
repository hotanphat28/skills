# Document Template Library

## General Guidance
All generated documents MUST follow either a **Light** mode (linear, no tabs - only the Generic Card / Reference Table components that answer the ask) or the **Standard/Deep** 6-dimension tabbed structure:
1. **Context**: Problem/vision, scope, stakeholders, personas.
2. **Business**: Impact, metrics, cost-benefit, OKRs.
3. **Functional**: User flows, requirements, prototype handoff briefs, stories.
4. **Technical**: Architecture diagrams, data model, APIs, NFRs.
5. **Assessment**: Findings, scorecard, risks, tech debt.
6. **Action**: Roadmap, next steps, migration plan, decisions.

## Tab → Component Mapping (fixed, do not reorder)
Assign analysis output to tabs using this table, in the listed top-to-bottom order. This is the single source of truth for placement: only fall back to freely choosing a component for content that genuinely fits none of these rows.

* **Above the tabs (always in Standard/Deep)**: Render the **Hero Section** followed by the **Executive Summary / Decision Banner** so stakeholders immediately see the recommendation, decision needed, 4-Risk status, and top risk without clicking through tabs.

| Tab | Content (in order) | Component |
|---|---|---|
| Context | Problem/vision, scope | Generic Card |
| Context | Concept Architecture Mapping (4 layers) | Concept Architecture Card |
| Context | Personas, empathy map, stakeholders | Generic Card (one per persona/stakeholder group) |
| Business | Solution options comparison (2 to 3 options) | Reference Table |
| Business | Hypothesis, OKRs/metrics | Generic Card |
| Business | Cost-benefit, WSJF (if calculated) | Reference Table |
| Functional | User journey map, user story map (with OKR traceability) | Diagram Container or Generic Card |
| Functional | Requirements, plain-English acceptance criteria, business rules/edge cases, state lifecycle | Generic Card or Reference Table |
| Functional | Prototype Handoff Brief (per screen) | Prototype Handoff Brief Container |
| Technical | Bounded contexts, subdomain classification, context map, measurable NFRs, ubiquitous language glossary | Generic Card or Reference Table |
| Technical | Fit-for-purpose diagrams (Flowchart/State, Sequence, C4/Component, AS-IS/TO-BE; specialized diagrams if requested) | Diagram Container |
| Technical | ADRs | ADR / Collapsible Details (fields per `REFERENCES.md` ADR Template) |
| Assessment | Gap analysis (AS-IS vs TO-BE summary), change-surface tech debt grades | Generic Card or Reference Table |
| Assessment | Constraint mapping, assumption mapping, risks | Reference Table |
| Assessment | Validation Gate rationale (SVPG 4 Risks: Value, Usability, Feasibility, Viability) | Generic Card |
| Action | Roadmap, migration plan, next steps, decisions | Generic Card or Reference Table |

Use this fixed order and tab assignment on every run so the same analysis inputs always produce the same document layout.

## 1. Base HTML Shell
Use this shell as the foundation for the document. Insert the generated content inside `<main class="wrap">`.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Document Title</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #3B82F6;
            --bg-dark: #1E293B;
            --surface: #FFFFFF;
            --border: #DDDDDD;
            --text: #1E293B;
            --muted: #777777;
            --radius: 8px;
        }
        body { font-family: 'Inter', sans-serif; background: #F8FAFC; color: var(--text); line-height: 1.6; padding: 40px; }
        .wrap { max-width: 1200px; margin: 0 auto; background: var(--surface); border-radius: var(--radius); padding: 40px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }
        h1, h2, h3 { color: var(--bg-dark); }
        .tabs { display: flex; gap: 8px; margin-bottom: 24px; border-bottom: 1px solid var(--border); padding-bottom: 12px; flex-wrap: wrap; }
        .tab { padding: 8px 16px; border: 1px solid var(--border); border-radius: 20px; cursor: pointer; background: var(--surface); font-weight: 500; transition: all 0.2s; }
        .tab:hover { border-color: var(--bg-dark); }
        .tab.active { background: var(--bg-dark); color: white; border-color: var(--bg-dark); }
        .panel { display: none; }
        .panel.on { display: block; animation: fadeIn 0.3s; }
        body.show-all .panel { display: block; margin-bottom: 32px; }
        .panel-print-title { display: none; margin: 24px 0 12px; padding-bottom: 8px; border-bottom: 2px solid var(--bg-dark); }
        body.show-all .panel-print-title { display: block; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        
        .exec-banner { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; background: #F8FAFC; border: 1px solid var(--border); border-left: 4px solid var(--primary); border-radius: var(--radius); padding: 20px; margin-bottom: 24px; }
        .exec-banner-item strong { display: block; font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); margin-bottom: 4px; }
        .exec-banner-item span { font-size: 14px; color: var(--text); }
        .card { border: 1px solid var(--border); border-radius: var(--radius); padding: 24px; margin-bottom: 24px; background: var(--surface); box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
        .ref-table { width: 100%; border-collapse: collapse; margin-bottom: 20px; font-size: 14px; }
        .ref-table th, .ref-table td { border: 1px solid var(--border); padding: 12px; text-align: left; }
        .ref-table th { background: #F1F5F9; color: var(--bg-dark); }
        .mock-ui { border: 2px dashed var(--border); padding: 24px; background: #FAFAFA; border-radius: var(--radius); margin-top: 16px; }
        details { border: 1px solid var(--border); padding: 16px; border-radius: var(--radius); margin-bottom: 16px; background: var(--surface); }
        summary { font-weight: 600; cursor: pointer; color: var(--bg-dark); }
        @media print {
            body { background: white; padding: 0; }
            .wrap { box-shadow: none; padding: 0; max-width: none; }
            .tabs { display: none; }
            .panel { display: block !important; page-break-inside: avoid; margin-bottom: 24px; }
            .panel-print-title { display: block !important; }
        }
    </style>
</head>
<body>
    <main class="wrap">
        <!-- HEADER / HERO GOES HERE -->

        <!-- EXECUTIVE SUMMARY / DECISION BANNER GOES HERE -->
        
        <!-- TABS NAV GOES HERE -->

        <!-- PANELS GO HERE -->
    </main>

    <script>
        function go(id) {
            document.body.classList.remove('show-all');
            document.querySelectorAll('.panel').forEach(p => p.classList.remove('on'));
            document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
            document.getElementById('p-' + id).classList.add('on');
            document.getElementById('btn-' + id).classList.add('active');
        }
        function toggleAll() {
            const isAll = document.body.classList.toggle('show-all');
            document.querySelectorAll('.tab').forEach(b => b.classList.remove('active'));
            const btn = document.getElementById('btn-all');
            if (isAll) {
                btn.classList.add('active');
            } else {
                go('context');
            }
        }
    </script>
</body>
</html>
```

## 2. Component Snippets

### Hero Section
```html
<div style="margin-bottom: 24px; padding-bottom: 20px; border-bottom: 1px solid var(--border);">
    <span style="background: var(--primary); color: white; padding: 4px 12px; border-radius: 4px; font-size: 12px; font-weight: 600; text-transform: uppercase;">{{TOPIC_CHIP}}</span>
    <h1 style="font-size: 36px; margin: 16px 0 8px; letter-spacing: -0.02em;">{{TITLE}}</h1>
    <p style="color: var(--muted); font-size: 18px; max-width: 800px;">{{DESCRIPTION}}</p>
</div>
```

### Executive Summary / Decision Banner
```html
<div class="exec-banner">
    <div class="exec-banner-item">
        <strong>Recommendation (BLUF)</strong>
        <span>{{RECOMMENDATION_BLUF}}</span>
    </div>
    <div class="exec-banner-item">
        <strong>Decision Needed</strong>
        <span>{{DECISION_ASK_OWNER_DEADLINE}}</span>
    </div>
    <div class="exec-banner-item">
        <strong>4-Risk Gate Status</strong>
        <span>{{FOUR_RISK_STATUS}}</span>
    </div>
    <div class="exec-banner-item">
        <strong>Top Risk</strong>
        <span>{{TOP_RISK}}</span>
    </div>
</div>
```

### Tabs Navigation
```html
<nav class="tabs">
    <button id="btn-context" class="tab active" onclick="go('context')">Context</button>
    <button id="btn-business" class="tab" onclick="go('business')">Business</button>
    <button id="btn-functional" class="tab" onclick="go('functional')">Functional</button>
    <button id="btn-technical" class="tab" onclick="go('technical')">Technical</button>
    <button id="btn-assessment" class="tab" onclick="go('assessment')">Assessment</button>
    <button id="btn-action" class="tab" onclick="go('action')">Action</button>
    <button id="btn-all" class="tab" style="margin-left: auto;" onclick="toggleAll()">Show All / Print View</button>
</nav>
```

### Panel Shell
```html
<section id="p-context" class="panel on">
    <h2 class="panel-print-title">Context</h2>
    <!-- Card components go here -->
</section>
<!-- Repeat for other 5 panels, removing 'on' class from the rest and changing the ID and print title -->
```

### Generic Card
```html
<div class="card">
    <h3 style="margin-top: 0; margin-bottom: 12px; font-size: 20px;">{{CARD_TITLE}}</h3>
    <p style="color: var(--muted);">{{CARD_CONTENT}}</p>
</div>
```

### Concept Architecture Card
```html
<div class="card">
    <h3 style="margin-top: 0; margin-bottom: 16px; font-size: 20px;">Concept Architecture</h3>
    <div style="display: flex; flex-direction: column; gap: 12px;">
        <div style="padding: 16px; border-left: 4px solid var(--primary); background: #FAFAFA; border-radius: 0 var(--radius) var(--radius) 0;">
            <strong style="color: var(--bg-dark); display: block; margin-bottom: 4px;">Foundation (The Why)</strong>
            <span style="color: var(--muted); font-size: 14px;">{{VALUE_PROP_AND_HYPOTHESIS}}</span>
        </div>
        <div style="padding: 16px; border-left: 4px solid #10B981; background: #FAFAFA; border-radius: 0 var(--radius) var(--radius) 0;">
            <strong style="color: var(--bg-dark); display: block; margin-bottom: 4px;">Framework (The What)</strong>
            <span style="color: var(--muted); font-size: 14px;">{{DOMAIN_MODELS_AND_ENTITIES}}</span>
        </div>
        <div style="padding: 16px; border-left: 4px solid #F59E0B; background: #FAFAFA; border-radius: 0 var(--radius) var(--radius) 0;">
            <strong style="color: var(--bg-dark); display: block; margin-bottom: 4px;">Plumbing & Wiring (Logic & Flow)</strong>
            <span style="color: var(--muted); font-size: 14px;">{{BUSINESS_RULES_AND_JOURNEYS}}</span>
        </div>
        <div style="padding: 16px; border-left: 4px solid #8B5CF6; background: #FAFAFA; border-radius: 0 var(--radius) var(--radius) 0;">
            <strong style="color: var(--bg-dark); display: block; margin-bottom: 4px;">Facade & Interior (The Experience)</strong>
            <span style="color: var(--muted); font-size: 14px;">{{UI_UX_AND_TOUCHPOINTS}}</span>
        </div>
    </div>
</div>
```

### Reference Table
```html
<table class="ref-table">
    <thead>
        <tr>
            <th>{{Header 1}}</th>
            <th>{{Header 2}}</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>{{Data 1}}</td>
            <td>{{Data 2}}</td>
        </tr>
    </tbody>
</table>
```

### Prototype Handoff Brief Container
```html
<div class="card">
    <h3 style="margin-top: 0;">Prototype Handoff Brief: {{SCREEN_NAME}}</h3>
    <div class="mock-ui">
        <!-- This is a written brief for builder to build; do NOT render the actual UI here -->
        <p><strong>Purpose:</strong> {{SCREEN_PURPOSE}}</p>
        <p><strong>States:</strong> {{STATES_LIST}} (e.g., empty, loading, populated, error)</p>
        <p><strong>Interactions / JS behavior:</strong> {{INTERACTION_BEHAVIOR}} (what happens on click, submit, hover, validation, etc., precise enough to build without further clarification)</p>
        <p><strong>Inputs & validation:</strong> {{INPUTS_AND_VALIDATION}}</p>
        <p><strong>Data shape:</strong> {{DATA_SHAPE}}</p>
        <p><strong>Edge cases:</strong> {{EDGE_CASES}}</p>
        <p><strong>Layout notes:</strong> {{ROUGH_LAYOUT_NOTES}} (optional: bullet list of regions/hierarchy, not a built mockup)</p>
    </div>
</div>
```

### Diagram Container
During Pass 1 (`analyst`), emit the Diagram Brief placeholder below so `diagram-design` can read the exact inputs in Pass 2 and Pass 3 can replace it with the exported `<svg>`:
```html
<div class="card" data-diagram-slug="{{DIAGRAM_SLUG}}">
    <h3 style="margin-top: 0;">Diagram: {{DIAGRAM_TITLE}}</h3>
    <div style="background: #FAFAFA; padding: 24px; border-radius: var(--radius); text-align: center;">
        <!-- DIAGRAM_PLACEHOLDER: {{DIAGRAM_SLUG}}
        Type: {{DIAGRAM_TYPE}} (e.g., Flowchart | State | Sequence | C4 | Component)
        Actors/Nodes: {{ACTORS_OR_NODES}}
        Flow: {{FLOW_STEPS}}
        Edge Cases: {{EDGE_CASES}}
        -->
        {{DIAGRAM_CONTENT}}
    </div>
</div>
```

### ADR / Collapsible Details
Fields must match `REFERENCES.md`'s ADR Template exactly (Status, Date, Deciders, Context, Decision, Rationale, Alternatives Considered, Consequences): do not use a shortened field set.
```html
<details>
    <summary>ADR-{{ID}}: {{DECISION_TITLE}}</summary>
    <div style="padding-top: 16px; font-size: 14px;">
        <p><strong>Status:</strong> {{STATUS}}</p>
        <p><strong>Date:</strong> {{DATE}}</p>
        <p><strong>Deciders:</strong> {{DECIDERS}}</p>
        <p><strong>Context:</strong> {{CONTEXT}}</p>
        <p><strong>Decision:</strong> {{DECISION}}</p>
        <p><strong>Rationale:</strong> {{RATIONALE}}</p>
        <p><strong>Alternatives Considered:</strong> {{ALTERNATIVES}}</p>
        <p><strong>Consequences:</strong> {{CONSEQUENCES}}</p>
    </div>
</details>
```
