"""Конфигурация модуля резервного копирования."""
import json
from pathlib import Path

DEFAULT_CONFIG = {
    "source_dir": "source",
    "backup_dir": "backups",
    "restore_dir": "test_restore",
    "interval_minutes": 60,
    "keep_last": 5,
    "journal_path": "journal.json",
}


def load_config(path: str = "config.json") -> dict:
    p = Path(path)
    if not p.exists():
        p.write_text(json.dumps(DEFAULT_CONFIG, indent=2, ensure_ascii=False), encoding="utf-8")
        return dict(DEFAULT_CONFIG)
    return json.loads(p.read_text(encoding="utf-8"))


def ensure_dirs(cfg: dict) -> None:
    """Создаёт backup_dir с правами 700 и restore_dir."""
    bd = Path(cfg["backup_dir"])
    bd.mkdir(parents=True, exist_ok=True)
    try:
        bd.chmod(0o700)
    except (OSError, NotImplementedError):
        pass
    Path(cfg["restore_dir"]).mkdir(parents=True, exist_ok=True)