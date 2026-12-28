#!/usr/bin/env python3
"""Plot the results of compare.sh.

Usage: python3 plot_compare.py [compare.csv] [output prefix]
Writes <prefix>_time.png and <prefix>_speedup.png (prefix defaults to the csv name).
"""
import csv
import os
import statistics
import sys
from collections import defaultdict

# plot settings
XT = [1, 2, 4, 8, 16, 32, 64, 128, 256]  # x-axis ticks (number of threads)
YT = [1, 4, 16, 64, 256]                 # y-axis ticks of the speedup plot
NCORES = 72                              # number of physical cores (vertical line)


def load(path):
    """Return {(program, threads): [render_ms, ...]} and the set of checksums."""
    runs = defaultdict(list)
    checksums = set()
    with open(path) as f:
        for row in csv.DictReader(f):
            runs[(row["program"], int(row["threads"]))].append(float(row["render_ms"]))
            checksums.add(row["checksum"])
    return runs, checksums


def summarize(runs, program):
    """Return lists (threads, median, min, max) in seconds for one program."""
    ts = sorted(t for (p, t) in runs if p == program)
    med = [statistics.median(runs[(program, t)]) / 1000 for t in ts]
    lo = [min(runs[(program, t)]) / 1000 for t in ts]
    hi = [max(runs[(program, t)]) / 1000 for t in ts]
    return ts, med, lo, hi


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "compare.csv"
    prefix = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(path)[0]

    runs, checksums = load(path)
    if len(checksums) == 1:
        print(f"checksum: all runs agree ({checksums.pop()})")
    else:
        print(f"WARNING: checksums differ: {sorted(checksums)}")

    serial = statistics.median(runs[("pathtracer", 1)]) / 1000
    ts, med, lo, hi = summarize(runs, "pathtracer_omp")
    speedup = [serial / m for m in med]

    print(f"serial: {serial:.3f} s (median)")
    print("threads  time[s]  speedup  efficiency")
    for t, m, s in zip(ts, med, speedup):
        print(f"{t:7d}  {m:7.3f}  {s:7.2f}  {s / t:10.2f}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "font.size": 15,
        "axes.labelsize": 16,
        "xtick.labelsize": 14,
        "ytick.labelsize": 14,
        "legend.fontsize": 14,
    })

    # execution time
    fig, ax = plt.subplots(figsize=(6, 4.5))
    mean = [statistics.mean(runs[("pathtracer_omp", t)]) / 1000 for t in ts]
    s_runs = [v / 1000 for v in runs[("pathtracer", 1)]]
    s_mean, s_lo, s_hi = statistics.mean(s_runs), min(s_runs), max(s_runs)
    ax.axhline(s_mean, color="gray", linestyle="-", label="Serial")
    ax.axhspan(s_lo, s_hi, color="gray", alpha=0.2, linewidth=0)
    ax.plot(ts, mean, color="C0", linestyle="-", marker="o", label="OpenMP (multi-threading)")
    ax.fill_between(ts, lo, hi, color="C0", alpha=0.2, linewidth=0)
    ax.set_xscale("log", base=2)
    ax.set_ylim(bottom=0)
    ax.set_xticks(XT)
    ax.set_xticklabels([str(t) for t in XT])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Number of threads (log scale)")
    ax.set_ylabel("Render time [s]")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{prefix}_time.png", dpi=150)

    # speedup over the serial program
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(ts, speedup, color="C0", marker="o", label="OpenMP (multi-threading)")
    ax.axvline(NCORES, color="red", linestyle="-", linewidth=2, alpha=0.4, zorder=1, label=f"Number of cores ({NCORES})")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log", base=2)
    ax.set_xticks(XT)
    ax.set_xticklabels([str(t) for t in XT])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_yticks(YT)
    ax.set_yticklabels([str(y) for y in YT])
    ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xlabel("Number of threads (log scale)")
    ax.set_ylabel("Speed up over serial (log scale)")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{prefix}_speedup.png", dpi=150)

    print(f"wrote {prefix}_time.png, {prefix}_speedup.png")


if __name__ == "__main__":
    main()
