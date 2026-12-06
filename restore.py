"""Восстановление из зашифрованного архива в тестовую папку."""
from pathlib import Path

import pyzipper

from journal import get_entry


def restore_backup(cfg: dict, backup_id: int, password: str) -> dict:
    entry = get_entry(cfg["journal_path"], backup_id)
    if not entry:
        raise ValueError(f"Копия с id={backup_id} не найдена в журнале")

    zip_path = Path(cfg["backup_dir"]) / entry["filename"]
    if not zip_path.exists():
        raise FileNotFoundError(f"Файл копии отсутствует: {zip_path}")

    restore_dir = Path(cfg["restore_dir"])
    restore_dir.mkdir(parents=True, exist_ok=True)

    pwd_bytes = password.encode("utf-8")

    with pyzipper.AESZipFile(str(zip_path)) as zf:
        zf.setpassword(pwd_bytes)
        try:
            error = zf.testzip()
        except RuntimeError:
            raise ValueError("Неверный пароль или архив повреждён")
        if error is not None:
            raise ValueError("Неверный пароль или архив повреждён")

        for info in zf.infolist():
            if info.is_dir():
                continue
            target = restore_dir / info.filename
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(target, "wb") as dst:
                dst.write(src.read())

    return {"restored_to": str(restore_dir), "source_id": backup_id}