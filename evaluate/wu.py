r"""
Wu NPCR and UACI Statistical Hypothesis Tests

Based on Wu, Y., Noonan, J. P., and Agaian, S. (2011),
"NPCR and UACI Randomness Tests for Image Encryption,"
Journal of Selected Areas in Telecommunications.

The Wu test statistically evaluates ciphertext differential
behavior by comparing measured NPCR and UACI values against
theoretical critical thresholds determined by sample size and
significance level. NPCR uses a lower acceptance threshold,
while UACI uses a two-sided acceptance interval. Tests are
performed at significance levels of 0.05, 0.01, and 0.001.

This implementation adapts the original pixel-based statistical
model to 8-bit ciphertext bytes of compressed JPEG images.
The encrypted metadata header is excluded, and ciphertext pairs
are generated from plaintexts differing by one bit under
identical chaotic parameters. Passing these tests indicates
agreement with the specified statistical acceptance criteria,
but does not establish complete cryptographic security.

Reference:
https://www.cyberjournals.com/Papers/Apr2011/05.pdf

Usage:
python wu.py --directory C:\Users\x\Desktop\test\server\output
"""

import argparse
import math
import re
import numpy as np
from pathlib import Path
from scipy.stats import norm

HEADER_SIZE = 193

def wu_critical_values(N, F=255):
    mu_npcr = F / (F + 1)
    mu_uaci = (F + 2) / (3 * F + 3)

    sigma_npcr = math.sqrt(F / (((F + 1) ** 2) * N))

    sigma_uaci = math.sqrt(
        ((F + 2) * (F**2 + 2 * F + 3)) /
        (18 * ((F + 1) ** 2) * N * F)
    )

    bounds = {}

    for alpha in [0.05, 0.01, 0.001]:
        z_npcr = norm.ppf(1 - alpha)
        z_uaci = norm.ppf(1 - alpha / 2)

        n_star = (mu_npcr - z_npcr * sigma_npcr) * 100
        u_minus = (mu_uaci - z_uaci * sigma_uaci) * 100
        u_plus = (mu_uaci + z_uaci * sigma_uaci) * 100

        bounds[alpha] = (n_star, u_minus, u_plus)

    return mu_npcr * 100, mu_uaci * 100, bounds

def run_wu_test(image1, image2):
    c1 = np.frombuffer(
        image1.read_bytes()[HEADER_SIZE:],
        dtype=np.uint8
    ).astype(np.float64)

    c2 = np.frombuffer(
        image2.read_bytes()[HEADER_SIZE:],
        dtype=np.uint8
    ).astype(np.float64)

    if c1.size != c2.size or c1.size == 0:
        raise ValueError("Ciphertext payload sizes must be equal and nonzero")

    N = c1.size
    mu_npcr, mu_uaci, bounds = wu_critical_values(N)

    npcr = np.mean(c1 != c2) * 100
    uaci = np.mean(np.abs(c1 - c2) / 255.0) * 100

    print(f"\n{'=' * 78}")
    print(image1.name)
    print(f"{'=' * 78}")

    print(f"Wu Hypothesis Test ({N} bytes)")
    print(f"Ideal NPCR:  {mu_npcr:.6f}%")
    print(f"Ideal UACI:  {mu_uaci:.6f}%")
    print(f"Actual NPCR: {npcr:.6f}%")
    print(f"Actual UACI: {uaci:.6f}%")

    print("-" * 85)
    print(f"{'Alpha':<8} {'NPCR Min':>12} {'Result':>8} {'UACI Min':>12} {'UACI Max':>12} {'Result':>8}")
    print("-" * 85)

    for alpha, (n_star, u_min, u_max) in bounds.items():
        npcr_pass = "PASS" if npcr >= n_star else "FAIL"
        uaci_pass = "PASS" if u_min <= uaci <= u_max else "FAIL"

        print(
            f"{alpha:<8} "
            f"{n_star:>12.6f} "
            f"{npcr_pass:>8} "
            f"{u_min:>12.6f} "
            f"{u_max:>12.6f} "
            f"{uaci_pass:>8}"
        )

    print("-" * 85)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", required=True, type=Path)
    args = parser.parse_args()

    if not args.directory.is_dir():
        raise ValueError("Invalid directory")

    for image1 in sorted(args.directory.glob("*.jpg.enc")):

        if not re.fullmatch(r"\d{8}-\d{6}-?\.jpg\.enc", image1.name):
            continue

        base = image1.name.removesuffix(".jpg.enc")
        image2 = image1.with_name(base + "1.jpg.enc")

        if not image2.is_file():
            print(f"Skipped: {image2.name} not found")
            continue

        run_wu_test(image1, image2)

if __name__ == "__main__":
    main()
