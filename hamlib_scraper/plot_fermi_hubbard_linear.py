"""Make a slide-ready linear scaling plot for 1D Fermi–Hubbard."""

import argparse
from pathlib import Path
import re

from plot_standard_quartic import METADATA_ROOT, read_medians, save_scaling_plot

DEFAULT_METADATA = METADATA_ROOT / "condensedmatter/fermihubbard/condensedmatter_fermihubbard.csv"

# Select one lattice, coupling and encoding across all chain lengths.
DATASET_PATTERN = re.compile(r"/fh-graph-1D-grid-pbc-qubitnodes_Lx-\d+_U-4_enc-jw")
SUBTITLE = (
    r"HamLib Fermi–Hubbard  •  Periodic 1D, $U/t=4$, Jordan–Wigner  •  "
    r"Theoretical upper bound  $O(n)$"
)
QUBIT_TICKS = [4, 10, 25, 50, 100, 250, 500, 1_000, 2_000]
TERM_TICKS = [10, 30, 100, 300, 1_000, 3_000]


def plot(metadata, output_dir):
    qubits, medians = read_medians(metadata, dataset_matches=DATASET_PATTERN.fullmatch)
    save_scaling_plot(
        qubits, medians, output_dir / "fermi-hubbard-linear",
        exponent=1, fit_name="Linear fit", subtitle=SUBTITLE,
        qubit_ticks=QUBIT_TICKS, term_ticks=TERM_TICKS,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--output-dir", type=Path, default=Path.cwd())
    args = parser.parse_args()
    plot(args.metadata, args.output_dir)
