@'
# Izanagi Telemetry

Local codec benchmarking and telemetry pipeline for the `amaterasu_core` C++ compression engine. It wraps the compiled CLI binary, runs repeated benchmarks across a 4-file corpus, stores structured metrics in DuckDB, and generates summary reports.

## Pipeline Overview

1. **CLI Wrapper (`bin/bench_cli.cpp`)** — Exposes `compress` and pass-through `decompress` modes for `amaterasu_core`.
2. **Benchmark Runner (`scripts/run_bench.py`)** — Executes repeated runs across `sample.txt`, `sample.json`, `sample.log`, and `random.bin`, logging compression ratios, latency, exit codes, and SHA-256 round-trip checks to `data/out/runs.jsonl`.
3. **Storage (`scripts/ingest.py`)** — Ingests benchmark runs into DuckDB (`data/duckdb/benchmark.duckdb`).
4. **Reporting (`report.qmd` / `report.html`)** — Summarizes per-file ratios, latencies, and integrity checks.

## Current Baseline (12 Runs)

Snapshot tracked in `baselines/baseline_12runs.csv` (`bad_exits = 0`):

- **`sample.txt`**: mean ratio `0.378`, mean latency `33.702 ms`, mismatches `3`
- **`sample.log`**: mean ratio `0.57`, mean latency `45.256 ms`, mismatches `3`
- **`sample.json`**: mean ratio `0.8571`, mean latency `96.103 ms`, mismatches `3`
- **`random.bin`**: mean ratio `1.0039`, mean latency `122.739 ms`, mismatches `3`

*Note: Ratio is `comp_bytes / raw_bytes` (lower is better). All 12 round-trip checks currently fail because `bench_cli.cpp` uses a placeholder pass-through decoder.*

## Next Steps

- Audit `amaterasu_core` source for a real decompression implementation and wire it into `bench_cli.cpp`.
- Benchmark the corpus against standard codecs (`gzip` / `zstd`) for a true ratio-at-latency baseline.
'@ | Set-Content -Path ".\README.md" -Encoding UTF8
