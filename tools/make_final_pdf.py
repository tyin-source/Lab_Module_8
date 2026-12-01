# Export the final thermal-transport analysis (C6/F1 write-up) to PDF.
#
# docs/assessments/final_thermal_transport_analysis.md -> pandoc -> XeLaTeX
#   -> docs/assessments/final_thermal_transport_analysis.pdf
# Same conventions as tools/make_a5_pdf.py: the first line is the title, the third line the
# team/date line; images are inline with their bold "Figure N" captions below them.
#
# Usage (from the repository root): python tools/make_final_pdf.py
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
from make_a5_pdf import pandoc_friendly  # noqa: E402

SRC = REPO / "docs" / "assessments" / "final_thermal_transport_analysis.md"
OUT_DIR = SRC.parent
TEX = OUT_DIR / "final_thermal_transport_analysis.tex"

WIDTHS = {"final_apparatus_chain.png": "95%", "final_apparatus_photo.png": "62%",
          "final_instrument_history.png": "88%", "control_s18_3_7_comparison_groups.png": "66%",
          "final_production_record.png": "100%", "angstrom_p300_fits.png": "68%",
          "a5_fig3_spatial_fits.png": "80%", "final_k_h_mc.png": "82%",
          "a5_fig4_integrated_comparison.png": "100%"}

HEADER = r"""
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{\footnotesize}
\usepackage{titlesec}
\titlespacing*{\section}{0pt}{1.4ex plus .4ex}{.7ex}
\titlespacing*{\subsection}{0pt}{1.1ex plus .4ex}{.5ex}
\setlength{\parskip}{0.5ex}
\usepackage{fancyhdr}
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\fancyfoot[L]{\footnotesize T. Yin (TEC 10) -- final thermal-transport analysis}
\fancyfoot[R]{\footnotesize \thepage}
"""


def main():
    md = SRC.read_text()
    lines = md.splitlines()
    title = lines[0].lstrip("# ").strip()
    info = lines[2].strip()
    m = re.search(r"\*Date:\*\s*(.+)$", info)
    date = m.group(1).strip() if m else ""
    author = re.sub(r"\s*·\s*\*Date:\*.*$", "", info).replace("*", "")
    body = "\n".join(lines[3:])
    body = re.sub(r"!\[[^\]]*\]\(", "![](", body)
    # printed widths (GitHub ignores pandoc attributes, so they are added only here)
    for name, width in WIDTHS.items():
        body = re.sub(r"(!\[\]\([^)]*" + re.escape(name) + r"\))", r"\1{width=" + width + "}", body)
    body = pandoc_friendly(body)
    tmp = OUT_DIR / "_final_build.md"
    hdr = OUT_DIR / "_final_header.tex"
    tmp.write_text(body)
    hdr.write_text(HEADER)
    try:
        subprocess.run(["pandoc", str(tmp), "-s", "-o", str(TEX),
                        "--from", "markdown+pipe_tables+tex_math_dollars",
                        "--metadata", f"title={title}", "--metadata", f"author={author}",
                        "--metadata", f"date={date}",
                        "-V", "mainfont=DejaVu Serif", "-V", "monofont=DejaVu Sans Mono",
                        "-V", "geometry:margin=2cm", "-V", "fontsize=10pt",
                        "-V", "colorlinks=true", "-V", "linkcolor=blue", "-V", "urlcolor=blue",
                        "-H", str(hdr), "--columns=100"], check=True)
        for _ in range(2):
            r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", TEX.name],
                               cwd=OUT_DIR, capture_output=True, text=True)
            if r.returncode != 0:
                print(r.stdout[-3000:])
                raise SystemExit("xelatex failed")
    finally:
        tmp.unlink(missing_ok=True)
        hdr.unlink(missing_ok=True)
        for ext in (".aux", ".log", ".out", ".toc"):
            TEX.with_suffix(ext).unlink(missing_ok=True)
    print(TEX.relative_to(REPO), "and", TEX.with_suffix(".pdf").relative_to(REPO))


if __name__ == "__main__":
    main()
