"""Планировщик по интервалу (sched + threading)."""
import sched
import threading
import time

from backup import create_backup


class BackupScheduler:
    def __init__(self, cfg: dict, password_provider):
        self.cfg = cfg
        self.password_provider = password_provider
        self.scheduler = sched.scheduler(time.time, time.sleep)
        self._stop = threading.Event()

    def _job(self):
        try:
            pwd = self.password_provider()
            create_backup(self.cfg, pwd, comment="scheduled")
            print(f"[scheduler] Копия создана: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        except Exception as e:
            print(f"[scheduler] Ошибка: {e}")

    def _loop(self):
        interval = self.cfg.get("interval_minutes", 60) * 60
        while not self._stop.is_set():
            self.scheduler.enter(interval, 1, self._job)
            self.scheduler.run()
            if self._stop.wait(0.1):
                break

    def start(self):
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        for event in self.scheduler.queue:
            try:
                self.scheduler.cancel(event)
            except ValueError:
                pass