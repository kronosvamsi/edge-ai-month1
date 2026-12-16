import os
import statistics
import torch
from bench import benchmark, rss_mb


def run(threads, runs=200):
    torch.set_num_threads(threads)
    x = torch.randn(1, 3, 224, 224)
    conv = torch.nn.Conv2d(3, 64, 7, stride=2, padding=3).eval()
    with torch.no_grad():
        return benchmark(lambda: conv(x), warmup=50, runs=runs)


if __name__ == "__main__":
    print(f"cpu cores: {os.cpu_count()}, RSS: {rss_mb():.0f} MB")
    run(1)  # throwaway pass: lets caches and CPU clocks settle
    for t in (1, 2, 4, 8):
        results = [run(t) for _ in range(5)]
        meds = [r["median_ms"] for r in results]
        p95s = [r["p95_ms"] for r in results]
        m = statistics.median(meds)
        spread = (max(meds) - min(meds)) / m * 100
        print(f"threads={t}: median {m:.2f} ms, "
              f"p95 {statistics.median(p95s):.2f} ms, spread {spread:.1f}%")
