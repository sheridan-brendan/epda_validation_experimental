# HamLib term-count analysis

From this directory, install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Rerun the full scaling experiment:

```bash
python run_pipeline.py
```

This fetches the chemistry and condensed-matter metadata CSVs into `metadata/chemistry/` and `metadata/condensedmatter/`, then regenerates the combined [overview](results/report.md), [PDF](results/scaling_report.pdf), and analysis tables under `results/`. The crawler defaults to one worker and at least half a second between request starts. After the first download, use `python run_pipeline.py --offline` to regenerate the results from cache. Use `--refresh` when you want to redownload cached CSVs.

Use `--dataset chemistry` or `--dataset condensedmatter` for a single collection. Use `--metadata-dir` to point to a single local cache or CSV and `--report-dir` to choose where the reports are written. When both collections run, the condensed-matter tables are under the report directory's `condensedmatter/` subdirectory.

`family_summary.csv` and `model_comparison.csv` summarize the directory-level screen. `size_summary.csv` records per-size maxima, M/n, and log₁₀(M/4ⁿ) at the maximum, alongside the positive-count median and quartiles. The condensed-matter `lattice_series.csv` compares fixed-linear and free-power predictions on the largest three qubit sizes, trained on smaller sizes. Its rows fix lattice type, boundary condition, transverse width where applicable, coupling, encoding, and onsite cutoff.

## Chemistry findings

Generate the slide-ready quartic plot from the checked-in standard electronic metadata:

```bash
python plot_standard_quartic.py --output-dir ./figures
```

The script writes a PNG and a vector PDF using the dependencies above. Edit the presentation settings near the top of the script to customize the plot.

The cached snapshot reproduces 33 directories and 3,678 encoded records. Three directories met the original six-size screen, and zero passed. All 90 standard and 55 transition-metal encoding triplets match exactly in qubit and term counts. Retaining only Jordan–Wigner leaves both median curves unchanged.

On the three largest sizes held out together, the standard family had a log RMSE of 0.289 for the fixed quartic fit and 0.314 for the finite-size-corrected power law. The transition-metal data favored the free power law (0.113) over the fixed quartic fit (0.590). These are retrospective predictions on the observed size range. The two electronic families have a structural O(n⁴) support bound for fully encoded one- and two-body Hamiltonians. The standard family's fitted limiting exponent of 4.48 is a finite-range description. At fixed geometry, spacing label R1.0, and STO-6G basis, the linear hydrogen series provides 17 sizes from 4 to 120 qubits and tracks a fixed quartic fit closely (tail log RMSE 0.001).

The pooled vibrational directory includes 501 energy Hamiltonians and 1,188 dipole operators. Its aggregate curve mixes different operators, molecules, encodings, and truncations. None of the 107 controlled energy series has six positive qubit sizes, so their scaling remains unresolved under this screen.

## Condensed-matter findings

Generate the slide-ready linear fit for periodic 1D Fermi–Hubbard at U/t = 4 in Jordan–Wigner encoding:

```bash
python plot_fermi_hubbard_linear.py --output-dir ./figures
```

The script reads the checked-in metadata and writes a PNG and a vector PDF.

The metadata snapshot contains 51,492 encoded rows. Coupling and encoding variants can share identical counts. For example, all 4,896 matched Fermi–Hubbard triplets agree across BK, JW, and parity. No pooled family passes the super-polynomial screen. The linear fits on controlled series have median tail log RMSE between 0.003 and 0.006, with larger prediction errors in some open-boundary 3D series.

| Model | Encoded rows | Max observed M/n | Structural cap | Violations |
|---|---:|---:|---|---:|
| TFIM | 7,326 | 4.00 | 4n | 0 |
| Heisenberg | 5,698 | 10.00 | 10n | 0 |
| Fermi–Hubbard | 14,688 | 7.56 | 7.5n + 1 | 0 |
| Bose–Hubbard | 23,780 | 290.04 | O(n) at fixed onsite cutoff and encoding | — |

For lattices with degree at most six, the spin models have at most 3n edges, with one Pauli string per TFIM edge or three per Heisenberg edge, plus at most n field terms. If a Fermi–Hubbard lattice has L sites, then n = 2L. Each edge contributes at most four hopping strings across both spins, and each onsite interaction contributes at most three nonidentity strings. This gives at most 15L + 1 terms, including a shared identity. Full BK and parity encodings preserve the Jordan–Wigner support count. For Bose–Hubbard, each site or edge expands over a fixed-size local register when the cutoff and encoding are fixed, so the number of local terms scales linearly with the number of sites. The prefactor can vary substantially.

For a size sweep with comparable conditions, the periodic 1D TFIM and Heisenberg series at h = 1 cover 52 sizes each up to 1,000 qubits. The periodic 1D Fermi–Hubbard series at U = 4 in JW covers 52 sizes up to 2,000 qubits. The periodic 1D Bose–Hubbard series at U = 10, cutoff 8, and Gray encoding covers 52 sizes up to 3,000 qubits and 294,001 terms. Bose–Hubbard provides a higher-M linear-scaling contrast to the spin and fermionic series. The matched electronic hydrogen series provides a quartic-scaling contrast.

These are benchmarks for output term count. A runtime study still needs inputs in the theorem's representation and measurements of runtime, n, and actual M. See [HamLib, sections 2.3 and 2.4](../papers/hamlib.pdf).
