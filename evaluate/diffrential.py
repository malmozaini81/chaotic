"""
python diffrential.py --image1 test.jpg.enc --image2 test1.jpg.enc
"""

import argparse
import numpy as np
from pathlib import Path

HEADER_SIZE = 193

def evaluate_differential(img1_path, img2_path):
    c1 = np.frombuffer(Path(img1_path).read_bytes()[HEADER_SIZE:], dtype=np.uint8).astype(np.float64)
    c2 = np.frombuffer(Path(img2_path).read_bytes()[HEADER_SIZE:], dtype=np.uint8).astype(np.float64)

    if c1.size != c2.size or c1.size == 0:
        raise ValueError("Ciphertext payload sizes must be equal and nonzero")

    npcr = np.mean(c1 != c2) * 100.0
    uaci = np.mean(np.abs(c1 - c2) / 255.0) * 100.0

    print(f"Ciphertext size: {c1.size} bytes")
    print("-" * 52)
    print(f"NPCR: {npcr:.6f}%")
    print(f"UACI: {uaci:.6f}%")
    print("-" * 52)
    print("Ideal NPCR: 99.609375%")
    print("Ideal UACI: 33.463542%")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--image1", required=True)
    parser.add_argument("--image2", required=True)
    args = parser.parse_args()

    evaluate_differential(args.image1, args.image2)