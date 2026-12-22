"""Deterministic CPU-only memory estimates; not a runtime benchmark."""

MIB = 2**20
SIZES = {"10M": 10_000_000, "100M": 100_000_000, "500M": 500_000_000,
         "1B": 1_000_000_000, "3B": 3_000_000_000, "7B": 7_000_000_000,
         "8B": 8_000_000_000}
RESERVE_MIB = 1024
BASE = ("VRAM_TOTAL_MIB", "VRAM_FREE_01C_MIB", "RAM_TOTAL_MIB", "DISK_FREE_01C_GIB")
METRICS = BASE + ("VRAM_RESERVE_MIB", "SNAPSHOT_AFTER_RESERVE_MIB",
                  "TOTAL_AFTER_RESERVE_MIB", "SCENARIOS", "RUNTIME_MEASURED") + tuple(
    f"{method}_{size}_MIB" for size in SIZES for method in ("FULL_ADAMW", "LORA_BF16_RAW", "QLORA_4BIT_RAW"))


def ceil_ratio(n, d):
    return (n + d - 1) // d


def estimates(total, free, ram, disk):
    if (not all(type(v) is int for v in (total, free, ram, disk)) or
            not 0 < total <= 10**7 or not 0 <= free <= total or
            not 0 < ram <= 10**9 or not 0 <= disk <= 10**9):
        raise ValueError("Invalid resource snapshot")
    result = dict(zip(BASE, (total, free, ram, disk)))
    result.update(VRAM_RESERVE_MIB=RESERVE_MIB,
                  SNAPSHOT_AFTER_RESERVE_MIB=max(0, free - RESERVE_MIB),
                  TOTAL_AFTER_RESERVE_MIB=max(0, total - RESERVE_MIB),
                  SCENARIOS=len(SIZES), RUNTIME_MEASURED=0)
    for size, n in SIZES.items():
        result[f"FULL_ADAMW_{size}_MIB"] = ceil_ratio(18*n, MIB)
        result[f"LORA_BF16_RAW_{size}_MIB"] = ceil_ratio(2*n, MIB)
        result[f"QLORA_4BIT_RAW_{size}_MIB"] = ceil_ratio(n, 2*MIB)
    return result


def validate(data):
    if (not isinstance(data, dict) or set(data) != set(METRICS) or
            any(type(v) is not int for v in data.values()) or
            data != estimates(*(data[k] for k in BASE))):
        raise ValueError("Invalid study metrics")
    return dict(data)


def collect(root, head):
    from tools import gogit as g, final_audit
    inv = g.historical_step(root, g.STEP_C)
    foundation = g.historical_step(root, g.STEP_F)
    for prior in (inv, foundation):
        final_audit.verify_source(root, prior, head)
    g.git(root, "merge-base", "--is-ancestor", inv["source_commit"], foundation["source_commit"])
    m, f = inv["metrics"], foundation["metrics"]
    g.require(f["FOUNDATION_PASS"] == 1 and f["GPU_VRAM_TOTAL_MIB"] == m["GPU_VRAM_TOTAL_MIB"] and
              f["GPU_COUNT"] == m["GPU_COUNT"] == 1 and f["VENV_TORCH_PRESENT"] == 0 and
              foundation["gpu_identity"] == {"model": "NVIDIA GeForce RTX 5060 Laptop GPU",
                                               "pci_device_id": "0x2D1910DE"}, "FOUNDATION_MISMATCH")
    return estimates(m["GPU_VRAM_TOTAL_MIB"], m["GPU_VRAM_FREE_MIB"],
                     m["RAM_TOTAL_MIB"], m["DISK_FREE_GIB"])
