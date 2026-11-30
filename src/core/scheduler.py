# FCFS, SJF, Round Robin, Prioridades
from collections import deque
from enum import Enum
from typing import Deque, Dict, List, Optional
from src.core.process import PCB, ProcessState, TerminationCause
from src.core.resource import ResourceManager
from src.ui.logger import EventLogger


class SchedulingAlgorithm(Enum):
    FCFS = "FCFS"
    SJF = "SJF"
    ROUND_ROBIN = "ROUND_ROBIN"
    PRIORITY = "PRIORITY"


class Scheduler:
    def __init__(
        self,
        algorithm: SchedulingAlgorithm,
        resource_manager: ResourceManager,
        logger: EventLogger,
        quantum: int = 2,
    ) -> None:
        self.algorithm = algorithm
        self.resource_manager = resource_manager
        self.logger = logger
        self.quantum = max(1, quantum)

        self._next_pid = 1
        self.processes: Dict[int, PCB] = {}
        self.ready_queue: Deque[int] = deque()
        self.waiting_queue: Deque[int] = deque()
        self.suspended_queue: Deque[int] = deque()
        self.current_pid: Optional[int] = None
        self._quantum_counter = 0

    def create_process(
        self,
        name: str,
        burst_time: int,
        priority: int = 3,
        cpu_required: int = 1,
        memory_required: int = 512,
    ) -> PCB:
        pid = self._next_pid
        self._next_pid += 1
        pcb = PCB(
            pid=pid,
            name=name,
            priority=priority,
            burst_time=burst_time,
            cpu_required=cpu_required,
            memory_required=memory_required,
        )
        self.processes[pid] = pcb
        self.ready_queue.append(pid)
        self.logger.log(
            "PROCESO",
            f"Creado PID {pid} ('{name}') | Burst={burst_time}, Prio={priority}, Req=({cpu_required} CPU, {memory_required}MB)",
        )
        return pcb

    def suspend_process(self, pid: int) -> bool:
        pcb = self.processes.get(pid)
        if not pcb or pcb.state in (ProcessState.TERMINADO, ProcessState.SUSPENDIDO):
            return False

        if self.current_pid == pid:
            self.current_pid = None
            self._quantum_counter = 0
            # En sistemas reales al suspender a disco se libera CPU
            self.resource_manager.release(pcb, abrupt=False)

        if pid in self.ready_queue:
            self.ready_queue.remove(pid)
        if pid in self.waiting_queue:
            self.waiting_queue.remove(pid)

        pcb.state = ProcessState.SUSPENDIDO
        self.suspended_queue.append(pid)
        self.logger.log("ESTADO", f"PID {pid} ({pcb.name}) -> SUSPENDIDO.")
        return True

    def resume_process(self, pid: int) -> bool:
        pcb = self.processes.get(pid)
        if not pcb or pcb.state != ProcessState.SUSPENDIDO:
            return False

        if pid in self.suspended_queue:
            self.suspended_queue.remove(pid)

        pcb.state = ProcessState.LISTO
        pcb.wait_reason = None
        self.ready_queue.append(pid)
        self.logger.log("ESTADO", f"PID {pid} ({pcb.name}) reanudado -> LISTO.")
        return True

    def terminate_process(self, pid: int, cause: TerminationCause = TerminationCause.USUARIO) -> bool:
        pcb = self.processes.get(pid)
        if not pcb or pcb.state == ProcessState.TERMINADO:
            return False

        abrupt = cause != TerminationCause.NORMAL
        if self.current_pid == pid:
            self.current_pid = None
            self._quantum_counter = 0

        if pid in self.ready_queue:
            self.ready_queue.remove(pid)
        if pid in self.waiting_queue:
            self.waiting_queue.remove(pid)
        if pid in self.suspended_queue:
            self.suspended_queue.remove(pid)

        self.resource_manager.release(pcb, abrupt=abrupt)
        pcb.state = ProcessState.TERMINADO
        pcb.termination_cause = cause

        tipo = "NORMAL" if not abrupt else "FORZADA"
        self.logger.log("TERMINACION", f"PID {pid} ({pcb.name}) terminación {tipo}. Causa: {cause.value}")
        return True

    def block_process(self, pid: int, reason: str) -> None:
        pcb = self.processes.get(pid)
        if not pcb or pcb.state == ProcessState.TERMINADO:
            return
        if self.current_pid == pid:
            self.current_pid = None
            self._quantum_counter = 0
        if pid in self.ready_queue:
            self.ready_queue.remove(pid)
        pcb.state = ProcessState.ESPERANDO
        pcb.wait_reason = reason
        if pid not in self.waiting_queue:
            self.waiting_queue.append(pid)
        self.logger.log("ESTADO", f"PID {pid} ({pcb.name}) -> ESPERANDO ({reason}).")

    def unblock_process(self, pid: int) -> None:
        pcb = self.processes.get(pid)
        if not pcb or pcb.state != ProcessState.ESPERANDO:
            return
        if pid in self.waiting_queue:
            self.waiting_queue.remove(pid)
        pcb.state = ProcessState.LISTO
        pcb.wait_reason = None
        self.ready_queue.append(pid)
        self.logger.log("ESTADO", f"PID {pid} ({pcb.name}) desbloqueado -> LISTO.")

    def _retry_waiting_processes(self) -> None:
        """Reintenta procesos bloqueados por falta de recursos."""
        for pid in list(self.waiting_queue):
            pcb = self.processes[pid]
            if pcb.wait_reason and "Conflicto" in pcb.wait_reason:
                ok, _ = self.resource_manager.check_availability(pcb.cpu_required, pcb.memory_required)
                if ok:
                    self.unblock_process(pid)

    def _select_next_pid(self) -> Optional[int]:
        if not self.ready_queue:
            return None

        if self.algorithm == SchedulingAlgorithm.FCFS:
            return self.ready_queue.popleft()

        if self.algorithm == SchedulingAlgorithm.ROUND_ROBIN:
            return self.ready_queue.popleft()

        if self.algorithm == SchedulingAlgorithm.SJF:
            best_pid = min(self.ready_queue, key=lambda p: self.processes[p].remaining_time)
            self.ready_queue.remove(best_pid)
            return best_pid

        if self.algorithm == SchedulingAlgorithm.PRIORITY:
            best_pid = min(self.ready_queue, key=lambda p: self.processes[p].priority)
            self.ready_queue.remove(best_pid)
            return best_pid

        return self.ready_queue.popleft()

    def step(self) -> None:
        """Ejecuta un ciclo (tick) de reloj del planificador."""
        self._retry_waiting_processes()

        # Si hay un proceso ejecutándose, verificar expropiación en algoritmos apropiativos
        if self.current_pid is not None:
            curr = self.processes[self.current_pid]
            if self.algorithm == SchedulingAlgorithm.PRIORITY and self.ready_queue:
                highest_ready_pid = min(self.ready_queue, key=lambda p: self.processes[p].priority)
                if self.processes[highest_ready_pid].priority < curr.priority:
                    self.logger.log(
                        "PLANIFICADOR",
                        f"Expropiación por Prioridad: PID {highest_ready_pid} reemplaza a PID {curr.pid}",
                    )
                    # Liberar CPU temporalmente para cederla al de mayor prioridad
                    self.resource_manager.release(curr, abrupt=False)
                    curr.state = ProcessState.LISTO
                    self.ready_queue.append(curr.pid)
                    self.current_pid = None

        # Seleccionar nuevo proceso si la CPU está libre
        while self.current_pid is None and self.ready_queue:
            candidate_pid = self._select_next_pid()
            if candidate_pid is None:
                break
            pcb = self.processes[candidate_pid]

            ok, reason = self.resource_manager.allocate(pcb)
            if not ok:
                # Si excede recursos físicos totales, terminar por error; si es temporal, poner en espera
                if "estructural" in reason:
                    self.terminate_process(pcb.pid, TerminationCause.ERROR)
                else:
                    self.block_process(pcb.pid, reason)
                continue

            self.current_pid = pcb.pid
            self._quantum_counter = 0
            pcb.state = ProcessState.EJECUTANDO
            self.logger.log("PLANIFICADOR", f"[{self.algorithm.value}] PID {pcb.pid} ({pcb.name}) -> EJECUTANDO.")

        if self.current_pid is None:
            self.logger.log("PLANIFICADOR", "CPU inactiva (sin procesos listos ejecutables).")
            return

        # Ejecutar 1 tick sobre el proceso actual
        running = self.processes[self.current_pid]
        running.remaining_time -= 1
        self._quantum_counter += 1
        self.logger.log(
            "EJECUCION",
            f"Tick en PID {running.pid} ({running.name}) | Restante: {running.remaining_time} | Quantum: {self._quantum_counter}/{self.quantum}",
        )

        # Verificar finalización normal
        if running.remaining_time <= 0:
            self.terminate_process(running.pid, TerminationCause.NORMAL)
            return

        # Verificar fin de quantum en Round Robin
        if self.algorithm == SchedulingAlgorithm.ROUND_ROBIN and self._quantum_counter >= self.quantum:
            self.logger.log(
                "PLANIFICADOR",
                f"Quantum agotado ({self.quantum}) para PID {running.pid} ({running.name}) -> LISTO.",
            )
            self.resource_manager.release(running, abrupt=False)
            running.state = ProcessState.LISTO
            self.ready_queue.append(running.pid)
            self.current_pid = None
            self._quantum_counter = 0

    def has_pending_work(self) -> bool:
        return self.current_pid is not None or len(self.ready_queue) > 0