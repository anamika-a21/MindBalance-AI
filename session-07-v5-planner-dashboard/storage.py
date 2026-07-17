
from __future__ import annotations

import json
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)


def load_records(name: str) -> list[dict]:
    path = DATA_DIR / f"{name}.json"
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def append_record(name: str, record: dict) -> None:
    records = load_records(name)
    records.append(record)
    path = DATA_DIR / f"{name}.json"
    path.write_text(json.dumps(records, indent=2), encoding="utf-8")
