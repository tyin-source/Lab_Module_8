# Build the A5 LaTeX source and PDF from docs/assessments/a5_angstrom_derivation_plan.md.
#
# pandoc (markdown -> LaTeX) + XeLaTeX. The title, name/team/date line become the LaTeX
# title block; images are placed inline (no floats); tables are set in a smaller font.
#
# Usage (from the repository root): python tools/make_a5_pdf.py
# Output: docs/assessments/a5_angstrom.tex and docs/assessments/a5_angstrom.pdf
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "docs" / "assessments" / "a5_angstrom_derivation_plan.md"
OUT_DIR = SRC.parent
TEX = OUT_DIR / "a5_angstrom.tex"

HEADER = r"""
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{\footnotesize}
\usepackage{titlesec}
\titlespacing*{\section}{0pt}{1.1ex plus .4ex}{.6ex}
\titlespacing*{\subsection}{0pt}{1ex plus .4ex}{.5ex}
\setlength{\parskip}{0.45ex}
"""


LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")


def visible_len(cell):
    """Rough printed length of a table cell: drop markdown/LaTeX markup."""
    c = re.sub(r"\$[^$]*\$", "xxxx", cell)
    c = re.sub(r"[`*]|\\[a-zA-Z]+", "", c)
    return len(c.strip())


def pandoc_friendly(text):
    """GitHub-style markdown -> pandoc markdown: a blank line before every list, and pipe
    tables whose separator dashes follow the content, so wide tables get sensible
    relative column widths and wrap inside the page."""
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith("|"):
            block = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                block.append(lines[i])
                i += 1
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in block]
            sep = rows[1]
            body_rows = [r for k, r in enumerate(rows) if k != 1]
            widths = []
            for j in range(len(sep)):
                n = max(visible_len(r[j]) if j < len(r) else 0 for r in body_rows)
                widths.append(max(4, min(48, n)) + (9 if j == 0 else 3))   # padding; the first
                # (label) column gets more, so bold row labels such as 'PI, selected' stay on one line
            new_sep = []
            for j, cell in enumerate(sep):
                left, right = cell.startswith(":"), cell.endswith(":")
                d = "-" * widths[j]
                new_sep.append((":" if left else "") + d + (":" if right else ""))
            indent = block[0][:len(block[0]) - len(block[0].lstrip())]
            block[1] = indent + "|" + "|".join(new_sep) + "|"
            if out and out[-1].strip():
                out.append("")
            out.extend(block)
            continue
        if LIST_RE.match(line) and out and out[-1].strip() and not LIST_RE.match(out[-1]) \
                and not out[-1].startswith((" ", "\t")):
            out.append("")
        out.append(line)
        i += 1
    return "\n".join(out) + "\n"


def main():
    md = SRC.read_text()
    lines = md.splitlines()
    title = lines[0].lstrip("# ").strip()
    info = lines[2].strip()                       # "Phys 39, Module 8. *Name:* ... *Date:* ..."
    m = re.search(r"\*Date:\*\s*(.+)$", info)
    date = m.group(1).strip() if m else ""
    author = re.sub(r"\s*·\s*\*Date:\*.*$", "", info).replace("*", "")
    body = "\n".join(lines[3:])
    body = re.sub(r"!\[[^\]]*\]\(", "![](", body)  # plain inline images, no numbered floats
    body = pandoc_friendly(body)
    tmp = OUT_DIR / "_a5_build.md"
    tmp.write_text(body)
    (OUT_DIR / "_a5_header.tex").write_text(HEADER)
    try:
        subprocess.run(["pandoc", str(tmp), "-s", "-o", str(TEX), "--from", "markdown+pipe_tables+tex_math_dollars",
                        "--metadata", f"title={title}", "--metadata", f"author={author}",
                        "--metadata", f"date={date}",
                        "-V", "mainfont=DejaVu Serif", "-V", "monofont=DejaVu Sans Mono",
                        "-V", "geometry:margin=2cm", "-V", "fontsize=10pt",
                        "-V", "colorlinks=true", "-V", "linkcolor=blue", "-V", "urlcolor=blue",
                        "-H", str(OUT_DIR / "_a5_header.tex"), "--columns=100"], check=True)
        # the figures are referenced relative to docs/assessments; compile there (twice for references)
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", TEX.name],
                               cwd=OUT_DIR, capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout[-3000:])
                raise SystemExit("xelatex failed")
    finally:
        tmp.unlink(missing_ok=True)
        (OUT_DIR / "_a5_header.tex").unlink(missing_ok=True)
        for ext in (".aux", ".log", ".out", ".toc"):
            (OUT_DIR / f"a5_angstrom{ext}").unlink(missing_ok=True)
    print(TEX.relative_to(REPO), "and", TEX.with_suffix(".pdf").relative_to(REPO))


if __name__ == "__main__":
    main()
