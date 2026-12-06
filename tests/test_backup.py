from pathlib import Path

from backup import create_backup
from journal import list_entries


def test_create_backup(cfg):
    entry = create_backup(cfg, "pwd123")
    assert entry["id"] == 1
    assert entry["status"] == "success"
    zip_path = Path(cfg["backup_dir"]) / entry["filename"]
    assert zip_path.exists()
    assert zip_path.name.startswith("backup_")
    assert entry["size_bytes"] > 0


def test_backup_missing_source(cfg):
    cfg["source_dir"] = str(Path(cfg["source_dir"]) / "no_such_dir")
    try:
        create_backup(cfg, "pwd123")
        assert False, "должно быть исключение"
    except FileNotFoundError as e:
        assert "не найдена" in str(e)


def test_journal_records_user(cfg):
    create_backup(cfg, "pwd123")
    entries = list_entries(cfg["journal_path"])
    assert len(entries) == 1
    assert entries[0]["created_by"]