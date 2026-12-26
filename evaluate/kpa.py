"""
python kpa.py --p1 result1.jpg --c1 test1.jpg.enc --p2 result2.jpg --c2 test2.jpg.enc
"""

import argparse
import numpy as np
from pathlib import Path

HEADER_SIZE = 193

parser = argparse.ArgumentParser()
parser.add_argument("--p1", required=True)
parser.add_argument("--c1", required=True)
parser.add_argument("--p2", required=True)
parser.add_argument("--c2", required=True)
args = parser.parse_args()

def load(path, skip=0):
    return np.frombuffer(Path(path).read_bytes()[skip:], dtype=np.uint8)

p1 = load(args.p1)
c1 = load(args.c1, HEADER_SIZE)
p2 = load(args.p2)
c2 = load(args.c2, HEADER_SIZE)

if p1.size != c1.size or p2.size != c2.size:
    raise ValueError("Plaintext and ciphertext sizes must match")

size = min(p1.size, p2.size)

if size == 0:
    raise ValueError("Empty data")

# Recover combined keystream
key = p1[:size] ^ c1[:size]

# Attack second ciphertext
recovered = c2[:size] ^ key

Path("kpa_result.bin").write_bytes(recovered.tobytes())

accuracy = np.mean(recovered == p2[:size]) * 100

print(f"Tested bytes: {size}")
print(f"Recovered bytes: {accuracy:.4f}%")
print(f"Exact recovery: {np.array_equal(recovered, p2)}")