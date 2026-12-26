
# Distributed Chaotic Image Encryption on ESP32-S3

This repository provides supporting experimental evidence for the research paper **"Design and Evaluation of Secure Distributed Chaotic Image Encryption on ESP32-S3."**

The research presents a distributed image encryption system consisting of an ESP32-S3 master equipped with an OV5640 camera, multiple Wi-Fi-connected ESP32-S3 workers, and an encrypted image storage server. The master coordinates distributed encryption using position-bound segments of a single continuous chaotic sequence.

ECDSA-authenticated discovery and TLS 1.3 mutual authentication secure device communication.

## Repository Structure

### [evaluate](evaluate)

Python and PowerShell scripts used for experimental evaluation:

- `compare.py` — Image comparison and recovery evaluation.
- `correlation-data.py` — Correlation analysis.
- `diffrential.py` — Differential analysis.
- `histogram-data.py` — Histogram and statistical analysis.
- `kpa.py` and `kpa.ps1` — Known-plaintext and chosen-plaintext experiments.
- `nist-test-jpg.ps1` — NIST randomness testing.
- `prepare-nist.ps1` — Preparation of NIST test data.
- `wu.py` — NPCR and UACI statistical evaluation.

### [results](results)

Experimental datasets, encrypted images, recorded measurements, and supporting evidence.

| Directory | Description |
|---|---|
| [attacks-kpa_cpa](results/attacks-kpa_cpa) | Known-plaintext and chosen-plaintext analysis |
| [correctness](results/correctness) | SHA-256 verification and image recovery evidence |
| [fault-tolarnce](results/fault-tolarnce) | Worker failure and automatic task reassignment |
| [motion](results/motion) | Motion-triggered image acquisition and distributed encryption |
| [nist](results/nist) | NIST SP 800-22 randomness tests and encrypted datasets |
| [scaling](results/scaling) | Scalability experiments, runtime measurements, and resource utilization |
| [statistical](results/statistical) | Entropy, histogram, chi-square, and correlation analysis |
| [uaci-npcr](results/uaci-npcr) | Differential analysis using NPCR and UACI |

The experimental results cover both substitution-based (SUB) and permutation-based (PER) chaotic processing.

## Data Privacy

Private plaintext and decrypted images are excluded from public distribution to protect privacy. Encrypted datasets, evaluation results, and supporting experimental evidence are provided where appropriate.

## Purpose

This repository allows researchers to inspect the experimental evidence, evaluate the reported results, and reproduce supported statistical analyses.

## Scope

This repository contains evaluation scripts, experimental datasets, and supporting evidence. The complete ESP32-S3 firmware, distributed system implementation, and private cryptographic keys are not included.
