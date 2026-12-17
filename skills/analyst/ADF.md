# Atlassian Document Format (ADF) & Shared Write Contract

Single source of truth for `write-story`, `write-bug`, `write-epic`, `write-initiative`, and `write-design-doc`. Do not restate this content inside those skills; point here instead.

## Shared Workflow
1. **Mode**: Confirm **Verify** (check existing content against the template), **Create** (draft new), or **Edit** (update existing).
2. **Intake**: Confirm the target JIRA project key (or Confluence space key and parent page) and gather required context and parent/child links.
3. **Fetch (Verify/Edit only)**: Pull current content and compare sections against the skill's template; list what is missing, misordered, or non-standard.
4. **Draft**: Apply the Two-Bucket Rule (for `write-story`, `write-bug`, `write-epic`) and CommonMark rules below.
5. **Self-review**: Confirm all required sections are filled, no sentence restates another, and every item in the **Pre-publish checklist** below passes. Fix gaps before presenting.
6. **Publish gate**: Present the full draft (both Part A and Part B when the Two-Bucket Rule applies, or the diff for Verify/Edit) to the user and get explicit approval. Never call a Jira or Confluence write tool before approval, and never overwrite a published item without fresh preview and approval. For **Edit**, if the existing body is non-empty, ask whether to preserve it as a comment before overwriting.
7. **Execute**: Once approved, call the available Jira or Confluence MCP tools to create/update the item and link parent/child items.
8. **Technical comment (when Part B exists)**: Post the approved Part B as a Jira comment on the ticket.
9. **Verify echo**: Inspect the returned (or re-fetched) `description` and `comments` from the Jira/Confluence API response. Confirm headings converted to `h2.` (not trapped inside `{quote}`), lists are intact (note: Jira API echoes flatten nested list depth to plain text, so confirm complex nesting in the rendered UI if needed), and there are no stray asterisks (`\*` or `**`) or unrendered markdown.
10. **Confirm**: Report the key/URL and a one-line summary of what changed.

## Two-Bucket Rule (write-story, write-bug, write-epic)
Applies to `write-story`, `write-bug`, and `write-epic` only (does not apply to `write-initiative` or `write-design-doc`):
* **Part A (Ticket Description)**: Use the target skill's template. Write strictly for business, functional, and generic stakeholders in plain domain language (Ubiquitous Language). Describe user value, functional behavior, observable symptoms/outcomes, functional preconditions (user role, account/data state, starting screen), UX/Figma links, and deterministic steps; omit all code identifiers (class/method/file names, endpoints, DB tables, repo names, enum constants), stack traces, and architecture/implementation details.
* **Part B (Technical Comment, when applicable)**: Place all technical context here instead of in the description (architecture notes, affected services, APIs, schemas, confirmed root-cause pointers, logs/stack traces, code references). Whenever executing or verifying testing requires technical pre-configuration, include concrete **testing configuration examples** (feature flags, tenant/system settings, sample JSON/XML payloads, or seed-data setup steps).

## How Conversion Works
The Jira and Confluence MCP tools (`create_issue`/`update_issue`, `create_page`/`update_page`) take content as **pure CommonMark Markdown only**. The server converts it to wiki markup and then to Atlassian Document Format (ADF); literal wiki markup (`h2.`, `{quote}`, `{code}`) or macros (`{panel:type=warning}...{panel}`) are stored as literal text. Only write standard Markdown.

## Supported Styling
| Want | Write in Markdown | Renders as / Scope |
|---|---|---|
| Heading | `## Heading` (levels 1-6) | Heading (flattens to plain paragraph in Jira comments) |
| Bold | `**text**` | Domain entities, UI labels, thresholds, and Part B section titles |
| Italic | `*text*` or `_text_` | Emphasis |
| Bold + italic | `***text***` | Breaks in Jira descriptions and comments (renders stray asterisks). Use `**text**` in Jira; reserve `***text***` for Confluence only if verified |
| Strikethrough | `~~text~~` | Strikethrough |
| Inline code | `` `code` `` | Fields, variables, config keys, values (technical comments and design docs) |
| Code block | fenced with a language tag | Code or config examples (technical comments and design docs) |
| Quote / callout | `> text` | Blockquote (also the panel substitute, see below) |
| Bullet list | `* item` | Bullet list |
| Numbered list | `1. item` | Ordered list |
| Nested list | indent by 2 spaces | Nested list |
| Table | GFM pipe table | Table |
| Link | `[text](https://full/url)` | Link; always use the full browse URL (including Jira ticket keys) |
| Horizontal rule | `---` | Divider |

Never use checkbox syntax (`- [ ] item`), as it does not render reliably in ADF; use plain bullets (`*`) for any list, including acceptance criteria.

