"""
combine_md.py
=============
Combines individual Part 1 synopsis files into two outputs:
  Part1/part1-combined.md  — cleaned Markdown (for review and editing)
  Part1/part1-report.tex   — submission-ready LaTeX document

Usage (run from the repo root, or from inside Part1/):
    python Part1/combine_md.py

Synopsis files are discovered via:  Part1/*/part1-*.md
The conclusions section (## Comparison and Conclusions) is preserved
across re-runs so that team edits are not lost.
"""

import os
import glob
import re
from datetime import datetime

# ── Config ────────────────────────────────────────────────────────────────────
PART1_DIR     = "Part1"
OUTPUT_MD     = os.path.join(PART1_DIR, "part1-combined.md")
OUTPUT_TEX    = os.path.join(PART1_DIR, "part1-report.tex")
OUTPUT_HTML   = os.path.join(PART1_DIR, "part1-report.html")
SYNOPSIS_GLOB = os.path.join(PART1_DIR, "*", "part1-*.md")

CONCLUSIONS_HEADING = "## Comparison and Conclusions"

TEAM_NUMBER = "[INSERT]"
MEMBERS = [
    ("Jacob Pranoto",       "24224402"),
    ("Janelle Lee",         "24272501"),
    ("QiMing Seng",         "25303739"),
    ("Erdenezaya Batnasan", "24448191"),
]

# ── Markdown helpers ──────────────────────────────────────────────────────────

def find_synopsis_files() -> list[str]:
    """Return sorted list of per-member synopsis files, excluding the output."""
    files = sorted(glob.glob(SYNOPSIS_GLOB))
    return [f for f in files if os.path.abspath(f) != os.path.abspath(OUTPUT_MD)]


def extract_author(filepath: str) -> str:
    """Derive author name from folder: Part1/Zaya/part1-Zaya.md → 'Zaya'."""
    parts = filepath.replace("\\", "/").split("/")
    return parts[-2] if len(parts) >= 2 else os.path.splitext(os.path.basename(filepath))[0]


def read_synopsis(filepath: str) -> str:
    """
    Read a synopsis, clean it, and adjust heading levels for the combined doc.

    Steps:
    - Strip HTML comments (<!-- ... -->)
    - Remove the leading H1 title line (reinserted as a section header)
    - Demote all remaining headings by +3 levels so that synopsis questions
      (written as ## in individual files) become ##### in the combined doc,
      which maps to \\paragraph in LaTeX — sitting correctly below
      ## Synopses > ### Author > #### Algorithm name.
    - Collapse 3+ blank lines to a single blank line.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Remove HTML comments
    content = re.sub(r"<!--.*?-->", "", content, flags=re.DOTALL)

    lines = content.splitlines()

    # Strip leading H1 (with or without space after #)
    if lines and re.match(r"^#+\s*\S", lines[0]):
        lines = lines[1:]

    # Demote remaining headings by 3 levels (cap at 6)
    demoted = []
    for line in lines:
        m = re.match(r"^(#{1,6})([ \t].*|$)", line)
        if m:
            new_level = min(len(m.group(1)) + 3, 6)
            demoted.append("#" * new_level + m.group(2))
        else:
            demoted.append(line)

    content = "\n".join(demoted).lstrip("\n").strip()
    content = re.sub(r"\n{3,}", "\n\n", content)
    return content


def load_existing_conclusions() -> str:
    """Preserve the conclusions section from a previous run."""
    if not os.path.exists(OUTPUT_MD):
        return ""
    with open(OUTPUT_MD, "r", encoding="utf-8") as f:
        existing = f.read()
    idx = existing.find(CONCLUSIONS_HEADING)
    if idx == -1:
        return ""
    return existing[idx:].strip()


def placeholder_conclusions() -> str:
    return f"""{CONCLUSIONS_HEADING}

*(1–2 pages maximum as per spec — fill this in as a team)*

### Why these algorithms?

[Explain why the chosen algorithms are suitable for the trading bot
optimisation problem — population-based, continuous real-valued search,
gradient-free, applicable to 14–21 dimensional spaces.]

### Chronology and taxonomy

[Add a timeline / taxonomy diagram here.

    1992          1995          1997                    2014/2022
     GA            PSO           DE                    GWO → IGWO
     |             |             |                          |
     └── Evolutionary ───────────┘       └── Swarm Intel. ─┘
]

