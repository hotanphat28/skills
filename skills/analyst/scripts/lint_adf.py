# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Generic pre-publish linter (and safe auto-fixer) for Jira/Confluence Markdown drafts.

Enforces deterministic rules from ADF.md without hardcoding any organization,
Jira site, or project keys.

Usage:
    uv run ~/.agents/skills/analyst/scripts/lint_adf.py draft.md [--mode description|comment|confluence] [--title "..."] [--fix] [--json]
    type draft.md | uv run ~/.agents/skills/analyst/scripts/lint_adf.py - --mode comment

Optional configuration (CLI flags or environment variables):
    --jira-url / ADF_JIRA_URL           Base Jira URL for suggested links (default: https://<jira-site>)
    --project-keys / ADF_JIRA_PROJECTS  Comma-separated Jira project keys (default: auto-detect [A-Z]{2,10}-<num>)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

GENERIC_JIRA_KEY_RE = re.compile(r"\b([A-Z]{2,10})-\d+\b")
NON_JIRA_PREFIXES = frozenset({
    "AC", "ADR", "AES", "ANSI", "ASCII", "BASE", "BR", "COVID", "CVE",
    "ECMA", "FIPS", "GDPR", "HIPAA", "HTTP", "HTTPS", "IEC", "IEEE",
    "INV", "ISO", "JWT", "LIVE", "NFR", "NIST", "OAUTH", "OWASP", "PCI",
    "PR", "REQ", "RFC", "RSA", "SHA", "SOC", "SQL", "SSL", "TC", "THM",
    "TLS", "UTF", "UUID", "WCAG", "XML",
})

WIKI_HEADING_RE = re.compile(r"^h[1-6]\.\s+")
WIKI_MACRO_RE = re.compile(r"\{(?:panel\b|quote\}|code\b|noformat\})")
GFM_ALERT_RE = re.compile(r"^>\s*\[!(?:NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]")
CHECKBOX_RE = re.compile(r"^(\s*)[-*]\s+\[[ xX]\]\s+")
DASH_BULLET_RE = re.compile(r"^(\s*)-\s+(?!\[[ xX]\])")
HEADING_RE = re.compile(r"^#{1,6}\s+")
MD_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
URL_RE = re.compile(r"https?://\S+")
BOLD_SPAN_RE = re.compile(r"\*\*[^*\n]+\*\*")
UNDERSCORE_EMPH_RE = re.compile(r"(?<![A-Za-z0-9_])_{1,2}(?!\s)([^_\n]+?)(?<!\s)_{1,2}(?![A-Za-z0-9_])")
# Even-underscore identifier (2, 4, 6... underscores) like ORDER_STATUS_PENDING
IDENTIFIER_WITH_UNDERSCORES_RE = re.compile(r"\b[A-Za-z0-9]+(?:_[A-Za-z0-9]+){2,}\b")
DROPPED_CHAR_RE = re.compile(r"(?<=\s)[+&](?=\s)")


@dataclass
class Issue:
    severity: str  # "ERROR" | "WARN"
    rule: str
    line: int  # 0 for title/document-level
    message: str


def _build_jira_key_matcher(project_keys: list[str] | None):
    if project_keys:
        escaped = "|".join(re.escape(k.upper()) for k in project_keys)
        pattern = re.compile(rf"\b(?:{escaped})-\d+\b")
        return lambda text: [m.group(0) for m in pattern.finditer(text)]

    def match_generic(text: str) -> list[str]:
        return [
            m.group(0)
            for m in GENERIC_JIRA_KEY_RE.finditer(text)
            if m.group(1) not in NON_JIRA_PREFIXES
        ]

    return match_generic


def _strip_code_and_urls(line: str) -> str:
    """Mask inline code spans, markdown link targets, and raw URLs for prose checks."""
    masked = INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
    masked = MD_LINK_RE.sub(lambda m: f"{m.group(1)}[{m.group(2)}]({' ' * len(m.group(3))})", masked)
    masked = URL_RE.sub(lambda m: " " * len(m.group(0)), masked)
    return masked


def _is_local_target(target: str) -> bool:
    t = target.strip().strip("<>")
    if not t or t.startswith("#"):
        return False
    if re.match(r"^https?://", t, re.IGNORECASE):
        return False
    if re.match(r"^mailto:", t, re.IGNORECASE):
        return False
    return True


def lint_title(title: str, find_jira_keys) -> list[Issue]:
    issues: list[Issue] = []
    t = title.strip()
    if len(t) > 80:
        issues.append(Issue("ERROR", "title-length", 0, f"Title is {len(t)} chars (max 80)."))
    if t and not t[0].isupper():
        issues.append(Issue("ERROR", "title-capital", 0, "Title must start with a capital letter."))
    if t.endswith("."):
        issues.append(Issue("ERROR", "title-trailing-period", 0, "Title must not end with a period."))
    for key in find_jira_keys(t):
        issues.append(Issue("ERROR", "title-ticket-id", 0, f"Omit ticket ID '{key}' from title."))
    if "\u2014" in t:
        issues.append(Issue("ERROR", "em-dash", 0, "Title contains forbidden em dash."))
    if DROPPED_CHAR_RE.search(t):
        issues.append(Issue("ERROR", "jira-dropped-chars", 0, "Title contains standalone '+' or '&' (write 'and')."))
    return issues


def lint_markdown(
    text: str,
    mode: str = "description",
    title: str | None = None,
    jira_url: str = "https://<jira-site>",
    project_keys: list[str] | None = None,
) -> list[Issue]:
    find_jira_keys = _build_jira_key_matcher(project_keys)
    base_url = jira_url.rstrip("/")

    issues: list[Issue] = []
    if title is not None:
        issues.extend(lint_title(title, find_jira_keys))

    lines = text.splitlines()
    in_fence = False
    fence_char = ""

    prev_nonempty_kind: str | None = None  # "quote" | "hr" | "other"
    prev_nonempty_line = 0

    for idx, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()

        # Global raw checks (apply even inside fenced code blocks)
        if "\u2014" in raw_line:
            issues.append(Issue("ERROR", "em-dash", idx, "Em dash found; replace with comma, period, or parentheses."))

        if mode == "comment":
            # Jira comment bug: even-underscore identifiers break EVEN inside backticks and code blocks.
            no_urls = URL_RE.sub(" ", raw_line)
            for m in IDENTIFIER_WITH_UNDERSCORES_RE.finditer(no_urls):
                token = m.group(0)
                if token.count("_") % 2 == 0:
                    issues.append(
                        Issue(
                            "ERROR",
                            "comment-even-underscores",
                            idx,
                            f"Token '{token}' has an even number of underscores ({token.count('_')}); "
                            "Jira comments corrupt it to italics even inside code blocks. Rewrite in prose.",
                        )
                    )

        # Toggle fenced code blocks
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = marker
                if mode == "description":
                    issues.append(
                        Issue(
                            "WARN",
                            "part-a-code-block",
                            idx,
                            "Fenced code block in Part A description; move technical snippets to Part B comment.",
                        )
                    )
            elif marker == fence_char:
                in_fence = False
                fence_char = ""
            prev_nonempty_kind = "other"
            prev_nonempty_line = idx
            continue

        if in_fence:
            continue

        # Blockquote / callout separator check
        if stripped:
            is_quote = stripped.startswith(">")
            is_hr = bool(re.match(r"^-{3,}$|^\*{3,}$|^_{3,}$", stripped))
            is_heading = bool(HEADING_RE.match(stripped))

            if prev_nonempty_kind == "quote":
                if is_heading:
                    issues.append(
                        Issue(
                            "ERROR",
                            "callout-separator",
                            idx,
                            f"Heading directly follows blockquote (line {prev_nonempty_line}) without '---' separator.",
                        )
                    )
                elif is_quote and (idx - prev_nonempty_line) > 1:
                    issues.append(
                        Issue(
                            "ERROR",
                            "callout-separator",
                            idx,
                            f"Separate blockquote follows line {prev_nonempty_line} without '---' separator.",
                        )
                    )

            if is_quote:
                prev_nonempty_kind = "quote"
            elif is_hr:
                prev_nonempty_kind = "hr"
            else:
                prev_nonempty_kind = "other"
            prev_nonempty_line = idx

        # AI disclaimer placement check
        if idx <= 3 and mode in ("description", "confluence") and "generated by an ai assistant" in raw_line.lower():
            issues.append(
                Issue(
                    "WARN",
                    "ai-disclaimer-position",
                    idx,
                    "AI disclaimer should be placed at the bottom of the ticket/doc, not the top.",
                )
            )

        # Wiki markup & GFM alert checks
        if WIKI_HEADING_RE.match(stripped):
            issues.append(Issue("ERROR", "wiki-markup", idx, "Literal Jira wiki heading ('h2.'); use CommonMark '##'."))
        if m := WIKI_MACRO_RE.search(raw_line):
            issues.append(
                Issue("ERROR", "wiki-markup", idx, f"Literal wiki macro '{m.group(0)}' renders as plain text.")
            )
        if GFM_ALERT_RE.match(stripped):
            issues.append(
                Issue("ERROR", "gfm-alert", idx, "GitHub alert syntax ('> [!WARNING]') is unsupported; use emoji blockquote.")
            )

        # Comment heading check
        if mode == "comment" and HEADING_RE.match(stripped):
            issues.append(
                Issue(
                    "ERROR",
                    "comment-heading",
                    idx,
                    "Markdown headings flatten to plain paragraphs in Jira comments; use '**Bold Header**'.",
                )
            )

        # Checkbox & bullet style checks
        if CHECKBOX_RE.match(raw_line):
            issues.append(Issue("ERROR", "checkbox", idx, "Checkboxes ('- [ ]') are forbidden; use '* ' bullets."))
        elif DASH_BULLET_RE.match(raw_line):
            issues.append(Issue("WARN", "dash-bullet", idx, "Use '* ' instead of '- ' for unordered bullets."))

        # Markdown links & images check
        for m in MD_LINK_RE.finditer(raw_line):
            is_img, _label, target = m.group(1), m.group(2), m.group(3)
            if _is_local_target(target):
                kind = "Image" if is_img else "Link"
                issues.append(
                    Issue(
                        "ERROR",
                        "local-link-or-image",
                        idx,
                        f"{kind} target '{target}' is not a hosted http(s) URL. Upload via MCP or use a full URL.",
                    )
                )

        # Prose-only checks (exclude inline code, markdown links, raw URLs)
        prose = _strip_code_and_urls(raw_line)

        if mode in ("description", "comment") and DROPPED_CHAR_RE.search(prose):
            issues.append(
                Issue(
                    "ERROR",
                    "jira-dropped-chars",
                    idx,
                    "Standalone '+' or '&' silently vanishes in Jira conversion; write 'and'.",
                )
            )

        if m := UNDERSCORE_EMPH_RE.search(prose):
            issues.append(
                Issue(
                    "ERROR",
                    "underscore-emphasis",
                    idx,
                    f"Underscore emphasis '{m.group(0)}' found; use '*' or '**' only.",
                )
            )

        # Unlinked Jira keys outside markdown links, inline code, and raw URLs
        prose_without_md_links = URL_RE.sub(" ", INLINE_CODE_RE.sub(" ", MD_LINK_RE.sub(" ", raw_line)))
        for key in find_jira_keys(prose_without_md_links):
            issues.append(
                Issue(
                    "ERROR",
                    "unlinked-jira-key",
                    idx,
                    f"Unlinked Jira key '{key}'; use [{key}]({base_url}/browse/{key}).",
                )
            )

        # Part A specific soft checks
        if mode == "description":
            if INLINE_CODE_RE.search(raw_line):
                issues.append(
                    Issue(
                        "WARN",
                        "part-a-inline-code",
                        idx,
                        "Inline code in Part A description; keep technical identifiers in Part B (ignore for initiatives).",
                    )
                )
            if re.match(r"^\s*[-*]\s+", raw_line):
                bold_count = len(BOLD_SPAN_RE.findall(prose))
                if bold_count > 3:
                    issues.append(
                        Issue(
                            "WARN",
                            "bullet-bold-overuse",
                            idx,
                            f"Bullet has {bold_count} bold spans (recommended max 1 to 3).",
                        )
                    )

    return issues


def auto_fix(text: str, mode: str = "description") -> str:
    """Apply safe, deterministic fixes without altering code blocks or URLs."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    in_fence = False
    fence_char = ""

    for raw_line in lines:
        stripped = raw_line.strip()
        fence_match = re.match(r"^(`{3,}|~{3,})", stripped)
        if fence_match:
            marker = fence_match.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = marker
            elif marker == fence_char:
                in_fence = False
                fence_char = ""
            out.append(raw_line.replace("\u2014", "-"))
            continue

        line = raw_line.replace(" \u2014 ", ", ").replace("\u2014", ", ")
        if not in_fence:
            line = CHECKBOX_RE.sub(r"\1* ", line)
            line = DASH_BULLET_RE.sub(r"\1* ", line)
            if mode in ("description", "comment"):
                parts = re.split(r"(`[^`\n]+`|!?\[[^\]]*\]\([^)]+\)|https?://\S+)", line)
                for i in range(0, len(parts), 2):
                    parts[i] = DROPPED_CHAR_RE.sub("and", parts[i])
                line = "".join(parts)
        out.append(line)

    return "".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generic pre-publish linter for Jira/Confluence Markdown drafts.")
    parser.add_argument("input", help="Path to Markdown file, or '-' to read from stdin.")
    parser.add_argument(
        "--mode",
        choices=("description", "comment", "confluence"),
        default="description",
        help="Target surface (default: description).",
    )
    parser.add_argument("--title", default=None, help="Optional ticket/page title to validate.")
    parser.add_argument(
        "--jira-url",
        default=os.environ.get("ADF_JIRA_URL", "https://<jira-site>"),
        help="Base Jira URL for suggested links (or env ADF_JIRA_URL).",
    )
    parser.add_argument(
        "--project-keys",
        default=os.environ.get("ADF_JIRA_PROJECTS", ""),
        help="Comma-separated Jira project keys (or env ADF_JIRA_PROJECTS). Defaults to generic [A-Z]{2,10}-<num>.",
    )
    parser.add_argument("--fix", action="store_true", help="Apply safe auto-fixes before linting.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON report.")
    args = parser.parse_args()

    project_keys = [k.strip() for k in args.project_keys.split(",") if k.strip()] or None

    if args.input == "-":
        text = sys.stdin.read()
        path = None
    else:
        path = Path(args.input)
        text = path.read_text(encoding="utf-8")

    if args.fix:
        fixed = auto_fix(text, mode=args.mode)
        if path is not None:
            path.write_text(fixed, encoding="utf-8")
        else:
            sys.stdout.write(fixed)
        text = fixed

    issues = lint_markdown(
        text,
        mode=args.mode,
        title=args.title,
        jira_url=args.jira_url,
        project_keys=project_keys,
    )
    errors = [i for i in issues if i.severity == "ERROR"]
    warns = [i for i in issues if i.severity == "WARN"]

    report_stream = sys.stderr if (args.fix and path is None) else sys.stdout

    if args.as_json:
        payload = {
            "mode": args.mode,
            "errors": len(errors),
            "warnings": len(warns),
            "issues": [asdict(i) for i in issues],
        }
        print(json.dumps(payload, indent=2), file=report_stream)
    else:
        if not issues:
            print(f"OK ({args.mode}): 0 errors, 0 warnings.", file=report_stream)
        else:
            for item in issues:
                loc = f"L{item.line}" if item.line > 0 else "TITLE"
                print(f"[{item.severity}] {loc} ({item.rule}): {item.message}", file=report_stream)
            print(f"\nSummary ({args.mode}): {len(errors)} error(s), {len(warns)} warning(s).", file=report_stream)

    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
