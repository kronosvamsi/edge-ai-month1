# Day 2: Benchmark harness results

## Setup
| Item | Value |
|---|---|
| Machine | HP laptop, Ryzen 3, 8 logical CPUs |
| Environment | WSL2 on Windows |
| Test workload | Conv2d(3→64, 7x7, stride 2) on a 1x3x224x224 input, FP32, no_grad |
| Method | 50 warm-up runs, 200 timed runs, 5 repeats per thread count, plus a throwaway pass first |
| Process memory (RSS) | 230 MB |

## Results
| Threads | Median (ms) | p95 (ms) | Spread (%) | Speedup vs 1 thread | Efficiency | p95 above median |
|---|---|---|---|---|---|---|
| 1 | 8.56 | 9.22 | 1.7 | 1.00x | 100% | +8% |
| 2 | 5.41 | 6.79 | 3.1 | 1.58x | 79% | +26% |
| 4 | 4.48 | 4.97 | 1.0 | 1.91x | 48% | +11% |
| 8 | 3.86 | 5.48 | 1.1 | 2.22x | 28% | +42% |

Speedup = median at 1 thread / median at N threads.
Efficiency = speedup / N.

## First run vs corrected run
| Threads | First run median (ms) | Corrected median (ms) | Difference |
|---|---|---|---|
| 1 | 11.73 | 8.56 | first run 37% too slow |
| 2 | 6.80 | 5.41 | first run 26% too slow |
| 4 | 5.07 | 4.48 | first run 13% too slow |

The first run's repeat difference at 1 thread was 16.9%, versus a corrected spread of 1.7%.
(Note: the two runs defined the noise metric differently: the first compared two runs, the second compares 5 repeats.)

## Findings
1. Likely cause of the first-run error: start-up effects (CPU clock ramp-up, cold caches). Fix: throwaway pass, longer warm-up, 5 repeats.
2. Thread scaling is sublinear. Going from 4 to 8 threads gained about 14% in time for twice the threads. Likely cause: 4 physical cores with SMT (to verify with `lscpu`).
3. The tail is worst at 8 threads (p95 is 42% above the median), likely scheduling jitter when all logical CPUs are busy.
4. Decision: use 4 threads for later benchmarks and always record the thread count.
