"""
lab_style.py - one call gives matplotlib the lab's figure conventions.

    import sys; sys.path.insert(0, "<this folder>")
    import lab_style
    fig, ax = lab_style.figure("single", height_mm=60)     # or "double", or a width in mm
    ax.plot(...)
    lab_style.panel_label(ax, "a")
    lab_style.save(fig, "fig_example")                      # fig_example.pdf (vector, TrueType fonts) + fig_example.png (300 dpi)

Defaults (change them here or pass arguments; the lab profile has the authoritative values):
  single column 85 mm, double column 175 mm, text 7 pt (6 pt minimum), line width 0.8 pt,
  Okabe-Ito colour-blind safe palette, Arial / Helvetica if installed, DejaVu Sans otherwise,
  fonts embedded as TrueType (pdf.fonttype 42) so journals do not get Type 3 fonts.
Only matplotlib is needed.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

MM = 1 / 25.4
WIDTHS_MM = {"single": 85.0, "double": 175.0}
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#56B4E9", "#CC79A7", "#F0E442", "#000000"]
TEXT_PT = 7.0
MIN_PT = 6.0


def _font():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Arial", "Helvetica", "Liberation Sans", "Malgun Gothic", "NanumGothic", "AppleGothic", "Noto Sans CJK KR", "DejaVu Sans"):
        if name in have:
            return name
    return "DejaVu Sans"


def apply(text_pt=TEXT_PT, palette=None, font=None):
    plt.rcParams.update({
        "font.family": [font or _font(), "DejaVu Sans"],
        "font.size": text_pt, "axes.labelsize": text_pt, "axes.titlesize": text_pt,
        "xtick.labelsize": text_pt - 0.5, "ytick.labelsize": text_pt - 0.5, "legend.fontsize": text_pt - 0.5,
        "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "lines.linewidth": 0.8, "lines.markersize": 3.5, "patch.linewidth": 0.5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.unicode_minus": False,
        "axes.prop_cycle": matplotlib.cycler(color=palette or OKABE_ITO),
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "savefig.dpi": 300, "figure.dpi": 150,
    })


def figure(width="single", height_mm=60.0, nrows=1, ncols=1, **kw):
    """Figure at the final column width; returns (fig, ax) or (fig, axes)."""
    apply()
    w_mm = WIDTHS_MM.get(width, width) if isinstance(width, str) else float(width)
    if isinstance(w_mm, str):
        raise ValueError("width must be 'single', 'double' or a number in mm")
    fig, axes = plt.subplots(nrows, ncols, figsize=(w_mm * MM, height_mm * MM), layout="constrained", **kw)
    return fig, axes


def panel_label(ax, letter, size=8):
    ax.text(-0.02, 1.04, letter, transform=ax.transAxes, fontsize=size, fontweight="bold", va="bottom", ha="right")


def save(fig, stem, png=True):
    fig.savefig(stem + ".pdf")
    if png:
        fig.savefig(stem + ".png", dpi=300)
    return stem + ".pdf"
