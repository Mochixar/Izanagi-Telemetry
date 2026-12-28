import argparse
import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", required=True)
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--out-jsonl", default="data/out/runs.jsonl")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()

    binary = Path(args.binary)
    raw_dir = Path(args.raw_dir)
    out_jsonl = Path(args.out_jsonl)
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)

    files = sorted(p for p in raw_dir.iterdir() if p.is_file())
    rows = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for src in files:
            raw_size = src.stat().st_size
            raw_hash = sha256_file(src)
            for rep in range(1, args.repeats + 1):
                comp_dst = tmp_dir / f"{src.stem}.rep{rep}.bin"
                decomp_dst = tmp_dir / f"{src.stem}.rep{rep}.out"

                t0 = time.perf_counter()
                c_proc = subprocess.run(
                    [str(binary), "compress", str(src), str(comp_dst)],
                    capture_output=True,
                    text=True,
                )
                c_ms = (time.perf_counter() - t0) * 1000.0

                comp_size = comp_dst.stat().st_size if comp_dst.exists() else 0
                d_proc = subprocess.run(
                    [str(binary), "decompress", str(comp_dst), str(decomp_dst)],
                    capture_output=True,
                    text=True,
                )
                roundtrip_match = (
                    d_proc.returncode == 0
                    and decomp_dst.exists()
                    and sha256_file(decomp_dst) == raw_hash
                )

                rows.append(
                    {
                        "file": src.name,
                        "repeat": rep,
                        "raw_bytes": raw_size,
                        "comp_bytes": comp_size,
                        "ratio": (comp_size / raw_size) if raw_size else None,
                        "compress_ms": round(c_ms, 3),
                        "exit_code": c_proc.returncode,
                        "decomp_exit_code": d_proc.returncode,
                        "roundtrip_match": roundtrip_match,
                    }
                )

    with out_jsonl.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")

    print(f"Wrote {len(rows)} benchmark rows to {out_jsonl}")


if __name__ == "__main__":
    main()