### Key distinctions relevant to Part 2

| Property | GA | PSO | DE | IGWO |
|---|---|---|---|---|
| Year | | | | |
| Metaphor | | | | |
| Variation mechanism | | | | |
| Known strength | | | | |
| Known weakness | | | | |

### Algorithms selected for Part 2

[State which algorithms you will test in Part 2 and why.]

### References

*(IEEE style — consolidate all references from individual synopses here)*
"""


def build_markdown(files: list[str], conclusions: str) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    member_list = "\n".join(f"- {name} ({sid})" for name, sid in MEMBERS)

    lines = [
        "# CITS4404 Part 1 — Nature-Inspired Algorithms: Literature Review",
        "",
        f"**Team number:** {TEAM_NUMBER}  ",
        "**Members:**  ",
        member_list,
        f"*Auto-generated by combine_md.py on {timestamp}*",
        "",
        "---",
        "",
    ]

    intro_file = os.path.join(PART1_DIR, "intro.md")
    if os.path.exists(intro_file):
        with open(intro_file, "r", encoding="utf-8") as f:
            lines += [f.read().strip(), "", "---", ""]

    lines += ["## Synopses", ""]

    for filepath in files:
        author  = extract_author(filepath)
        content = read_synopsis(filepath)
        lines  += [f"### {author}", "", content, "", "---", ""]

    lines += [conclusions, ""]
    return "\n".join(lines)


# ── LaTeX conversion ──────────────────────────────────────────────────────────

_LATEX_SPECIAL = str.maketrans({
    "\\": r"\textbackslash{}",
    "&":  r"\&",
    "%":  r"\%",
    "#":  r"\#",
    "$":  r"\$",
    "_":  r"\_",
    "{":  r"\{",
    "}":  r"\}",
    "~":  r"\textasciitilde{}",
    "^":  r"\textasciicircum{}",
})

_UNICODE_MAP = {
    "₀": r"\textsubscript{0}", "₁": r"\textsubscript{1}", "₂": r"\textsubscript{2}",
    "₃": r"\textsubscript{3}", "₄": r"\textsubscript{4}", "₅": r"\textsubscript{5}",
    "₆": r"\textsubscript{6}", "₇": r"\textsubscript{7}", "₈": r"\textsubscript{8}",
    "₉": r"\textsubscript{9}",
    "⁰": r"\textsuperscript{0}", "¹": r"\textsuperscript{1}", "²": r"\textsuperscript{2}",
    "³": r"\textsuperscript{3}", "⁴": r"\textsuperscript{4}", "⁵": r"\textsuperscript{5}",
    "⁶": r"\textsuperscript{6}", "⁷": r"\textsuperscript{7}", "⁸": r"\textsuperscript{8}",
    "⁹": r"\textsuperscript{9}",
    "—":  "---",
    "–":  "--",
    "…":  r"\ldots{}",
    "\u00a0": "~",    # non-breaking space
    "\u200c": "",     # zero-width non-joiner
    "\u2019": r"'",
    "\u2018": "`",
    "\u201c": "``",
    "\u201d": "''",
}

_HEADING_CMDS = {
    2: r"\section",
    3: r"\subsection",
    4: r"\subsubsection",
    5: r"\paragraph",
    6: r"\subparagraph",
}


def _escape(text: str) -> str:
    # Escape LaTeX special chars FIRST so the backslashes/braces we inject
    # via _UNICODE_MAP substitutions are not themselves escaped.
    text = text.translate(_LATEX_SPECIAL)
    for ch, rep in _UNICODE_MAP.items():
        text = text.replace(ch, rep)
    return text


def _inline(text: str) -> str:
    """Convert inline Markdown to LaTeX, preserving code spans from escaping."""
    # Split on inline code spans so we handle them separately
    parts = re.split(r"(`[^`\n]+`)", text)
    out = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            code = part[1:-1]
            # Only escape backslash and braces inside \texttt{}
            code = code.replace("\\", r"\textbackslash{}").replace("{", r"\{").replace("}", r"\}")
            out.append(r"\texttt{" + code + "}")
        else:
            p = _escape(part)
            # Bold before italic so ** is matched first
            p = re.sub(r"\*\*(.+?)\*\*",  lambda m: r"\textbf{" + m.group(1) + "}", p)
            p = re.sub(r"__(.+?)__",       lambda m: r"\textbf{" + m.group(1) + "}", p)
            p = re.sub(r"\*(.+?)\*",       lambda m: r"\textit{" + m.group(1) + "}", p)
            p = re.sub(r"(?<!\w)_(.+?)_(?!\w)", lambda m: r"\textit{" + m.group(1) + "}", p)
            # [text](url) links
            p = re.sub(
                r"\[([^\]]+)\]\(([^)]+)\)",
                lambda m: r"\href{" + m.group(2) + r"}{" + m.group(1) + "}",
                p,
            )
            # Trailing two-space line break
            p = re.sub(r"  $", r"\\\\", p)
            out.append(p)
    return "".join(out)


def _flush_list(stack: list, out: list) -> None:
    while stack:
        kind, _ = stack.pop()
        out.append(r"\end{" + ("itemize" if kind == "ul" else "enumerate") + "}")


def _close_table(buf: list, out: list) -> None:
    if not buf:
        return
    rows = [r for r in buf if r.strip()]
    buf.clear()
    if not rows:
        return

    def parse_row(r):
        return [c.strip() for c in r.strip().strip("|").split("|")]

    header = parse_row(rows[0])
    ncols  = len(header)

    # rows[1] is the separator line (|---|---|), skip it
    data_rows = rows[2:]

    out.append(r"\begin{center}")
    out.append(r"\begin{tabular}{" + "|".join(["l"] * ncols) + "}")
    out.append(r"\toprule")
    out.append(" & ".join(_inline(c) for c in header) + r" \\")
    out.append(r"\midrule")
    for row_str in data_rows:
        cells = parse_row(row_str)
        while len(cells) < ncols:
            cells.append("")
        cells = cells[:ncols]
        out.append(" & ".join(_inline(c) for c in cells) + r" \\")
    out.append(r"\bottomrule")
    out.append(r"\end{tabular}")
    out.append(r"\end{center}")


def md_to_latex_body(md: str) -> str:
    """
    Convert a Markdown document to a LaTeX body (no preamble/\\begin{document}).

    The leading metadata block (everything up to and including the first '---'
    separator) is skipped — the title and authors are handled by the caller.
    """
    lines = md.splitlines()

    # Skip the header block: title H1 + metadata + first --- divider
    start = 0
    for j, line in enumerate(lines):
        if re.match(r"^-{3,}\s*$", line):
            start = j + 1
            break
    lines = lines[start:]

    out        = []
    in_code    = False
    code_lang  = ""
    in_table   = False
    table_buf  = []
    list_stack = []   # list of ('ul'|'ol', indent_level)

    for line in lines:

        # ── Fenced code block ─────────────────────────────────────────────────
        if re.match(r"^```", line):
            if not in_code:
                _flush_list(list_stack, out)
                if in_table:
                    _close_table(table_buf, out)
                    in_table = False
                code_lang = line[3:].strip()
                lang_opt  = f"[language={code_lang}]" if code_lang else ""
                out.append(r"\begin{lstlisting}" + lang_opt)
                in_code = True
            else:
                out.append(r"\end{lstlisting}")
                in_code = False
            continue

        if in_code:
            out.append(line)
            continue

        # ── Table rows ────────────────────────────────────────────────────────
        if re.match(r"^\s*\|", line):
            if not in_table:
                _flush_list(list_stack, out)
                in_table = True
            table_buf.append(line)
            continue
        if in_table:
            _close_table(table_buf, out)
            in_table = False

        # ── Headings ──────────────────────────────────────────────────────────
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            _flush_list(list_stack, out)
            level = len(m.group(1))
            text  = re.sub(r"\s+#+\s*$", "", m.group(2).strip())
            if level == 1:
                # H1 is the document title — already in title block, skip
                continue
            cmd = _HEADING_CMDS.get(level, r"\subparagraph")
            out.append("")
            out.append(cmd + "{" + _inline(text) + "}")
            out.append("")
            continue

        # ── Horizontal rule ───────────────────────────────────────────────────
        if re.match(r"^[-*_]{3,}\s*$", line):
            # Between synopses these are just visual separators — suppress them
            continue

        # ── Unordered list item ───────────────────────────────────────────────
        m = re.match(r"^(\s*)[-*+]\s+(.*)", line)
        if m:
            indent = len(m.group(1))
            text   = m.group(2)
            # Close deeper levels first
            while list_stack and list_stack[-1][1] > indent:
                kind, _ = list_stack.pop()
                out.append(r"\end{" + ("itemize" if kind == "ul" else "enumerate") + "}")
            if not list_stack or list_stack[-1][0] != "ul" or list_stack[-1][1] < indent:
                out.append(r"\begin{itemize}")
                list_stack.append(("ul", indent))
            out.append(r"\item " + _inline(text))
            continue

        # ── Ordered list item ─────────────────────────────────────────────────
        m = re.match(r"^(\s*)\d+[.)]\s+(.*)", line)
        if m:
            indent = len(m.group(1))
            text   = m.group(2)
            while list_stack and list_stack[-1][1] > indent:
                kind, _ = list_stack.pop()
                out.append(r"\end{" + ("itemize" if kind == "ul" else "enumerate") + "}")
            if not list_stack or list_stack[-1][0] != "ol" or list_stack[-1][1] < indent:
                out.append(r"\begin{enumerate}")
                list_stack.append(("ol", indent))
            out.append(r"\item " + _inline(text))
            continue

        # Close open lists when non-list content appears
        if list_stack and line.strip():
            _flush_list(list_stack, out)

        # ── Blank line ────────────────────────────────────────────────────────
        if not line.strip():
            out.append("")
            continue

        # ── Plain paragraph line ──────────────────────────────────────────────
        # Strip leading &nbsp; entities (equation indentation) and re-add as
        # a LaTeX \hspace AFTER _inline() so the injected command isn't escaped.
        m_nb = re.match(r"^(&nbsp;)+", line)
        indent_prefix = r"\hspace{2em}" if m_nb else ""
        if m_nb:
            line = line[m_nb.end():]
        out.append(indent_prefix + _inline(line))

    _flush_list(list_stack, out)
    if in_table:
        _close_table(table_buf, out)

    # Collapse 3+ blank lines to two
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(out))
    return body.strip()


_PREAMBLE = r"""\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage[top=25mm,bottom=25mm,left=25mm,right=25mm]{geometry}
\usepackage{microtype}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{listings}
\usepackage{xcolor}
\usepackage[colorlinks=true,linkcolor=blue,urlcolor=blue,citecolor=blue]{hyperref}
\usepackage{parskip}
\usepackage[shortlabels]{enumitem}
\usepackage{titlesec}
\usepackage{fancyhdr}

