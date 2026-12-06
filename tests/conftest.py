import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


@pytest.fixture
def cfg(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    (source / "a.txt").write_text("hello", encoding="utf-8")
    (source / "b.txt").write_text("world", encoding="utf-8")
    (source / "sub").mkdir()
    (source / "sub" / "c.txt").write_text("nested", encoding="utf-8")
    return {
        "source_dir": str(source),
        "backup_dir": str(tmp_path / "backups"),
        "restore_dir": str(tmp_path / "restore"),
        "journal_path": str(tmp_path / "journal.json"),
        "keep_last": 3,
        "interval_minutes": 1,
    }