"""Make a slide-ready quartic scaling plot from HamLib electronic metadata."""

import argparse
from collections import defaultdict
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
import numpy as np

METADATA_ROOT = Path(__file__).resolve().parent / "metadata"
STANDARD_CSV = Path("electronic/standard/chemistry_electronic_standard.csv")

# Presentation settings
FIGURE_SIZE = (12.8, 7.2)
SUBTITLE = r"HamLib electronic/standard  •  Theoretical upper bound  $O(n^4)$"
POINT_COLOR = "#126d86"
FIT_COLOR = "#ad4b13"
TEXT_COLOR = "#12283c"
QUBIT_TICKS = [4, 8, 16, 32, 64]
TERM_TICKS = [10, 100, 1_000, 10_000, 100_000, 1_000_000]
PNG_DPI = 200


def default_metadata():
    current = METADATA_ROOT / "chemistry" / STANDARD_CSV
    legacy = METADATA_ROOT / STANDARD_CSV
    return legacy if not current.is_file() and legacy.is_file() else current


def read_medians(metadata):
    terms_by_size = defaultdict(list)
    seen = {}
    with metadata.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if not {"nqubits", "terms"}.issubset(rows.fieldnames or []):
            raise ValueError(f"{metadata} must contain nqubits and terms columns.")
        for row in rows:
            n, m = int(row["nqubits"]), int(row["terms"])
            if n <= 0 or m < 0:
                raise ValueError(f"Invalid qubit or term count on line {rows.line_num}.")
            identity = (row.get("File"), row.get("Dataset"))
            if all(identity):
                if identity in seen:
                    if seen[identity] != (n, m):
                        raise ValueError(f"Conflicting counts for {identity} on line {rows.line_num}.")
                    continue
                seen[identity] = (n, m)
            if m > 0:
                terms_by_size[n].append(m)

    if len(terms_by_size) < 2:
        raise ValueError("Need positive term counts at two or more qubit sizes.")
    sizes = sorted(terms_by_size)
    return np.array(sizes), np.array([np.median(terms_by_size[n]) for n in sizes])


def plot(metadata, output_dir):
    qubits, medians = read_medians(metadata)

    # Fit log(M) = log(a) + 4 log(n), weighting every qubit size equally.
    coefficient = np.exp(np.mean(np.log(medians) - 4 * np.log(qubits)))
    grid = np.geomspace(qubits[0], qubits[-1], 250)
    fitted = coefficient * grid**4

    fig, ax = plt.subplots(figsize=FIGURE_SIZE, facecolor="white")
    fig.subplots_adjust(left=0.14, right=0.94, top=0.85, bottom=0.15)
    fig.text(0.14, 0.92, SUBTITLE, fontsize=16, color="#40566a", va="top")
    ax.set(
        xscale="log", yscale="log",
        xlim=(qubits[0] / 1.13, qubits[-1] * 1.13),
        ylim=(min(medians.min(), fitted.min()) / 1.5, max(medians.max(), fitted.max()) * 1.8),
    )
    observed = ax.scatter(
        qubits, medians, s=76, color=POINT_COLOR, edgecolor="white",
        linewidth=1, zorder=3, label="Median at each qubit count",
    )
    (fit,) = ax.plot(
        grid, fitted, color=FIT_COLOR, lw=3, zorder=2,
        label=rf"Quartic fit  $M = {coefficient:.3g}n^4$",
    )

    ax.xaxis.set_major_locator(FixedLocator(QUBIT_TICKS))
    ax.yaxis.set_major_locator(FixedLocator(TERM_TICKS))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}"))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y", color="#dce4eb", linewidth=1)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["bottom", "left"]].set_color("#9aaebf")
    ax.tick_params(axis="both", labelsize=13, colors=TEXT_COLOR, length=0, pad=8)
    ax.set_xlabel("Qubits, $n$", fontsize=16, color=TEXT_COLOR, labelpad=10)
    ax.set_ylabel("Pauli terms, $M$", fontsize=16, color=TEXT_COLOR, labelpad=13)
    ax.legend(handles=[observed, fit], loc="upper left", frameon=False, fontsize=14)

    output_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_dir / "electronic-standard-quartic.png", dpi=PNG_DPI)
    fig.savefig(output_dir / "electronic-standard-quartic.pdf")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=default_metadata())
    parser.add_argument("--output-dir", type=Path, default=Path.cwd())
    args = parser.parse_args()
    plot(args.metadata, args.output_dir)
