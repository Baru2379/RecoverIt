"""Summarize a recovery CSV and export the three assignment charts."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd


def create_charts(log_path):
    log = pd.read_csv(log_path)
    if not {"type", "offset", "status", "size_bytes"}.issubset(log.columns):
        raise ValueError("Choose a RecoverIt recovery log with the required columns.")
    found = log.loc[log["status"].eq("recovered")].copy()
    found["type"] = found["type"].str.upper()
    for column in ("offset", "size_bytes"):
        found[column] = pd.to_numeric(found[column], errors="raise")
        values = found[column].to_numpy(dtype=float)
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Invalid recovered-file values in {column}.")

    charts = Path(log_path).parent / "charts"
    charts.mkdir(exist_ok=True)
    counts = found["type"].value_counts().reindex(["JPG", "PDF"], fill_value=0)
    sizes = found["size_bytes"].to_numpy(dtype=float)

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    bars = ax.bar(counts.index, counts.values, color=["#196B82", "#C56B25"])
    ax.bar_label(bars)
    ax.set(title="Recovered files by type", xlabel="File type", ylabel="Files recovered")
    ax.set_ylim(0, max(1, counts.max()) * 1.25)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    fig.savefig(charts / "recovered_by_type.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    ax.hist(sizes, bins="auto", color="#196B82", edgecolor="white")
    ax.set(title="Distribution of recovered file sizes", xlabel="File size (bytes)", ylabel="Files recovered")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    if not sizes.size:
        ax.text(0.5, 0.5, "No recovered files", transform=ax.transAxes, ha="center")
    fig.savefig(charts / "size_histogram.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4), layout="constrained")
    for kind, group in found.groupby("type"):
        ax.scatter(group["offset"], group["size_bytes"], label=kind, s=75)
    ax.set(title="Recovered file sizes by image offset", xlabel="Image offset (bytes)", ylabel="File size (bytes)")
    if sizes.size:
        ax.legend()
    else:
        ax.text(0.5, 0.5, "No recovered files", transform=ax.transAxes, ha="center")
    fig.savefig(charts / "offset_scatter.png", dpi=160)
    plt.close(fig)

    print(f"Recovered files: {len(found)} | Other candidates: {len(log) - len(found)}")
    if sizes.size:
        print(f"Size (bytes): min {sizes.min():g}, median {np.median(sizes):g}, "
              f"mean {sizes.mean():g}, max {sizes.max():g}")
        print(f"Offsets (bytes): {found['offset'].min():g} to {found['offset'].max():g}")
    print(f"Charts saved to {charts}")
