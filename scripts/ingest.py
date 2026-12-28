import json
from pathlib import Path
import duckdb

jsonl_path = Path("data/out/runs.jsonl")
db_path = Path("data/duckdb/benchmark.duckdb")
db_path.parent.mkdir(parents=True, exist_ok=True)

rows = [
    json.loads(line)
    for line in jsonl_path.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

con = duckdb.connect(str(db_path))
con.execute(
    """
    CREATE TABLE IF NOT EXISTS runs (
        file VARCHAR,
        repeat INTEGER,
        raw_bytes BIGINT,
        comp_bytes BIGINT,
        ratio DOUBLE,
        compress_ms DOUBLE,
        exit_code INTEGER,
        decomp_exit_code INTEGER,
        roundtrip_match BOOLEAN
    )
    """
)
con.execute("DELETE FROM runs")
con.executemany(
    "INSERT INTO runs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
    [
        (
            r["file"],
            r["repeat"],
            r["raw_bytes"],
            r["comp_bytes"],
            r["ratio"],
            r["compress_ms"],
            r["exit_code"],
            r["decomp_exit_code"],
            r["roundtrip_match"],
        )
        for r in rows
    ],
)
count = con.execute("SELECT COUNT(*) FROM runs").fetchone()[0]
con.close()
print(f"Loaded {count} rows into {db_path}")
