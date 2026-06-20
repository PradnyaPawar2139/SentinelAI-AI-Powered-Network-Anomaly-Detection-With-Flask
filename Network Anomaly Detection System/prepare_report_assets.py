from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from model import CLASSES, DATASET_PATH, train_model


BASE = Path(__file__).resolve().parent
ASSETS = BASE / "docs" / "assets"


def main():
    bundle = train_model()
    metrics = bundle.metrics
    frame = pd.read_csv(DATASET_PATH)
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ASSETS / "report_data.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    counts = frame["label"].value_counts().reindex(CLASSES, fill_value=0)
    fig, ax = plt.subplots(figsize=(8.6, 3.7))
    ax.bar(counts.index, counts.values, color=["#20BFC1", "#F6B84B", "#F45B69", "#8D6CF2", "#3987D8"])
    ax.set_title("Dataset class distribution", loc="left", weight="bold")
    ax.set_ylabel("Network events")
    ax.grid(axis="y", alpha=.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ASSETS / "class_distribution.png", dpi=170)
    plt.close(fig)

    cm = np.array(metrics["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(6.7, 5.3))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(CLASSES)), CLASSES, rotation=30, ha="right")
    ax.set_yticks(range(len(CLASSES)), CLASSES)
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("Actual label")
    ax.set_title("Confusion matrix", loc="left", weight="bold")
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, cm[i, j], ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() * .55 else "#17324A", weight="bold")
    fig.colorbar(im, ax=ax, fraction=.046)
    fig.tight_layout()
    fig.savefig(ASSETS / "confusion_matrix.png", dpi=170)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9.2, 3.2))
    ax.axis("off")
    boxes = [
        (0.02, "Traffic Input\nManual / CSV"),
        (0.22, "Validation &\nNormalization"),
        (0.42, "Feature\nPreprocessing"),
        (0.62, "Random Forest\nClassifier"),
        (0.82, "Alert, Severity\n& Dashboard"),
    ]
    for x, text in boxes:
        ax.text(x, .5, text, transform=ax.transAxes, ha="center", va="center", fontsize=10,
                color="white", weight="bold",
                bbox=dict(boxstyle="round,pad=.8", fc="#102A43", ec="#20BFC1", lw=1.5))
    for x in [.115, .315, .515, .715]:
        ax.annotate("", xy=(x + .07, .5), xytext=(x, .5), xycoords=ax.transAxes,
                    arrowprops=dict(arrowstyle="->", color="#167D9A", lw=2))
    ax.set_title("Solution architecture and data flow", loc="left", weight="bold", pad=12)
    fig.tight_layout()
    fig.savefig(ASSETS / "architecture.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("Report assets prepared.")


if __name__ == "__main__":
    main()
