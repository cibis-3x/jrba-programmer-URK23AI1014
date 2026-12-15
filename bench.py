import random
import time

from algorithms import binary_search


# AI-assisted (Gemini), checked by me
def run_benchmark():
    """Benchmark linear list scan, binary_search, and set lookup."""
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    rng = random.Random(42)

    print(f"{'n':>10} | {'x in list (ms)':>15} | {'binary_search (ms)':>18} | {'x in set (ms)':>14}")
    print("-" * 66)

    for n in sizes:
        nums = list(range(n))
        num_set = set(nums)
        targets = [rng.randint(0, n + n // 10) for _ in range(500)]

        t0 = time.perf_counter()
        for x in targets:
            _ = x in nums
        list_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        for x in targets:
            _ = binary_search(nums, x)
        bsearch_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        for x in targets:
            _ = x in num_set
        set_ms = (time.perf_counter() - t0) * 1000

        print(f"{n:>10,} | {list_ms:>15.3f} | {bsearch_ms:>18.3f} | {set_ms:>14.3f}")


if __name__ == "__main__":
    run_benchmark()
