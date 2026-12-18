"""Plot reported ambulance-time improvements from the project brief."""
from pathlib import Path
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent / "results.png"
labels = ["Bubble vs siren-only\n(Centar; not significant)",
          "Bubble vs no-siren\n(Centar; significant)"]
# Ranges are quoted in docs/report/BRIEF.md; positive values mean faster.
low = [8, 21]
high = [12, 62]
fig, ax = plt.subplots(figsize=(7.4, 3.4))
y = [1, 0]
for yi, lo, hi in zip(y, low, high):
    ax.hlines(yi, lo, hi, color="#176b87", linewidth=3)
    ax.vlines([lo, hi], yi - 0.08, yi + 0.08, color="#176b87", linewidth=2)
ax.set_yticks(y, labels)
ax.set_xlabel("Reported reduction in ambulance duration (seconds)")
ax.set_title("Centar result ranges reported in the brief")
ax.set_xlim(0, 70)
ax.grid(axis="x", color="#d8dee4", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(OUT, dpi=180, bbox_inches="tight")
