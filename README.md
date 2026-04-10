# Adaptive Frequency-based Sort (AFS)

Supplementary code for the MethodsX paper:
**"Adaptive Frequency-based Sort (AFS): A Cardinality-Aware Sorting Algorithm"**

---

## Overview

AFS is a sorting algorithm that adapts its strategy based on the **cardinality ratio** (ρ = distinct values / n) of the input:

| ρ ≤ threshold | Tier                                                            | Complexity     |
| ------------- | --------------------------------------------------------------- | -------------- |
| Yes           | **KEYSPACE** — count frequencies, sort unique keys, reconstruct | O(n + d log d) |
| No            | **FALLBACK** — delegate to Python's built-in `sorted()`         | O(n log n)     |

When `threshold="auto"`, AFS estimates ρ from a subsample of up to 5,000 elements and selects the threshold automatically.

---

## Algorithms Compared

| Algorithm      | Implementation                                  |
| -------------- | ----------------------------------------------- |
| **AFS**        | This work                                       |
| **Timsort**    | Python built-in `sorted()`                      |
| **Quick Sort** | Pure Python, iterative (avoids recursion limit) |
| **Radix Sort** | Pure Python, base-256, supports int & float     |

---

## Datasets

### 1. Synthetic — Zipf's Law

Data generated with a power-law (Zipf) distribution to simulate skewed, high-repetition sequences common in real-world systems. Multiple values of the skew parameter (s) are tested across varying array sizes.

### 2. Real-World

Publicly available datasets (CSV format) covering network traffic, sensor readings, and tabular records. Columns with numeric values are extracted and benchmarked directly.

Examples used in the paper:

- **CIC-DDoS** — network flow features (high repetition, low ρ)
- General tabular datasets with mixed cardinality profiles

---

## Requirements

```
Python >= 3.8
numpy
pandas
scipy
```

Install dependencies:

```bash
pip install numpy pandas scipy
```

---

## File Structure

```
AFS.py          # Algorithm implementations and benchmark harness
README.md       # This file
```

---

## Usage

```python
from AFS import afs_sort

data = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5]

# Fixed threshold
sorted_data, elapsed = afs_sort(data, threshold=0.5)

# Auto threshold (sampled calibration)
sorted_data, elapsed = afs_sort(data, threshold="auto")
```

---

## Benchmark

The benchmark measures wall-clock runtime with warmup runs to avoid JIT and cache bias. Statistical significance of AFS vs. Timsort is assessed using the **Wilcoxon signed-rank test**.

Key metrics reported:

- Mean runtime ± std (ms)
- Speedup ratio vs. Timsort
- Wilcoxon p-value and significance label (`***`, `**`, `*`, `ns`)
- AFS tier selected (KEYSPACE / FALLBACK)
