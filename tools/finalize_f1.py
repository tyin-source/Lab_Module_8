# Fill the repository URL and the frozen commit into the F1 write-up and slides, then build
# both PDFs under their Moodle names.
#
#   python tools/finalize_f1.py --repo https://github.com/<user>/<repo> --commit <full hash>
#
# Edits in place:
#   docs/assessments/final_thermal_transport_analysis.md   (REPO_URL, FROZEN_SHORT, FROZEN_FULL)
#   docs/assessments/f1_slides/F1_slides.tex               (REPO_TEX, FROZEN_SHORT, FROZEN_FULL)
# The values used are recorded in docs/assessments/f1_frozen.json, so running the script again
# with a different commit or repository replaces them.
# Writes:
#   docs/assessments/final_thermal_transport_analysis.pdf (via tools/make_final_pdf.py)
#   docs/assessments/F1_Yin_writeup.pdf, docs/assessments/F1_Yin_slides.pdf
#
# Freeze first (commit and push the analysis), then run this with that commit's hash, then
# commit the filled-in sources and the PDFs. Both PDFs then cite the same frozen commit.
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MD = REPO / "docs" / "assessments" / "final_thermal_transport_analysis.md"
TEX = REPO / "docs" / "assessments" / "f1_slides" / "F1_slides.tex"
STATE = REPO / "docs" / "assessments" / "f1_frozen.json"
OUT_W = REPO / "docs" / "assessments" / "F1_Yin_writeup.pdf"
OUT_S = REPO / "docs" / "assessments" / "F1_Yin_slides.pdf"


def tex_text(url):
    """Repository URL as printable TeX text (no scheme, underscores escaped)."""
    return re.sub(r"^https?://", "", url).rstrip("/").replace("_", r"\_")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", required=True, help="https://github.com/<user>/<repo>")
    ap.add_argument("--commit", required=True, help="full 40-character hash of the frozen commit")
    a = ap.parse_args()
    url = a.repo.rstrip("/")
    if not re.fullmatch(r"[0-9a-f]{40}", a.commit):
        sys.exit("--commit must be the full 40-character hash")
    new = {"REPO_URL": url, "REPO_TEX": tex_text(url), "FROZEN_FULL": a.commit,
           "FROZEN_SHORT": a.commit[:7]}
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    for path in (MD, TEX):
        text = path.read_text()
        for key, value in new.items():
            text = text.replace(key, value)                  # first run: the placeholders
            if old.get(key) and old[key] != value:
                text = text.replace(old[key], value)         # later runs: the previous values
        path.write_text(text)
    STATE.write_text(json.dumps(new, indent=2) + "\n")
    # write-up: markdown -> PDF
    subprocess.run([sys.executable, str(REPO / "tools" / "make_final_pdf.py")], check=True)
    shutil.copyfile(MD.with_suffix(".pdf"), OUT_W)
    # slides: XeLaTeX twice, then clean the build files
    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", TEX.name],
                           cwd=TEX.parent, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout[-3000:])
            sys.exit("xelatex failed on the slides")
    shutil.copyfile(TEX.with_suffix(".pdf"), OUT_S)
    for ext in (".aux", ".log", ".nav", ".out", ".snm", ".toc", ".vrb"):
        TEX.with_suffix(ext).unlink(missing_ok=True)
    left = [p.name for p in (MD, TEX) if re.search(r"REPO_URL|REPO_TEX|FROZEN_(SHORT|FULL)", p.read_text())]
    if left:
        sys.exit(f"placeholders left in {left}")
    print(f"{OUT_W.relative_to(REPO)} and {OUT_S.relative_to(REPO)} cite {url} @ {a.commit[:7]}")


if __name__ == "__main__":
    main()
