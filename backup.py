"""Создание зашифрованного архива папки-источника."""
from datetime import datetime
from pathlib import Path

import pyzipper

from journal import add_entry


def create_backup(cfg: dict, password: str, comment: str = "manual") -> dict:
    """Создаёт AES-зашифрованный zip папки source_dir. Возвращает запись журнала."""
    source = Path(cfg["source_dir"])
    if not source.exists():
        raise FileNotFoundError(f"Папка-источник не найдена: {source}")

    backup_dir = Path(cfg["backup_dir"])
    backup_dir.mkdir(parents=True, exist_ok=True)
    try:
        backup_dir.chmod(0o700)
    except (OSError, NotImplementedError):
        pass

    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    zip_name = f"backup_{ts}.zip"
    zip_path = backup_dir / zip_name

    pwd_bytes = password.encode("utf-8")

    with pyzipper.AESZipFile(
        str(zip_path),
        "w",
        compression=pyzipper.ZIP_DEFLATED,
        encryption=pyzipper.WZ_AES,
    ) as zf:
        zf.setpassword(pwd_bytes)
        for file in source.glob("**/*"):
            if file.is_file():
                arcname = file.relative_to(source).as_posix()
                zf.write(file, arcname=arcname)

    size = zip_path.stat().st_size
    entry = add_entry(cfg["journal_path"], zip_name, size, "success", comment)
    rotate_backups(cfg)
    return entry


def rotate_backups(cfg: dict) -> list[str]:
    """Удаляет старые архивы, оставляя keep_last последних по имени."""
    backup_dir = Path(cfg["backup_dir"])
    archives = sorted(backup_dir.glob("backup_*.zip"))  # по имени = по времени
    keep = cfg.get("keep_last", 5)
    removed = []
    for old in archives[:-keep] if keep > 0 else archives:
        old.unlink()
        removed.append(old.name)
    return removed