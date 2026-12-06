"""Создаёт демонстрационную папку source/ с тестовыми файлами."""
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "source"
SOURCE.mkdir(exist_ok=True)

(SOURCE / "data.txt").write_text("Это тестовые данные приложения X.\n" * 100, encoding="utf-8")
(SOURCE / "config.ini").write_text("[app]\nversion=1.0\nmode=demo\n", encoding="utf-8")
(SOURCE / "notes.md").write_text("# Заметки\n\n- файл 1\n- файл 2\n", encoding="utf-8")

print(f"Демо-данные созданы: {SOURCE}")
print(f"Файлов: {len(list(SOURCE.iterdir()))}")