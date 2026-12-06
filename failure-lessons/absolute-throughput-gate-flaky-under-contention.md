# Failure Lesson: Absolute wall-clock throughput threshold in a unit test (FL-029)

## What happened
`tests/test_benchmark_meta_ontology.py` asserted `lowered_eps >= 10000` events/sec from a single timed run. Under CPU contention (pytest-xdist with more workers than cores, shared CI runners) throughput falls below any host-specific constant, and the test failed intermittently. Four concurrent copies on one CPU failed 24 of 24 times.

## Guard
The gate is now relative (lowered wall time within 1.5x of the handwritten DEVS baseline, both measured in the same process) and uses the minimum over 3 repeats. Do not assert absolute speed in the default test suite.
