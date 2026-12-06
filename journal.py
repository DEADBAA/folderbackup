"""Журнал резервных копий (JSON)."""
import getpass
import json
from datetime import datetime
from pathlib import Path


def _load(journal_path: str) -> list[dict]:
    p = Path(journal_path)
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8"))


def _save(journal_path: str, entries: list[dict]) -> None:
    Path(journal_path).write_text(
        json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def add_entry(journal_path: str, filename: str, size_bytes: int,
              status: str = "success", comment: str = "") -> dict:
    entries = _load(journal_path)
    entry = {
        "id": len(entries) + 1,
        "filename": filename,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "created_by": getpass.getuser(),
        "size_bytes": size_bytes,
        "status": status,
        "comment": comment,
    }
    entries.append(entry)
    _save(journal_path, entries)
    return entry


def list_entries(journal_path: str) -> list[dict]:
    """Новые сверху."""
    return list(reversed(_load(journal_path)))


def get_entry(journal_path: str, backup_id: int) -> dict | None:
    for e in _load(journal_path):
        if e["id"] == backup_id:
            return e
    return None