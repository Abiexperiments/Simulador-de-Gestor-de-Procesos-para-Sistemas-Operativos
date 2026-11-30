# PCB, estados, causas de terminación
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional


class ProcessState(Enum):
    LISTO = "LISTO"
    EJECUTANDO = "EJECUTANDO"
    ESPERANDO = "ESPERANDO"
    SUSPENDIDO = "SUSPENDIDO"
    TERMINADO = "TERMINADO"


class TerminationCause(Enum):
    NINGUNA = "N/A"
    NORMAL = "Finalización normal de ejecución"
    USUARIO = "Terminación forzada por el usuario"
    ERROR = "Error en tiempo de ejecución / Fallo de recurso"
    INTERBLOQUEO = "Terminado por resolución de interbloqueo (Deadlock)"


@dataclass
class PCB:
    pid: int
    name: str
    priority: int  # Menor número = mayor prioridad (ej. 1 es más alta que 5)
    burst_time: int  # Tiempo total de CPU requerido (ticks)
    cpu_required: int = 1
    memory_required: int = 512  # En MB
    state: ProcessState = ProcessState.LISTO
    remaining_time: int = field(init=False)
    allocated_resources: Dict[str, int] = field(default_factory=lambda: {"CPU": 0, "MEMORIA_MB": 0})
    termination_cause: TerminationCause = TerminationCause.NINGUNA
    wait_reason: Optional[str] = None

    def __post_init__(self) -> None:
        self.remaining_time = self.burst_time

    def is_finished(self) -> bool:
        return self.remaining_time <= 0 or self.state == ProcessState.TERMINADO

    def __str__(self) -> str:
        res_str = f"CPU:{self.allocated_resources['CPU']}, RAM:{self.allocated_resources['MEMORIA_MB']}MB"
        return (
            f"PID={self.pid:<3} | {self.name:<15} | Estado={self.state.value:<10} | "
            f"Prio={self.priority:<2} | Restante={self.remaining_time}/{self.burst_time} | "
            f"Asig=[{res_str}] | Causa={self.termination_cause.value}"
        )