"""CLI-интерфейс."""
import argparse
import getpass
import json
import sys
import time

from backup import create_backup
from config import load_config, ensure_dirs
from journal import list_entries
from restore import restore_backup
from scheduler import BackupScheduler


def ask_password(confirm: bool = False) -> str:
    pwd = getpass.getpass("Пароль для архива: ")
    if confirm:
        pwd2 = getpass.getpass("Повторите пароль: ")
        if pwd != pwd2:
            print("Пароли не совпадают", file=sys.stderr)
            sys.exit(1)
    if len(pwd) < 4:
        print("Пароль должен быть не короче 4 символов", file=sys.stderr)
        sys.exit(1)
    return pwd


def cmd_backup(cfg, args):
    pwd = ask_password(confirm=True)
    t0 = time.perf_counter()
    entry = create_backup(cfg, pwd, comment="manual")
    dt = time.perf_counter() - t0
    print(f"Копия создана: id={entry['id']}, файл={entry['filename']}, "
          f"размер={entry['size_bytes']} байт, время={dt:.3f} с")


def cmd_restore(cfg, args):
    pwd = getpass.getpass("Пароль архива: ")
    t0 = time.perf_counter()
    res = restore_backup(cfg, args.id, pwd)
    dt = time.perf_counter() - t0
    print(f"Восстановлено в {res['restored_to']} за {dt:.3f} с")


def cmd_list(cfg, args):
    entries = list_entries(cfg["journal_path"])
    if not entries:
        print("Журнал пуст")
        return
    print(f"{'id':>4} {'created_at':<20} {'created_by':<12} {'size':>8} filename")
    for e in entries:
        print(f"{e['id']:>4} {e['created_at']:<20} {e['created_by']:<12} "
              f"{e['size_bytes']:>8} {e['filename']}")


def cmd_schedule(cfg, args):
    if args.interval:
        cfg["interval_minutes"] = args.interval
    print(f"Планировщик запущен, интервал: {cfg['interval_minutes']} мин. Ctrl+C — остановка.")
    sched = BackupScheduler(cfg, password_provider=lambda: getpass.getpass("Пароль для плановой копии: "))
    sched.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        sched.stop()
        print("\nПланировщик остановлен")


def cmd_config(cfg, args):
    print(json.dumps(cfg, indent=2, ensure_ascii=False))


def build_parser():
    p = argparse.ArgumentParser(description="Модуль резервного копирования папки")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("backup", help="создать копию").set_defaults(func=cmd_backup)

    r = sub.add_parser("restore", help="восстановить копию в тестовую папку")
    r.add_argument("id", type=int, help="id копии из журнала")
    r.set_defaults(func=cmd_restore)

    sub.add_parser("list", help="список копий").set_defaults(func=cmd_list)

    s = sub.add_parser("schedule", help="запустить планировщик")
    s.add_argument("--interval", type=int, help="интервал в минутах")
    s.set_defaults(func=cmd_schedule)

    sub.add_parser("config", help="показать конфигурацию").set_defaults(func=cmd_config)
    return p


def main():
    cfg = load_config()
    ensure_dirs(cfg)
    args = build_parser().parse_args()
    args.func(cfg, args)


if __name__ == "__main__":
    main()