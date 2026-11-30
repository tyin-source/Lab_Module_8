# Compose the four A5 figure groups from the analysis figures, one image per group with
# (a), (b), ... panel labels, sized for a letter page. Run after the analysis scripts.
#
# Usage (from the repository root): python tools/make_a5_figures.py
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "docs" / "figures" / "module_08"
OUT = SRC / "a5"

GROUPS = {
    "a5_fig1_boundary_control": dict(
        size=(13, 13.6), grid=(2, 2), heights=[9.0, 4.6], panels=[
            ((0, slice(0, 2)), "control_s18_3_7_comparison_groups.png"),
            ((1, 0), "sim_control_p_pi100.png"),
            ((1, 1), "course_sim_s19_p_pi100.png")]),
    "a5_fig2_characteristic_lengths": dict(
        size=(6.0, 4.3), grid=(1, 1), panels=[((0, 0), "angstrom_production_lengths.png")]),
    "a5_fig3_spatial_fits": dict(
        size=(12, 10.4), grid=(2, 1), heights=[1.72, 0.8], panels=[
            ((0, 0), "angstrom_production_spatial.png"),
            ((1, 0), "angstrom_production_frequency.png")]),
    "a5_fig4_integrated_comparison": dict(
        size=(12.9, 5.8), grid=(1, 3), panels=[
            ((0, 0), "angstrom_production_p300_theory_matched.png"),
            ((0, 1), "sim_rod_p300_independent.png"),
            ((0, 2), "course_sim_p300_comparison.png")]),
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, g in GROUPS.items():
        fig = plt.figure(figsize=g["size"])
        gs = fig.add_gridspec(*g["grid"], height_ratios=g.get("heights"), width_ratios=g.get("widths"),
                              hspace=0.06, wspace=0.07)
        single = len(g["panels"]) == 1
        for k, (pos, src) in enumerate(g["panels"]):
            ax = fig.add_subplot(gs[pos])
            ax.imshow(mpimg.imread(SRC / src))
            ax.set_axis_off()
            if not single:
                # label in the margin, left of the panel, so it never covers a title
                ax.text(-0.006, 1.0, f"({chr(97 + k)})", transform=ax.transAxes, fontsize=15,
                        fontweight="bold", va="top", ha="right")
        out = OUT / f"{name}.png"
        fig.savefig(out, dpi=200, bbox_inches="tight", pad_inches=0.05)
        plt.close(fig)
        print(out.relative_to(REPO), "<-", ", ".join(p[1] for p in g["panels"]))


if __name__ == "__main__":
    main()
