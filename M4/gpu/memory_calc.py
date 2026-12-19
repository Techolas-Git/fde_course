"""Will this model fit on this machine? (M4.13, Exercise Q1)

    memory needed  ≈  parameters × bytes per parameter × 1.2
                       (the 1.2 covers the KV cache for the conversation and the runtime: a rule of thumb)
    16-bit = 2 bytes, 8-bit = 1 byte, 4-bit = 0.5 bytes per parameter

Speed (rough upper bound): each new token reads every weight once, so
    tokens per second  ≤  memory bandwidth (GB/s) ÷ model size (GB)
Real numbers are lower. Measure on the client's machine before you promise anything.
    python3 gpu/memory_calc.py
"""
BYTES = {"16-bit": 2.0, "8-bit": 1.0, "4-bit": 0.5}
OVERHEAD = 1.2

MODELS = [("3B model", 3), ("8B model", 8), ("27B model", 27), ("70B model", 70)]
MACHINES = [  # name, memory the model may use (GB), memory bandwidth (GB/s, approximate)
    ("8 GB laptop (CPU)", 6, 60),          # 8 GB RAM, ~2 GB kept for the OS and apps
    ("24 GB GPU", 24, 1000),               # e.g. a gaming / workstation card
    ("80 GB GPU", 80, 2000),               # data-centre card (A100 class)
]


def need_gb(params_b, bits):
    return params_b * BYTES[bits] * OVERHEAD


def tokens_per_sec(params_b, bits, bandwidth):
    return bandwidth / (params_b * BYTES[bits])


def main():
    print("Memory needed (GB), weights × 1.2")
    print(f"{'':<11}" + "".join(f"{b:>9}" for b in BYTES))
    for name, p in MODELS:
        print(f"{name:<11}" + "".join(f"{need_gb(p, b):>9.1f}" for b in BYTES))
    print("\nDoes it fit?  (Y = yes; the number is the rough top speed in tokens/second)")
    print(f"{'':<16}" + "".join(f"{m[0]:>20}" for m in MACHINES))
    for name, p in MODELS:
        for b in BYTES:
            cells = []
            for _, cap, bw in MACHINES:
                cells.append(f"Y ~{tokens_per_sec(p, b, bw):.0f} tok/s" if need_gb(p, b) <= cap else "no")
            print(f"{name + ' ' + b:<16}" + "".join(f"{c:>20}" for c in cells))


if __name__ == "__main__":
    main()