## Formatting Choices for Scannability
* Write in plain English using direct, natural bullets (`* The user selects a savings product and enters the savings flow.`). Do not force `* **Label**: description` prefixes on bullets unless listing distinct named fields, definitions, or key-value attributes.
* Use active voice always (who does what). Use passive voice only when active voice cannot state the action clearly or naturally.
* Use `###` subheadings to break up long `##` sections.
* Use a table instead of prose when comparing 3+ items across the same attributes (environments, options, before/after).
* Use numbered lists (`1.`) strictly for sequential steps (repro or test steps); use `*` bullets for everything else.
* Write `and` instead of `+` or `&` in prose, and avoid em dashes so Atlassian's Markdown converter does not drop or mangle characters.
* **Inline emphasis (Part A)**: Bold key domain entities, UI labels/buttons, and numeric thresholds inline (`**4-digit code**`, `**90-second cooldown**`, `**Activeer je account**`) so acceptance criteria and test steps are scannable without forcing `* **Label**: description` prefixes.
* **Part B (Technical Comment) format**: Jira comment endpoints flatten `##` headings to plain paragraphs. Structure Part B with bold section titles (`**Technical Context**`, `**Testing Configuration**`), `*` bullets, and `` `code` `` for all file paths, class names, endpoints, config keys, and Figma frame IDs. Avoid identifiers with an even number of underscores (e.g., `CLEAN_ORDER_FINANCING`) in Jira comments, as Jira converts them to italics/asterisks even inside backticks or fenced code blocks; write them in prose or reference Part A.

```markdown
**Figma Frames (Desktop, Mobile, App)**
* Screen group: `frame-id-desktop`, `frame-id-mobile`, `frame-id-app`

**Technical Context**
* Update `ClassName` (`POST /api/endpoint`) to handle the new rule.

**Testing Configuration**
* Set `featureFlag` to `true` in tenant configuration.
```

## No Panel Macros (Use a Blockquote Instead)
Panel macros (info/warning/success/error) are **not** supported through this Markdown path, whether typed as wiki markup (`{panel:type=warning}...{panel}`) or GitHub-style alert blocks (`> [!WARNING]`). Render callouts as a blockquote with a bold, emoji-led lead-in.

Place the AI disclaimer as a footer at the bottom of the ticket or page so Jira previews and Confluence excerpts lead with actual context:

```markdown
---

> **⚠️ Warning:** This ticket was generated by an AI assistant and must be verified and updated as needed.
```

Always separate a warning blockquote from adjacent sections with a horizontal rule (`---`). If a callout is ever placed above a heading or another `>` blockquote, place `---` right after it so Jira's converter does not merge them into one `{quote}` block.

Swap the emoji/label for intent: `ℹ️ Note`, `⚠️ Warning`, `✅ Success` / `Tip`, `🛑 Error`.

## Rich Media, Attachments & Diagrams
* **Attachments**: Local file paths (e.g., `![alt](/local/path.png)`) do not work in Jira or Confluence. Upload the image/diagram/screenshot via the MCP attachment tool first, then embed it using attachment syntax (e.g., `!filename.png!`).
* **Diagrams (Confluence & Jira)**: Follow the unified fallback chain in `REFERENCES.md` (Section 4):
  1. Default: read `~/.agents/skills/diagram-design/SKILL.md` (and `references/export.md`), load the matching brand profile, generate the diagram, and export it to SVG via `scripts/export_svg.py`.
  2. Only if `diagram-design` has no matching visual type or `export_svg.py` fails: fall back to hand-authored SVG matching the page/brand theme and state the blocker.
  3. If hand-authored SVG also cannot represent it: stop and ask the user how to proceed.
  After generating and exporting, upload and embed via the MCP attachment tool. Match the product's brand colors and fonts.

## Release Notes (Optional, Jira Story and Bug)
If asked to fill release note fields, populate the environment-configured release note custom fields:
* **Release note summary**: One-line summary of the change from a user perspective in plain language.
* **Release note message**: Only when the ticket is a spotlight; paragraphs on why it matters, what changed, and compatibility notes.
Keep both in plain language focused on user outcomes ("what users get"), not implementation ("how the code works").

## Pre-Publish Checklist (Run During Self-Review)
* **Plain English and active voice**: All prose and bullets use plain English in active voice (passive voice only when active voice is not possible), without forced `* **Label**: description` prefixes.
* **Styling roles applied**: Key domain entities, UI labels, and thresholds are bolded inline in Part A; Part B uses bold section headers and inline code for technical identifiers (avoiding even-underscore identifiers in Jira comments); `###` breaks up long sections; tables compare 3+ items across shared attributes; and numbered lists (`1.`) are used only for ordered steps.
* **Safe characters and lists**: No checkbox syntax (`- [ ]`) anywhere (including acceptance criteria), no em dashes, and `and` is used instead of `+` or `&` in prose.
* **Attachments uploaded**: Every image/diagram/screenshot is uploaded via the MCP attachment tool and embedded with attachment syntax, never a local file path.
* **Full browse URLs**: Every link, including referenced Jira ticket keys (`[KEY-123](https://.../browse/KEY-123)`), uses the full browse URL, never a relative path, local path, or unlinked plain key.
* **Stakeholder readability (`write-story`, `write-bug`, `write-epic` only)**: Zero code identifiers (class/method/file names, endpoints, DB tables, repo names, enum constants) or architecture/implementation details in Part A; all technical context and testing configuration examples are in Part B.
