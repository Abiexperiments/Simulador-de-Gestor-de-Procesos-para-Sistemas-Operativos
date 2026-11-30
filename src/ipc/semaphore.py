# Semáforos y Mutex
from collections import deque
from typing import Deque, Optional
from src.core.scheduler import Scheduler
from src.ui.logger import EventLogger


class Semaphore:
    def __init__(self, name: str, initial_value: int, scheduler: Scheduler, logger: EventLogger) -> None:
        self.name = name
        self.value = initial_value
        self.scheduler = scheduler
        self.logger = logger
        self.wait_queue: Deque[int] = deque()

    def wait(self, pid: int) -> bool:
        """Operación P / down / acquire. Retorna True si adquiere, False si bloquea el proceso."""
        if self.value > 0:
            self.value -= 1
            self.logger.log("SYNC", f"Semáforo '{self.name}': PID {pid} adquirió recurso (valor={self.value}).")
            return True
        else:
            if pid not in self.wait_queue:
                self.wait_queue.append(pid)
            self.scheduler.block_process(pid, f"Esperando semáforo '{self.name}'")
            self.logger.log("SYNC", f"Semáforo '{self.name}': PID {pid} bloqueado en cola de espera.")
            return False

    def signal(self) -> Optional[int]:
        """Operación V / up / release. Despierta al siguiente proceso en espera si existe."""
        if self.wait_queue:
            woken_pid = self.wait_queue.popleft()
            self.scheduler.unblock_process(woken_pid)
            self.logger.log("SYNC", f"Semáforo '{self.name}': despertó a PID {woken_pid}.")
            return woken_pid
        else:
            self.value += 1
            self.logger.log("SYNC", f"Semáforo '{self.name}': incrementado (valor={self.value}).")
            return None


class Mutex(Semaphore):
    def __init__(self, name: str, scheduler: Scheduler, logger: EventLogger) -> None:
        super().__init__(name=name, initial_value=1, scheduler=scheduler, logger=logger)
        self.owner_pid: Optional[int] = None

    def lock(self, pid: int) -> bool:
        acquired = self.wait(pid)
        if acquired:
            self.owner_pid = pid
        return acquired

    def unlock(self, pid: int) -> bool:
        if self.owner_pid != pid:
            self.logger.log("SYNC", f"ERROR Mutex '{self.name}': PID {pid} intentó liberar sin ser propietario.")
            return False
        self.owner_pid = None
        woken = self.signal()
        if woken is not None:
            self.owner_pid = woken
        return True