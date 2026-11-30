# CPU, Memoria, conflictos y liberación
from typing import Tuple
from src.core.process import PCB
from src.ui.logger import EventLogger


class ResourceManager:
    def __init__(self, total_cpu: int = 1, total_memory_mb: int = 4096, logger: EventLogger = None) -> None:
        self.total_cpu = total_cpu
        self.total_memory_mb = total_memory_mb
        self.available_cpu = total_cpu
        self.available_memory_mb = total_memory_mb
        self.logger = logger

    def _log(self, msg: str) -> None:
        if self.logger:
            self.logger.log("RECURSOS", msg)

    def check_availability(self, cpu_req: int, mem_req: int) -> Tuple[bool, str]:
        if cpu_req > self.total_cpu or mem_req > self.total_memory_mb:
            return False, (
                f"Conflicto estructural: solicitud ({cpu_req} CPU, {mem_req}MB) excede "
                f"capacidad máxima ({self.total_cpu} CPU, {self.total_memory_mb}MB)."
            )
        if cpu_req > self.available_cpu:
            return False, f"Conflicto de CPU: solicitados {cpu_req}, disponibles {self.available_cpu}."
        if mem_req > self.available_memory_mb:
            return False, f"Conflicto de Memoria: solicitados {mem_req}MB, disponibles {self.available_memory_mb}MB."
        return True, "Recursos disponibles."

    def allocate(self, process: PCB) -> Tuple[bool, str]:
        # Si ya tiene los recursos asignados, no volver a descontar
        if (
            process.allocated_resources["CPU"] == process.cpu_required
            and process.allocated_resources["MEMORIA_MB"] == process.memory_required
        ):
            return True, "El proceso ya posee sus recursos."

        ok, reason = self.check_availability(process.cpu_required, process.memory_required)
        if not ok:
            self._log(f"CONFLICTO para PID {process.pid} ({process.name}): {reason}")
            return False, reason

        self.available_cpu -= process.cpu_required
        self.available_memory_mb -= process.memory_required
        process.allocated_resources["CPU"] = process.cpu_required
        process.allocated_resources["MEMORIA_MB"] = process.memory_required

        self._log(
            f"Asignados {process.cpu_required} CPU y {process.memory_required}MB a PID {process.pid} ({process.name}). "
            f"Restante -> CPU: {self.available_cpu}/{self.total_cpu}, RAM: {self.available_memory_mb}/{self.total_memory_mb}MB"
        )
        return True, "Asignación exitosa."

    def allocate_extra(self, process: PCB, extra_cpu: int, extra_mem_mb: int) -> Tuple[bool, str]:
        ok, reason = self.check_availability(extra_cpu, extra_mem_mb)
        if not ok:
            self._log(f"CONFLICTO solicitud extra PID {process.pid}: {reason}")
            return False, reason

        self.available_cpu -= extra_cpu
        self.available_memory_mb -= extra_mem_mb
        process.allocated_resources["CPU"] += extra_cpu
        process.allocated_resources["MEMORIA_MB"] += extra_mem_mb
        self._log(f"Solicitud extra concedida a PID {process.pid}: +{extra_cpu} CPU, +{extra_mem_mb}MB.")
        return True, "Recursos adicionales asignados."

    def release(self, process: PCB, abrupt: bool = False) -> None:
        cpu_held = process.allocated_resources["CPU"]
        mem_held = process.allocated_resources["MEMORIA_MB"]

        if cpu_held == 0 and mem_held == 0:
            return

        self.available_cpu = min(self.total_cpu, self.available_cpu + cpu_held)
        self.available_memory_mb = min(self.total_memory_mb, self.available_memory_mb + mem_held)
        process.allocated_resources["CPU"] = 0
        process.allocated_resources["MEMORIA_MB"] = 0

        mode = "ABRUPTA (forzada)" if abrupt else "NORMAL"
        self._log(
            f"Liberación {mode} de PID {process.pid} ({process.name}): +{cpu_held} CPU, +{mem_held}MB. "
            f"Disponible -> CPU: {self.available_cpu}/{self.total_cpu}, RAM: {self.available_memory_mb}/{self.total_memory_mb}MB"
        )

    def status_summary(self) -> str:
        return (
            f"CPU Disponible: {self.available_cpu}/{self.total_cpu} | "
            f"Memoria Disponible: {self.available_memory_mb}/{self.total_memory_mb} MB"
        )