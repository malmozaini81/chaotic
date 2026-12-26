
r"""
python histogram.py --directory C:\Users\x\Desktop\test\server\output
"""

import argparse
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from scipy.stats import chi2

HEADER_SIZE = 193
DPI = 600
ALPHA = 0.05
DF = 255
CRITICAL = chi2.ppf(1 - ALPHA, DF)


def calculate_entropy(data):
    data = np.asarray(data, dtype=np.uint8).ravel()
    counts = np.bincount(data, minlength=256)
    probabilities = counts[counts > 0] / data.size

    return abs(np.sum(probabilities * np.log2(probabilities)))


def calculate_histogram(data):
    data = np.asarray(data, dtype=np.uint8).ravel()
    counts = np.bincount(data, minlength=256)

    return counts / counts.sum()


def calculate_chi_square(data):
    data = np.asarray(data, dtype=np.uint8).ravel()

    if data.size < 1280:
        return float("nan"), float("nan"), "N/A"

    observed = np.bincount(data, minlength=256)
    expected = data.size / 256

    statistic = np.sum((observed - expected) ** 2 / expected)
    p_value = chi2.sf(statistic, DF)
    result = "PASS" if p_value >= ALPHA else "FAIL"

    return statistic, p_value, result


def plot_histogram(decrypted_path, encrypted_path):
    decrypted = np.frombuffer(
        decrypted_path.read_bytes(),
        dtype=np.uint8
    )

    encrypted = np.frombuffer(
        encrypted_path.read_bytes()[HEADER_SIZE:],
        dtype=np.uint8
    )

    if decrypted.size == 0:
        raise ValueError("Empty JPEG")

    if encrypted.size == 0:
        raise ValueError("Empty ciphertext")

    e1 = calculate_entropy(decrypted)
    e2 = calculate_entropy(encrypted)

    statistic, p_value, result = calculate_chi_square(encrypted)
    p_text = "<1e-300" if p_value == 0 else f"{p_value:.6g}"

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 15,
        "xtick.labelsize": 14,
        "ytick.labelsize": 14,
    })

    fig, ax = plt.subplots(figsize=(11, 4.8))
    x = np.arange(256)

    # Original compressed JPEG byte histogram.
    ax.plot(
        x, calculate_histogram(decrypted),
        color="blue",
        linewidth=1.8,
        label="Original JPEG"
    )

    # Encrypted JPEG byte histogram.
    ax.plot(
        x, calculate_histogram(encrypted),
        color="black",
        linewidth=1.8,
        label="Encrypted JPEG"
    )

    ax.axhline(
        1 / 256,
        color="gray",
        linestyle="-",
        label="Ideal"
    )

    ax.set_xlim(0, 255)
    ax.set_ylim(bottom=0)
    ax.set_xticks([0, 64, 128, 192, 255])

    ax.set_xlabel("Byte value", fontsize=17)
    ax.set_ylabel("Normalized frequency", fontsize=17)
    ax.legend(fontsize=12, loc="upper left")

    ax.text(
        0.98, 0.97,
        f"JPEG entropy: {e1:.6f}\n"
        f"Encrypted entropy: {e2:.6f}\n"
        f"Chi-square: {statistic:.6f}",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=12,
        bbox=dict(
            facecolor="white",
            edgecolor="#CCCCCC",
            boxstyle="round,pad=0.3"
        )
    )

    output = decrypted_path.with_name(
        decrypted_path.stem + "-histogram.png"
    )

    fig.savefig(output, dpi=DPI, bbox_inches="tight")
    plt.close(fig)

    print(
        f"{decrypted_path.name:<30} "
        f"{e1:>12.6f} "
        f"{e2:>12.6f} "
        f"{statistic:>14.6f} "
        f"{p_text:>12} "
        f"{result:>8}"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True, type=Path)
    args = parser.parse_args()

    if not args.directory.is_dir():
        raise ValueError("Invalid directory")

    print("=== Histogram, Entropy and Chi-Square Analysis ===\n")
    print("Original JPEGs and encrypted files are evaluated using raw bytes.\n")

    print(f"{'Parameter':<22} {'Reference value':<20} Meaning")
    print("-" * 100)
    print(f"{'Chi-square':<22} {'Expected: 255':<20} "
          "Deviation from uniform byte frequencies")
    print(f"{'Critical value':<22} {CRITICAL:<20.6f} "
          "Maximum accepted Chi-square at alpha = 0.05")
    print(f"{'P-value':<22} {'>= 0.05':<20} "
          "Probability of an equal or greater deviation under uniformity")
    print(f"{'Perfect uniformity':<22} {'Chi-square = 0':<20} "
          "Every byte value occurs equally often")

    print("-" * 100)
    print()

    print("Ideal entropy       : 8.000000 bits/sample")
    print(f"Significance level  : {ALPHA}")
    print(f"Degrees of freedom  : {DF}")
    print(f"Chi-square critical : {CRITICAL:.6f}\n")

    print(
        f"{'Image':<30} "
        f"{'Original':>12} "
        f"{'Encrypted':>12} "
        f"{'Chi-square':>14} "
        f"{'P-value':>12} "
        f"{'Chi-Result':>12}"
    )

    print("-" * 97)

    for encrypted in sorted(args.directory.glob("*.jpg.enc")):
        decrypted = encrypted.with_suffix("")

        if not decrypted.is_file():
            print(f"Skipped: {decrypted.name} not found")
            continue

        plot_histogram(decrypted, encrypted)


if __name__ == "__main__":
    main()
