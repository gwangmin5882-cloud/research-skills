"""Makes two example figures: bad_figure.pdf (overlapping labels, clipped text, tiny font) and good_figure.pdf."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["pdf.fonttype"] = 42


def bad():
    fig, ax = plt.subplots(figsize=(3.35, 2.4))
    xs = ["Baseline", "Proposed method A", "Proposed method B", "Proposed A + augmentation"]
    ys = [0.80, 0.82, 0.84, 0.841]
    ax.bar(range(4), ys, color="#0072B2")
    ax.set_xticks(range(4))
    ax.set_xticklabels(xs)  # long labels, no rotation: they run into each other
    ax.set_ylim(0.78, 0.86)
    ax.set_ylabel("Accuracy")
    ax.text(2.0, 0.846, "Method B 0.840", fontsize=8)
    ax.text(2.2, 0.8455, "A+aug 0.841", fontsize=8)  # label on top of the previous one
    ax.text(3.1, 0.795, "n = 5 seeds, error bars: 95% CI", fontsize=3.5)  # tiny
    ax.text(-0.9, 0.80, "clipped label at the left edge", fontsize=7)
    fig.savefig("bad_figure.pdf")
    plt.close(fig)


def good():
    fig, ax = plt.subplots(figsize=(3.35, 2.4), layout="constrained")
    xs = ["Baseline", "A", "B", "A+aug."]
    ys = [0.80, 0.82, 0.84, 0.841]
    ax.bar(range(4), ys, color="#0072B2")
    ax.set_xticks(range(4))
    ax.set_xticklabels(xs)
    ax.set_ylim(0.78, 0.86)
    ax.set_ylabel("Accuracy")
    for i, y in enumerate(ys):
        ax.text(i, y + 0.002, f"{y:.3f}", ha="center", fontsize=7)
    fig.savefig("good_figure.pdf")
    plt.close(fig)


if __name__ == "__main__":
    bad()
    good()
