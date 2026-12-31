# Atlassian Document Format (ADF) and Shared Write Contract

Single source of truth for `write-story`, `write-bug`, `write-epic`, `write-initiative`, and `write-design-doc`. Do not restate this content inside those skills; point here instead.

## Shared Workflow
1. **Mode**: Confirm **Verify** (check existing content against the template), **Create** (draft new), or **Edit** (update existing).
2. **Intake**: Confirm the target JIRA project key (or Confluence space key and parent page) and gather required context and parent/child links.
3. **Fetch (Verify/Edit only)**: Pull current content and compare sections against the skill's template; list what is missing, misordered, or non-standard.
4. **Draft**: Apply the Two-Bucket Rule (where applicable) and CommonMark/ADF rules below.
5. **Self-review**: Confirm all required sections are filled, no sentence restates another, and every item in the **Pre-Publish Checklist** passes. Run `uv run ~/.agents/skills/analyst/scripts/lint_adf.py - --mode <description|comment|confluence> [--title "<title>"]` against each draft (Part A, Part B, or Confluence page) and resolve all `ERROR` items before presenting.
6. **Publish gate**: Present the full draft (both Part A and Part B when the Two-Bucket Rule applies, or the diff for Verify/Edit) and get explicit approval. Never call a Jira or Confluence write tool before approval, and never overwrite a published item without fresh preview and approval. For **Edit**, if the existing body is non-empty, ask whether to preserve it as a comment before overwriting.
7. **Execute**: Call the available Jira or Confluence MCP tools to create/update the item and link parent/child items.
8. **Technical comment (when Part B exists)**: Post the approved Part B as a Jira comment on the ticket.
9. **Verify echo**: Inspect the returned (or re-fetched) `description` and `comments` from the API response. Confirm headings converted properly (in Jira wiki echo: `h2.`, not trapped inside `{quote}`), lists are intact (note: Jira API echoes flatten nested list depth to plain text, so confirm complex nesting in the rendered UI if needed), and there are no stray asterisks (`\*` or `**`) or unrendered markdown.
10. **Confirm**: Report the key/URL and a one-line summary of what changed.

## Two-Bucket Rule (Part A vs Part B)
Applies to `write-story`, `write-bug`, and `write-epic` only (does not apply to `write-initiative` or `write-design-doc`):
* **Part A (Ticket Description)**: Use the target skill's template in plain domain language (Ubiquitous Language) for business, functional, and generic stakeholders. Describe user value, functional behavior, observable symptoms/outcomes, functional preconditions (user role, account/data state, starting screen), UX/Figma links, and deterministic steps. Omit all code identifiers (class/method/file names, endpoints, DB tables, repo names, enum constants), stack traces, and architecture/implementation details.
* **Part B (Technical Comment, when applicable)**: Place all technical context here instead of in the description (architecture notes, file-level refinement plan, affected services, APIs, schemas, confirmed root-cause pointers, logs/stack traces, code references). Whenever testing requires technical pre-configuration, include concrete **testing configuration examples** (feature flags, tenant/system settings, sample JSON/XML payloads, or seed-data setup steps).
* **Canonical Cross-Session State**: Treat Jira (Story Q&A/Decisions tables in Part A, Part B technical comment, Dev/QA Sub-tasks, and `inspector` QA Sign-Off comments) together with the Git PR as the single persistent workflow state across fresh sessions. Update Part A when confirmed refinement answers change functional scope or rules, and use Jira Sub-tasks or plain `*` bullets instead of `- [ ]` checklists.

## CommonMark / ADF Conversion and Styling
The Jira and Confluence MCP tools (`create_issue`/`update_issue`, `create_page`/`update_page`) accept **pure CommonMark Markdown only** (converted server-side to wiki markup and then ADF). Never write literal wiki markup (`h2.`, `{quote}`, `{code}`, `{panel:type=warning}...{panel}`) or GitHub alert blocks (`> [!WARNING]`); they render as literal text.

### Supported Syntax
| Want | Write in Markdown | Renders as / Scope |
|---|---|---|
| Heading | `## Heading` (levels 1-6) | Heading (flattens to plain paragraph in Jira comments) |
| Bold | `**text**` | Domain entities, UI labels, thresholds, and Part B section headers |
| Italic | `*text*` | Sparing contrast or parenthetical notes (never UI labels or technical terms) |
| Strikethrough | `~~text~~` | Strikethrough |
| Inline code | `` `code` `` | Technical identifiers, config keys, values (Part B and design docs) |
| Code block | fenced with language tag | Code or config examples (Part B and design docs) |
| Quote / callout | `> text` | Blockquote (also the panel substitute; see Callouts below) |
| Bullet list | `* item` | Unordered list (never use `- [ ]` checkboxes) |
| Numbered list | `1. item` | Ordered list (sequential repro/test steps only) |
| Nested list | indent by 2 spaces | Nested list |
| Table | GFM pipe table | Compare 3+ items sharing the same attributes |
| Link | `[text](https://full/url)` | Full browse URL required (including Jira ticket keys) |
| Horizontal rule | `---` | Divider |

