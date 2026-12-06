from pathlib import Path

from backup import create_backup
from restore import restore_backup


def test_restore_ok(cfg):
    entry = create_backup(cfg, "pwd123")
    res = restore_backup(cfg, entry["id"], "pwd123")
    restore_dir = Path(res["restored_to"])
    assert restore_dir.exists()
    assert (restore_dir / "a.txt").read_text(encoding="utf-8") == "hello"
    assert (restore_dir / "sub" / "c.txt").read_text(encoding="utf-8") == "nested"


def test_restore_wrong_password(cfg):
    entry = create_backup(cfg, "pwd123")
    try:
        restore_backup(cfg, entry["id"], "wrong")
        assert False, "должно быть исключение"
    except ValueError as e:
        assert "Неверный пароль" in str(e)


def test_restore_missing_id(cfg):
    try:
        restore_backup(cfg, 999, "pwd123")
        assert False
    except ValueError as e:
        assert "не найдена" in str(e)