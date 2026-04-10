
# ══════════════════════════════════════════════════════════════
# ALGORITHM IMPLEMENTATIONS
# ══════════════════════════════════════════════════════════════

#  AFS
def _calibrate_threshold(data, sample_size: int = 5000) -> float:
    """
    Estimate cardinality ratio from a subsample and return an adaptive threshold.
    """
    n = len(data)
    if n <= sample_size:
        sample = data
    else:
        indices = random.sample(range(n), sample_size)
        sample = [data[i] for i in indices]

    rho_hat = len(set(sample)) / len(sample)

    if rho_hat < 0.05:
        return 0.80
    elif rho_hat < 0.20:
        return 0.65
    else:
        return 0.50


def afs_sort(data, threshold: Union[float, str] = 0.5) -> Tuple[List, float]:
    """
    Adaptive Frequency-based Sort (AFS).

    Parameters
    ----------
    data      : array-like of numerical values
    threshold : float in (0, 1] or "auto"
                If "auto", threshold is estimated via _calibrate_threshold().

    Returns
    -------
    (sorted_list, elapsed_seconds)
    """
    t0 = time.perf_counter()
    n = len(data)
    if n <= 1:
        return list(data), time.perf_counter() - t0

    # Auto-calibration (before timing the sort itself is fine;
    # calibration cost is O(sample_size) and logged separately if needed)
    if threshold == "auto":
        threshold = _calibrate_threshold(data)

    counts = Counter(data)
    rho = len(counts) / n

    if rho <= threshold:
        # KEYSPACE tier: O(n + d log d)
        sorted_keys = sorted(counts.keys())
        out: List = []
        for k in sorted_keys:
            out.extend([k] * counts[k])
    else:
        # FALLBACK tier: O(n log n)
        out = sorted(data)

    return out, time.perf_counter() - t0


# ── Timsort (Python built-in) ─────────────────────────────────
def timsort(data):
    return sorted(data)


# ── Quick Sort (pure Python, iterative to avoid recursion limit) ──
def quick_sort(data):
    arr = data[:]
    stack = [(0, len(arr) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot = arr[(lo + hi) // 2]
        i, j  = lo, hi
        while i <= j:
            while arr[i] < pivot: i += 1
            while arr[j] > pivot: j -= 1
            if i <= j:
                arr[i], arr[j] = arr[j], arr[i]
                i += 1; j -= 1
        stack.append((lo, j))
        stack.append((i, hi))
    return arr


# ── Radix Sort (pure Python, base-256, handles int & float) ──
def radix_sort(data):

    if not data:
        return []

    has_float   = any(isinstance(x, float) and x != int(x) for x in data)
    has_negative = any(x < 0 for x in data)

    if has_float:
        import struct
        def float_to_int(f):
            b = struct.pack('>f', f)
            n = int.from_bytes(b, 'big')
            if n & 0x80000000:
                return (~n) & 0xFFFFFFFF
            return n | 0x80000000

        def int_to_float(n):
            if n & 0x80000000:
                n = n & ~0x80000000
            else:
                n = (~n) & 0xFFFFFFFF
            b = n.to_bytes(4, 'big')
            return struct.unpack('>f', b)[0]

        int_arr = [float_to_int(x) for x in data]
        sorted_ints = _radix_sort_unsigned(int_arr)
        return [int_to_float(x) for x in sorted_ints]
    else:
        arr = [int(x) for x in data]
        if has_negative:
            neg = [-x for x in arr if x < 0]
            pos = [x  for x in arr if x >= 0]
            sorted_neg = [-x for x in reversed(_radix_sort_unsigned(neg))]
            sorted_pos = _radix_sort_unsigned(pos)
            return sorted_neg + sorted_pos
        return _radix_sort_unsigned(arr)


def _radix_sort_unsigned(arr):
    if not arr:
        return []
    max_val = max(arr)
    exp = 1
    while max_val // exp > 0:
        buckets = [[] for _ in range(256)]
        for n in arr:
            buckets[(n // exp) & 0xFF].append(n)
        arr = [n for b in buckets for n in b]
        exp <<= 8
    return arr


