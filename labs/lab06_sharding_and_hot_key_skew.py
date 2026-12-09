"""Zero-GPU lab: Horizontal sharding throughput scaling vs hot-key skew bottleneck."""
from __future__ import annotations


def _cluster_throughput(n_shards: int, hot_key_fraction: float, single_shard_rps: float = 1000.0) -> float:
    # Fraction `hot_key_fraction` serializes on shard 0; remaining (1 - p) spreads evenly across N shards.
    # Total throughput T satisfies: T * (p + (1 - p) / N) <= single_shard_rps (shard 0 saturates first).
    shard0_load_share = hot_key_fraction + (1.0 - hot_key_fraction) / n_shards
    return single_shard_rps / shard0_load_share


def simulate() -> dict:
    """Verify linear scaling for uniform keys and sweep hot-key fraction p to find scaling collapse."""
    uniform_8 = _cluster_throughput(n_shards=8, hot_key_fraction=0.0)
    uniform_64 = _cluster_throughput(n_shards=64, hot_key_fraction=0.0)
    assert uniform_8 == 8000.0 and uniform_64 == 64000.0

    # Parameter sweep: hot-key fraction p at N=64 shards -> scaling collapse when p >= 0.25
    sweep = []
    collapse_p = None
    for p in [0.0, 0.01, 0.05, 0.25, 0.50, 0.80]:
        rps_64 = _cluster_throughput(n_shards=64, hot_key_fraction=p)
        rps_128 = _cluster_throughput(n_shards=128, hot_key_fraction=p)
        doubling_gain = rps_128 / rps_64
        if doubling_gain < 1.05 and collapse_p is None:
            collapse_p = p
        sweep.append({
            "hot_key_fraction": p,
            "rps_64_shards": round(rps_64, 1),
            "rps_128_shards": round(rps_128, 1),
            "doubling_gain_x": round(doubling_gain, 3),
        })

    assert collapse_p == 0.25
    return {
        "lab_id": "lab06_sharding_and_hot_key_skew",
        "topic": "sharding-and-hot-key-skew",
        "status": "passed",
        "metrics": {
            "uniform_64_shards_rps": uniform_64,
            "skew_80pct_64_shards_rps": round(_cluster_throughput(64, 0.80), 1),
            "scaling_collapse_hot_fraction": collapse_p,
            "sweep": sweep,
        },
        "verified_claim": (
            f"Uniform keys scale linearly to {uniform_64:.0f} RPS on 64 shards, but at hot-key fraction "
            f"p>={collapse_p}, doubling to 128 shards yields <1.05x gain because one shard leader serializes traffic."
        ),
    }


if __name__ == "__main__":
    print(simulate())