%% Code listing style
\lstset{
  basicstyle=\small\ttfamily,
  breaklines=true,
  frame=single,
  columns=flexible,
  keepspaces=true,
  showstringspaces=false,
  commentstyle=\color{gray}\itshape,
  keywordstyle=\color{blue}\bfseries,
  backgroundcolor=\color{gray!8},
}

%% \paragraph runs inline with text, bold, period after heading
\titleformat{\paragraph}[runin]{\normalfont\normalsize\bfseries}{}{0em}{}[.]
\titlespacing{\paragraph}{0pt}{0.8ex plus 0.3ex}{0.5em}

\titleformat{\subparagraph}[runin]{\normalfont\normalsize\itshape}{}{0em}{}[.]
\titlespacing{\subparagraph}{0pt}{0.6ex plus 0.2ex}{0.5em}

\pagestyle{fancy}
\fancyhf{}
\lhead{\small CITS4404 Part 1}
\rhead{\small Nature-Inspired Algorithms: Literature Review}
\rfoot{\small Page~\thepage}
\renewcommand{\headrulewidth}{0.4pt}

\setlength{\parindent}{0pt}
"""


def build_latex_document(md: str, team_no: str, members: list[tuple[str, str]], timestamp: str) -> str:
    """Wrap a converted LaTeX body in a complete, compilable document."""
    body = md_to_latex_body(md)

    member_str = r" \\ ".join(f"{_escape(name)} ({sid})" for name, sid in members)

    title_block = (
        r"\begin{center}" + "\n"
        r"{\LARGE\bfseries CITS4404 Part 1 --- Nature-Inspired Algorithms: Literature Review}" + "\n\n"
        r"\medskip" + "\n"
        r"{\large Team " + _escape(team_no) + r"}" + "\n\n"
        r"\medskip" + "\n"
        r"{\normalsize " + member_str + r"}" + "\n\n"
        r"\medskip" + "\n"
        r"{\small\itshape Generated: " + _escape(timestamp) + r"}" + "\n"
        r"\end{center}" + "\n\n"
        r"\vspace{0.5em}\hrule\vspace{1em}" + "\n\n"
    )

    return (
        _PREAMBLE
        + "\n\\begin{document}\n\n"
        + title_block
        + body
        + "\n\n\\end{document}\n"
    )


# ── HTML conversion ───────────────────────────────────────────────────────────

_HTML_CSS = """\
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "Times New Roman", Times, serif; font-size: 10pt; color: #000; background: #fff; }
.page { width: 210mm; min-height: 297mm; margin: 0 auto; padding: 20mm 18mm 20mm 18mm; }
.title-block { text-align: center; margin-bottom: 14pt; }
.title-block h1 { font-size: 16pt; font-weight: bold; line-height: 1.3; margin-bottom: 12pt; }
.authors { display: flex; justify-content: center; flex-wrap: wrap; gap: 0 24pt; margin-bottom: 8pt; }
.author { text-align: center; font-size: 9.5pt; line-height: 1.6; }
.author .name { font-size: 11pt; font-weight: bold; }
.teaminfo { font-size: 9pt; margin-top: 6pt; }
.body-columns { column-count: 2; column-gap: 14pt; text-align: justify; hyphens: auto; }
h2.section { font-size: 10pt; font-weight: bold; text-transform: uppercase; text-align: center; margin: 10pt 0 4pt 0; break-after: avoid; column-span: none; }
h3.subsection { font-size: 10pt; font-style: italic; font-weight: bold; margin: 8pt 0 3pt 0; break-after: avoid; }
h4.subsubsection { font-size: 10pt; font-style: italic; margin: 6pt 0 2pt 0; break-after: avoid; }
p { font-size: 10pt; line-height: 1.45; margin-bottom: 5pt; text-indent: 12pt; }
p.first { text-indent: 0; }
p.noindent { text-indent: 0; }
p.equation { text-indent: 0; margin: 4pt 0; text-align: center; font-style: italic; }
ul, ol { font-size: 10pt; line-height: 1.45; margin: 4pt 0 5pt 18pt; }
li { margin-bottom: 2pt; }
table { width: 100%; border-collapse: collapse; font-size: 8.5pt; margin: 6pt 0; break-inside: avoid; }
caption { font-size: 8.5pt; font-weight: bold; text-align: center; caption-side: top; margin-bottom: 3pt; text-transform: uppercase; }
th, td { border: 1px solid #555; padding: 2pt 4pt; text-align: left; vertical-align: top; }
th { background: #eee; font-weight: bold; }
.references p { text-indent: 0; padding-left: 14pt; text-indent: -14pt; margin-bottom: 3pt; font-size: 9pt; }
pre, code { font-family: "Courier New", monospace; font-size: 8.5pt; }
pre { background: #f5f5f5; border: 1px solid #ccc; padding: 4pt 6pt; margin: 4pt 0; white-space: pre-wrap; }
@media print { body { padding: 0; } .page { width: 100%; } }"""


def _html_inline(text: str) -> str:
    """Convert inline Markdown to HTML. Does NOT escape &-entities (kept as-is)."""
    # Escape < and > only (preserve &entities; written by authors)
    text = text.replace("<", "&lt;").replace(">", "&gt;")
    # Inline code first (protect contents)
    parts = re.split(r"(`[^`\n]+`)", text)
    result = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            result.append("<code>" + part[1:-1] + "</code>")
        else:
            p = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", part)
            p = re.sub(r"__(.+?)__",      r"<strong>\1</strong>", p)
            p = re.sub(r"\*(.+?)\*",      r"<em>\1</em>",         p)
            p = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<em>\1</em>",   p)
            p = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', p)
            result.append(p)
    return "".join(result)


def _html_table(rows: list[str]) -> str:
    def parse_row(r):
        return [c.strip() for c in r.strip().strip("|").split("|")]

    clean = [r for r in rows if r.strip()]
    if not clean:
        return ""
    header    = parse_row(clean[0])
    ncols     = len(header)
    data_rows = clean[2:]   # skip the separator line

    # Detect caption from a preceding "Table N — ..." bold line (not in rows)
    lines = ["<table>"]
    thead = "<thead><tr>" + "".join(f"<th>{_html_inline(c)}</th>" for c in header) + "</tr></thead>"
    lines.append(thead)
    lines.append("<tbody>")
    for row_str in data_rows:
        cells = parse_row(row_str)
        while len(cells) < ncols:
            cells.append("")
        cells = cells[:ncols]
        lines.append("<tr>" + "".join(f"<td>{_html_inline(c)}</td>" for c in cells) + "</tr>")
    lines.append("</tbody>")
    lines.append("</table>")
    return "\n".join(lines)


def md_to_html_body(md: str) -> str:
    """Convert combined Markdown to IEEE-style HTML body (no title block)."""
    lines = md.splitlines()

    # Skip metadata header: everything up to (and including) the first --- divider
    start = 0
    for j, line in enumerate(lines):
        if re.match(r"^-{3,}\s*$", line):
            start = j + 1
            break
    lines = lines[start:]

    out          = []
    after_hdg    = False   # emit p.first on next paragraph
    in_refs      = False   # inside references div
    in_code      = False   # inside fenced code block
    pending_cap  = None    # caption text to attach to next table

    i = 0
    while i < len(lines):
        line = lines[i]

        # ── Fenced code block ─────────────────────────────────────────────────
        if re.match(r"^```", line):
            if not in_code:
                out.append("<pre>")
                in_code = True
            else:
                out.append("</pre>")
                in_code = False
            i += 1
            continue

        if in_code:
            out.append(line.replace("<", "&lt;").replace(">", "&gt;"))
            i += 1
            continue

        # ── Table ─────────────────────────────────────────────────────────────
        if re.match(r"^\s*\|", line):
            tbl_lines = []
            while i < len(lines) and re.match(r"^\s*\|", lines[i]):
                tbl_lines.append(lines[i])
                i += 1
            tbl_html = _html_table(tbl_lines)
            if pending_cap:
                tbl_html = tbl_html.replace(
                    "<table>",
                    f"<table>\n<caption>{_html_inline(pending_cap)}</caption>",
                    1,
                )
                pending_cap = None
            out.append(tbl_html)
            after_hdg = False
            continue

        # ── Heading ───────────────────────────────────────────────────────────
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            level = len(m.group(1))
            text  = re.sub(r"\s+#+\s*$", "", m.group(2).strip())

            if level == 1:
                pass  # document title handled in title-block

            elif level == 2:
                if in_refs:
                    out.append("</div>")
                    in_refs = False
                in_refs = "reference" in text.lower()
                if in_refs:
                    out.append('<h2 class="section">References</h2>')
                    out.append('<div class="references">')
                else:
                    out.append(f'<h2 class="section">{_html_inline(text)}</h2>')
                after_hdg = True

            elif level == 3:
                out.append(f'<h3 class="subsection">{_html_inline(text)}</h3>')
                after_hdg = True

            elif level == 4:
                out.append(f'<h4 class="subsubsection">{_html_inline(text)}</h4>')
                after_hdg = True

            elif level >= 5:
                # Treat as a labelled sub-paragraph heading (italic, small)
                out.append(f'<h4 class="subsubsection">{_html_inline(text)}</h4>')
                after_hdg = True

            i += 1
            continue

        # ── Horizontal rule ───────────────────────────────────────────────────
        if re.match(r"^[-*_]{3,}\s*$", line):
            i += 1
            continue

        # ── Blank line ────────────────────────────────────────────────────────
        if not line.strip():
            i += 1
            continue

        # ── List ──────────────────────────────────────────────────────────────
        if re.match(r"^\s*[-*+]\s", line) or re.match(r"^\s*\d+[.)]\s", line):
            is_ol = bool(re.match(r"^\s*\d+[.)]\s", line))
            tag   = "ol" if is_ol else "ul"
            pat   = r"^\s*\d+[.)]\s+(.*)" if is_ol else r"^\s*[-*+]\s+(.*)"
            items = []
            while i < len(lines):
                m2 = re.match(pat, lines[i])
                if m2:
                    items.append(f"<li>{_html_inline(m2.group(1))}</li>")
                    i += 1
                elif not lines[i].strip():
                    i += 1
                    break
                else:
                    break
            out.append(f"<{tag}>" + "".join(items) + f"</{tag}>")
            after_hdg = False
            continue

        # ── Equation line (indented with &nbsp; prefix) ───────────────────────
        if line.startswith("&nbsp;"):
            eq_text = re.sub(r"^(&nbsp;|\s)+", "", line).strip()
            out.append(f'<p class="equation">{_html_inline(eq_text)}</p>')
            after_hdg = False
            i += 1
            continue

        # ── Plain paragraph ───────────────────────────────────────────────────
        para_lines = []
        while i < len(lines):
            ln = lines[i]
            if not ln.strip():
                break
            if re.match(r"^[#`]", ln):
                break
            if re.match(r"^\s*\|", ln):
                break
            if re.match(r"^[-*_]{3,}\s*$", ln):
                break
            if re.match(r"^\s*[-*+]\s", ln) or re.match(r"^\s*\d+[.)]\s", ln):
                break
            if ln.startswith("&nbsp;"):
                break
            para_lines.append(ln)
            i += 1

        if para_lines:
            text = " ".join(para_lines)
            cls  = "first" if after_hdg else ""
            tag  = f'<p class="{cls}">' if cls else "<p>"
            out.append(f"{tag}{_html_inline(text)}</p>")
            after_hdg = False

    if in_refs:
        out.append("</div>")

    return "\n".join(out)


def build_html_document(
    md: str,
    team_no: str,
    members: list[tuple[str, str]],
    timestamp: str,
) -> str:
    body = md_to_html_body(md)

    author_blocks = "\n".join(
        f'<div class="author"><span class="name">{name}</span><br>'
        f"UWA University<br>Perth, Australia<br>"
        f"{sid}@student.UWA.edu.au</div>"
        for name, sid in members
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>CITS4404 Part 1</title>
<style>
{_HTML_CSS}
</style>
</head>
<body>
<div class="page">

<div class="title-block">
<h1>CITS4404 Team Project &mdash; Part 1<br>Nature-Inspired Algorithms: Literature Review</h1>
<div class="authors">
{author_blocks}
</div>
<p class="teaminfo"><strong>Team Number:</strong> {team_no} &nbsp;&nbsp;&nbsp; <strong>Generated:</strong> {timestamp}</p>
</div>

<div class="body-columns">

{body}

</div>
</div>
</body>
</html>
"""


# ── Main ──────────────────────────────────────────────────────────────────────

def combine():
    files = find_synopsis_files()

    if not files:
        print(f"No synopsis files found matching: {SYNOPSIS_GLOB}")
        print("Expected: Part1/<Name>/part1-<Name>.md")
        return

    print(f"Found {len(files)} synopsis file(s):")
    for f in files:
        flag = "[ok]" if os.path.getsize(f) > 200 else "[!] (looks empty/stub)"
        print(f"  {flag}  {f}")

    # Preserve any existing conclusions section so team edits survive re-runs
    conclusions = load_existing_conclusions() or placeholder_conclusions()

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    # ── Write Markdown ────────────────────────────────────────────────────────
    md = build_markdown(files, conclusions)
    with open(OUTPUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md)
    print(f"\n[ok] Markdown -> {OUTPUT_MD}")

    # ── Write LaTeX ───────────────────────────────────────────────────────────
    tex = build_latex_document(md, TEAM_NUMBER, MEMBERS, timestamp)
    with open(OUTPUT_TEX, "w", encoding="utf-8") as fh:
        fh.write(tex)
    print(f"[ok] LaTeX   -> {OUTPUT_TEX}")
    print(f"     Compile with: pdflatex {OUTPUT_TEX}")

    # ── Write HTML ────────────────────────────────────────────────────────────
    html = build_html_document(md, TEAM_NUMBER, MEMBERS, timestamp)
    with open(OUTPUT_HTML, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"[ok] HTML    -> {OUTPUT_HTML}")

    # ── Warnings ─────────────────────────────────────────────────────────────
    known_members = ["Jacob", "Janelle", "QiMing", "Zaya"]
    missing = [n for n in known_members if not any(n.lower() in f.lower() for f in files)]
    if missing:
        print(f"\n[!]  Still missing synopses from: {', '.join(missing)}")

    print(f"\n   Synopses included : {len(files)}")


if __name__ == "__main__":
    combine()