### Scannability and Voice
* **Titles**: Follow the target skill's Title Pattern. Max 80 chars, start with a capital letter, no trailing period, and omit ticket IDs.
* Write plain English in active voice (use passive voice only when active cannot state the action naturally).
* Use direct, natural `*` bullets (`* The user selects a savings product and enters the savings flow.`). Do not force `* **Label**: description` prefixes unless listing distinct named fields, definitions, or key-value attributes.
* Use `###` subheadings to break up long `##` sections.
* **Part A inline emphasis**: Bold key domain entities, UI labels/buttons, and numeric thresholds inline (`**4-digit code**`, `**90-second cooldown**`, `**Activeer je account**`). Cap at 1 to 3 bold spans per bullet; bold only on first mention or operationally critical values, never generic nouns like "user".
* **Design docs and initiatives (`write-design-doc`, `write-initiative`)**: Apply Part A inline bolding in stakeholder sections and `` `code` `` for technical identifiers in technical sections or tables (`##` and `###` headings render normally in Confluence).
* **Part B comment structure**: Because Jira comment endpoints flatten `##` headings, structure Part B with bold section titles (`**Technical Context**`, `**Testing Configuration**`), `*` bullets, and `` `code` `` for file paths, class names, endpoints, config keys, and Figma frame IDs. Avoid identifiers with an even number of underscores (e.g., `CLEAN_ORDER_FINANCING`) in Jira comments, as Jira converts them to italics even inside backticks or code blocks; write them in prose or reference Part A.

```markdown
**Figma Frames (Desktop, Mobile, App)**
* Screen group: `frame-id-desktop`, `frame-id-mobile`, `frame-id-app`

**Technical Context**
* Update `ClassName` (`POST /api/endpoint`) to handle the new rule.

**Testing Configuration**
* Set `featureFlag` to `true` in tenant configuration.
```

### Callouts and AI Disclaimer (No Panel Macros)
Render callouts as a blockquote with a bold, emoji-led lead-in (`ℹ️ Note`, `⚠️ Warning`, `✅ Success` / `Tip`, `🛑 Error`). Place the AI disclaimer at the bottom so Jira previews and Confluence excerpts lead with actual context:

```markdown
---

> **⚠️ Warning:** This ticket was generated by an AI assistant and must be verified and updated as needed.
```

Always separate callouts from adjacent sections with `---`. If a callout precedes a heading or another `>` blockquote, place `---` immediately after it so Jira's converter does not merge them into one `{quote}` block.

## Attachments and Diagrams
* **Attachments**: Local file paths (`![alt](/local/path.png)`) do not work in Jira or Confluence. Upload the image/diagram/screenshot via the MCP attachment tool first, then embed it using attachment syntax (e.g., `!filename.png!`).
* **Diagrams**: Follow the fit-for-purpose selection and 3-step fallback chain in `REFERENCES.md` (Section 4), matching the product's brand colors and fonts, then upload and embed via the MCP attachment tool.

## Release Notes (Optional, Jira Story and Bug)
If asked to fill release note fields, populate the environment-configured custom fields in plain language focused on user outcomes ("what users get"), not implementation:
* **Release note summary**: One-line user-perspective summary of the change.
* **Release note message**: Spotlight tickets only; short paragraphs on why it matters, what changed, and compatibility notes.

## Pre-Publish Checklist
Run during Self-Review before presenting the draft:
* **Voice and prose**: Plain English, active voice, title follows Title Pattern and length/format rules, no forced `* **Label**:` prefixes, no em dashes.
* **Syntax and callouts**: No `- [ ]` checkboxes, `1.` used only for sequential steps, no raw wiki markup or panel macros, callouts separated by `---`.
* **Emphasis and Part B**: Part A bolds key entities, UI labels, and thresholds (1 to 3 spans per bullet, `**`/`*` syntax only, no `_` emphasis); Part B uses bold headers, `` `code` ``, and avoids even-underscore identifiers.
* **Links and media**: Full browse URLs for every link and Jira key (`[KEY-123](https://.../browse/KEY-123)`); every image/diagram uploaded via MCP and embedded with attachment syntax.
* **Two-Bucket (`write-story`, `write-bug`, `write-epic` only)**: Zero code or architecture identifiers in Part A; all technical context and testing config examples in Part B.
