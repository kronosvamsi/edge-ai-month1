import os
import time
import statistics

import numpy as np
import psutil


def rss_mb():
    """Resident memory of this process in MB."""
    return psutil.Process(os.getpid()).memory_info().rss / 1e6


def benchmark(fn, warmup=20, runs=100):
    """Time a zero-argument callable. Returns latency stats in milliseconds."""
    for _ in range(warmup):          # warm-up runs are discarded
        fn()

    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append((time.perf_counter() - t0) * 1000.0)

    return {
        "runs": runs,
        "median_ms": statistics.median(times),
        "p95_ms": float(np.percentile(times, 95)),
        "mean_ms": statistics.mean(times),
        "std_ms": statistics.stdev(times),
        "min_ms": min(times),
        "max_ms": max(times),
    }
