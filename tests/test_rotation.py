from pathlib import Path

from backup import create_backup, rotate_backups


def test_rotation_keeps_last(cfg):
    for _ in range(cfg["keep_last"] + 2):
        create_backup(cfg, "pwd123")
    files = list(Path(cfg["backup_dir"]).glob("backup_*.zip"))
    assert len(files) == cfg["keep_last"]


def test_rotation_removes_oldest(cfg):
    names = []
    for _ in range(cfg["keep_last"] + 1):
        entry = create_backup(cfg, "pwd123")
        names.append(entry["filename"])
    remaining = {p.name for p in Path(cfg["backup_dir"]).glob("backup_*.zip")}
    assert names[0] not in remaining
    assert set(names[1:]) == remaining


def test_rotate_backups_manual(cfg):
    # создаём файлы вручную, чтобы не зависеть от авто-ротации в create_backup
    backup_dir = Path(cfg["backup_dir"])
    backup_dir.mkdir(parents=True, exist_ok=True)
    for i in range(cfg["keep_last"] + 3):
        (backup_dir / f"backup_2025010{i}_120000.zip").write_bytes(b"x")
    removed = rotate_backups(cfg)
    assert len(removed) == 3
    assert len(list(backup_dir.glob("backup_*.zip"))) == cfg["keep_last"]