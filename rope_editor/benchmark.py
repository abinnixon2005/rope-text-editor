"""Benchmark comparing Rope vs plain Python str on a ~10 MB text."""

import random
import time
from rope_editor.rope import Rope

TEXT_SIZE = 10 * 1024 * 1024  # ~10 MB
NUM_OPS = 1000
SEED = 123


def run_benchmark() -> None:
    """Run build, insert, delete, and read benchmarks for Rope vs str."""
    rng = random.Random(SEED)
    print(f"Generating {TEXT_SIZE // (1024 * 1024)} MB sample text...")
    base_text = ("The quick brown fox jumps over the lazy dog.\n" * (TEXT_SIZE // 45 + 1))[:TEXT_SIZE]

    # 1. Build time
    t0 = time.perf_counter()
    s = str(base_text)
    str_build = time.perf_counter() - t0

    t0 = time.perf_counter()
    r = Rope(base_text)
    rope_build = time.perf_counter() - t0

    # 2. 1,000 random inserts
    insert_positions = [rng.randint(0, TEXT_SIZE) for _ in range(NUM_OPS)]
    t0 = time.perf_counter()
    s_ins = s
    for pos in insert_positions:
        p = min(pos, len(s_ins))
        s_ins = s_ins[:p] + "INSERT" + s_ins[p:]
    str_insert = time.perf_counter() - t0

    t0 = time.perf_counter()
    r_ins = r
    for pos in insert_positions:
        p = min(pos, len(r_ins))
        r_ins = r_ins.insert(p, "INSERT")
    rope_insert = time.perf_counter() - t0

    # 3. 1,000 random deletes
    t0 = time.perf_counter()
    s_del = s
    for pos in insert_positions:
        p = min(pos, max(0, len(s_del) - 10))
        s_del = s_del[:p] + s_del[p + 10 :]
    str_delete = time.perf_counter() - t0

    t0 = time.perf_counter()
    r_del = r
    for pos in insert_positions:
        p = min(pos, max(0, len(r_del) - 10))
        r_del = r_del.delete(p, p + 10)
    rope_delete = time.perf_counter() - t0

    # 4. 1,000 random index + substring reads
    read_positions = [rng.randint(0, TEXT_SIZE - 50) for _ in range(NUM_OPS)]
    t0 = time.perf_counter()
    for pos in read_positions:
        _ = s[pos]
        _ = s[pos : pos + 32]
    str_read = time.perf_counter() - t0

    t0 = time.perf_counter()
    for pos in read_positions:
        _ = r[pos]
        _ = r[pos : pos + 32]
    rope_read = time.perf_counter() - t0

    print("\n" + "=" * 54)
    print(f"{'Operation':<24} | {'str (s)':>10} | {'Rope (s)':>10}")
    print("-" * 54)
    print(f"{'Build (~10 MB)':<24} | {str_build:>10.4f} | {rope_build:>10.4f}")
    print(f"{'1,000 Random Inserts':<24} | {str_insert:>10.4f} | {rope_insert:>10.4f}")
    print(f"{'1,000 Random Deletes':<24} | {str_delete:>10.4f} | {rope_delete:>10.4f}")
    print(f"{'1,000 Random Reads':<24} | {str_read:>10.4f} | {rope_read:>10.4f}")
    print("=" * 54)
    print(
        "\nWhy? Python's str slicing/indexing is implemented in C (O(1) for index),\n"
        "while Rope tree traversal runs in Python. However, for many edits on a\n"
        "large text, str copies ~10 MB on every edit, whereas Rope only splits/joins\n"
        "O(log n) tree nodes."
    )


if __name__ == "__main__":
    run_benchmark()
