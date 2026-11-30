# Pruebas unitarias (unittest)
import unittest
from src.core.process import ProcessState, TerminationCause
from src.core.resource import ResourceManager
from src.core.scheduler import Scheduler, SchedulingAlgorithm
from src.ipc.channel import MessageChannel
from src.ipc.semaphore import Mutex, Semaphore
from src.ui.logger import EventLogger


class TestSimuladorProcesos(unittest.TestCase):
    def setUp(self) -> None:
        self.logger = EventLogger()
        self.rm = ResourceManager(total_cpu=1, total_memory_mb=4096, logger=self.logger)
        self.sched = Scheduler(SchedulingAlgorithm.ROUND_ROBIN, self.rm, self.logger, quantum=2)

    def test_resource_conflict_and_release(self) -> None:
        p1 = self.sched.create_process("P1", burst_time=3, cpu_required=1, memory_required=3072)
        p2 = self.sched.create_process("P2", burst_time=2, cpu_required=1, memory_required=2048)

        self.sched.step()  # P1 toma CPU y 3072MB
        self.assertEqual(p1.state, ProcessState.EJECUTANDO)
        self.assertEqual(self.rm.available_memory_mb, 1024)

        self.sched.step()  # P1 agota quantum (2) y libera recursos
        self.assertEqual(self.rm.available_memory_mb, 4096)

        self.sched.step()  # P2 entra ahora que hay memoria disponible
        self.assertEqual(p2.state, ProcessState.EJECUTANDO)

    def test_forced_termination(self) -> None:
        p1 = self.sched.create_process("P1", burst_time=5, cpu_required=1, memory_required=2048)
        self.sched.step()
        self.sched.terminate_process(p1.pid, TerminationCause.INTERBLOQUEO)

        self.assertEqual(p1.state, ProcessState.TERMINADO)
        self.assertEqual(p1.termination_cause, TerminationCause.INTERBLOQUEO)
        self.assertEqual(self.rm.available_cpu, 1)
        self.assertEqual(self.rm.available_memory_mb, 4096)

    def test_ipc_and_semaphore(self) -> None:
        p1 = self.sched.create_process("Sender", burst_time=2)
        p2 = self.sched.create_process("Receiver", burst_time=2)
        ch = MessageChannel("TestCh", capacity=1, logger=self.logger)
        sem = Semaphore("TestSem", initial_value=1, scheduler=self.sched, logger=self.logger)

        self.assertTrue(sem.wait(p1.pid))
        self.assertFalse(sem.wait(p2.pid))  # P2 debe quedar bloqueado
        self.assertEqual(p2.state, ProcessState.ESPERANDO)

        self.assertTrue(ch.send(p1.pid, "Hola"))
        sem.signal()  # Despierta a P2
        self.assertEqual(p2.state, ProcessState.LISTO)
        msg = ch.receive(p2.pid)
        self.assertEqual(msg.payload, "Hola")


if __name__ == "__main__":
    unittest.main()