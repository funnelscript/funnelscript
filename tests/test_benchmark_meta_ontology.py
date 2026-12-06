"""Suite 6 Smoke Test: Verify benchmark_meta_ontology runs and passes Gate G6."""

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.benchmark_meta_ontology import run_benchmark


@pytest.mark.benchmark
def test_meta_ontology_benchmark_gate_g6_smoke() -> None:
    """Smoke test ensuring zero-cost lowering abstraction executes cleanly with low memory footprint."""
    results = run_benchmark(num_events=5000, repeats=3)
    assert results["num_events"] == 5000
    assert results["mem_overhead_pct"] <= 5.0, (
        f"Memory overhead {results['mem_overhead_pct']:.2f}% exceeded 5.0% threshold"
    )
    # Relative throughput proves zero reflection in the hot path independently of host speed and
    # CPU contention: lowered execution must stay within 1.5x of the handwritten DEVS baseline.
    ratio = results["lowered_time_sec"] / results["raw_time_sec"]
    assert ratio <= 1.5, f"Lowered/raw wall-time ratio {ratio:.2f} exceeds 1.5"


def test_run_benchmark_reports_minimum_over_repeats(monkeypatch: pytest.MonkeyPatch) -> None:
    import scripts.benchmark_meta_ontology as bench

    raw = iter([(0.9, 100), (0.5, 100), (0.7, 100)])
    lowered = iter([(0.8, 100), (0.6, 100), (0.9, 100)])
    monkeypatch.setattr(bench, "benchmark_raw_devs", lambda n=0: next(raw) if n > 1000 else (0.0, 0))
    monkeypatch.setattr(bench, "benchmark_lowered_meta_ontology", lambda n=0: next(lowered) if n > 1000 else (0.0, 0))
    results = bench.run_benchmark(num_events=5000, repeats=3)
    assert results["raw_time_sec"] == 0.5
    assert results["lowered_time_sec"] == 0.6
