r"""
python correlation2.py --directory C:\Users\x\Desktop\test\server\output
"""

import argparse
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

HEADER_SIZE = 193
SAMPLES = 1500
COLOR = "#555555"
LAGS = (1, 2, 3)

def correlation(x, y):
    x = np.asarray(x, dtype=np.float64).ravel()
    y = np.asarray(y, dtype=np.float64).ravel()

    if np.std(x) == 0 or np.std(y) == 0:
        return float("nan")

    return np.corrcoef(x, y)[0, 1]

def get_pairs(data):
    return {
        f"L{lag}": (data[:-lag], data[lag:])
        for lag in LAGS
    }

def format_value(value, precision=6):
    return "N/A" if np.isnan(value) else f"{value:.{precision}f}"

def plot_correlation(decrypted_path, encrypted_path):

    # Load recovered JPEG as raw bytes.
    decrypted = np.frombuffer(
        decrypted_path.read_bytes(),
        dtype=np.uint8
    )

    # Load ciphertext bytes without metadata.
    encrypted = np.frombuffer(
        encrypted_path.read_bytes()[HEADER_SIZE:],
        dtype=np.uint8
    )

    if decrypted.size <= max(LAGS) or encrypted.size <= max(LAGS):
        raise ValueError("Insufficient byte data")

    if decrypted.size != encrypted.size:
        raise ValueError("JPEG and ciphertext sizes do not match")

    print(f"\n{'=' * 65}")
    print(decrypted_path.name)
    print(f"{'=' * 65}")

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 17,
        "axes.titlesize": 23,
        "axes.labelsize": 19,
        "xtick.labelsize": 16,
        "ytick.labelsize": 16,
    })

    fig, axes = plt.subplots(1, 2, figsize=(12, 5.4))

    datasets = [
        ("Recovered JPEG", get_pairs(decrypted)),
        ("Ciphertext", get_pairs(encrypted))
    ]

    results = {}

    for ax, (title, pairs) in zip(axes, datasets):
        rng = np.random.default_rng(42)
        values = []

        for name, (a, b) in pairs.items():
            r = correlation(a, b)
            values.append(r)

            indices = rng.choice(
                a.size,
                size=min(SAMPLES, a.size),
                replace=False
            )

            ax.scatter(
                a[indices], b[indices],
                s=5,
                alpha=0.35,
                color=COLOR,
                linewidths=0,
                label=f"{name}: {format_value(r, 4)}"
            )

        results[title] = values

        ax.set_title(title, pad=12)
        ax.set_xlabel("Byte value")
        ax.set_ylabel("Offset byte value")

        ax.set_xlim(0, 255)
        ax.set_ylim(0, 255)
        ax.set_aspect("equal", adjustable="box")

        ax.set_xticks([0, 50, 100, 150, 200, 250])
        ax.set_yticks([0, 50, 100, 150, 200, 250])

        ax.grid(alpha=0.15, linewidth=0.5)

        ax.legend(
            loc="upper left",
            fontsize=17,
            markerscale=3,
            frameon=True
        )

        for spine in ax.spines.values():
            spine.set_linewidth(0.8)

    print("\nByte Pearson Correlation")
    print(f"{'Data':<18} {'L1':>12} {'L2':>12} {'L3':>12} {'Mean Abs':>12}")
    print("-" * 70)

    for title, values in results.items():
        mean = np.mean(np.abs(values))

        print(
            f"{title:<18} "
            f"{format_value(values[0]):>12} "
            f"{format_value(values[1]):>12} "
            f"{format_value(values[2]):>12} "
            f"{format_value(mean):>12}"
        )

    output = decrypted_path.with_name(
        decrypted_path.stem + "-correlation.png"
    )

    fig.subplots_adjust(wspace=0.3)
    fig.savefig(output, dpi=600, bbox_inches="tight")
    plt.close(fig)

    print(f"\nSaved: {output}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True, type=Path)
    args = parser.parse_args()

    if not args.directory.is_dir():
        raise ValueError("Invalid directory")

    for encrypted in sorted(args.directory.glob("*.jpg.enc")):
        decrypted = encrypted.with_suffix("")

        if not decrypted.is_file():
            print(f"Skipped: {decrypted.name} not found")
            continue

        plot_correlation(decrypted, encrypted)

if __name__ == "__main__":
    main()