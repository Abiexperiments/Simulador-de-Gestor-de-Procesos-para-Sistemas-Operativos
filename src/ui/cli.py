# Menú interactivo de consola
from examples.productor_consumidor import run_producer_consumer_demo
from examples.round_robin_demo import load_sample_workload
from src.core.process import TerminationCause
from src.core.resource import ResourceManager
from src.core.scheduler import Scheduler, SchedulingAlgorithm
from src.ui.logger import EventLogger


class SimulatorCLI:
    def __init__(self) -> None:
        self.logger = EventLogger()
        self.resource_manager = self._configure_resources()
        self.scheduler = self._configure_scheduler()

    def _configure_resources(self) -> ResourceManager:
        print("=== CONFIGURACIÓN DE HARDWARE DEL SIMULADOR ===")
        cpu_in = input("Cantidad de CPUs disponibles [Enter = 1]: ").strip()
        ram_in = input("Memoria RAM total en MB [Enter = 4096]: ").strip()
        cpus = int(cpu_in) if cpu_in.isdigit() and int(cpu_in) > 0 else 1
        ram = int(ram_in) if ram_in.isdigit() and int(ram_in) > 0 else 4096
        return ResourceManager(total_cpu=cpus, total_memory_mb=ram, logger=self.logger)

    def _configure_scheduler(self) -> Scheduler:
        print("\n=== SELECCIÓN DE ALGORITMO DE PLANIFICACIÓN ===")
        print("1. FCFS (First-Come, First-Served)")
        print("2. SJF (Shortest Job First)")
        print("3. Round Robin (Quantum configurable)")
        print("4. Por Prioridades (Apropiativo)")
        choice = input("Seleccione algoritmo [1-4, Enter = 3]: ").strip()

        mapping = {
            "1": SchedulingAlgorithm.FCFS,
            "2": SchedulingAlgorithm.SJF,
            "3": SchedulingAlgorithm.ROUND_ROBIN,
            "4": SchedulingAlgorithm.PRIORITY,
        }
        algo = mapping.get(choice, SchedulingAlgorithm.ROUND_ROBIN)
        quantum = 2
        if algo == SchedulingAlgorithm.ROUND_ROBIN:
            q_in = input("Ingrese el Quantum en ticks [Enter = 2]: ").strip()
            if q_in.isdigit() and int(q_in) > 0:
                quantum = int(q_in)

        self.logger.log("SISTEMA", f"Simulador iniciado con algoritmo {algo.value} (Quantum={quantum}).")
        return Scheduler(algorithm=algo, resource_manager=self.resource_manager, logger=self.logger, quantum=quantum)

    def _print_processes_and_queues(self) -> None:
        print("\n--- ESTADO DE PROCESOS (PCB) ---")
        if not self.scheduler.processes:
            print("No hay procesos registrados.")
        else:
            for pcb in self.scheduler.processes.values():
                print(pcb)

        print("\n--- RECURSOS Y COLAS DE PLANIFICACIÓN ---")
        print(self.resource_manager.status_summary())
        print(f"Algoritmo activo: {self.scheduler.algorithm.value} (Quantum={self.scheduler.quantum})")
        print(f"En ejecución (PID): {self.scheduler.current_pid}")
        print(f"Cola LISTOS:        {list(self.scheduler.ready_queue)}")
        print(f"Cola ESPERANDO:     {list(self.scheduler.waiting_queue)}")
        print(f"Cola SUSPENDIDOS:   {list(self.scheduler.suspended_queue)}")

    def _create_process_menu(self) -> None:
        name = input("Nombre del proceso: ").strip() or "Proceso"
        burst = int(input("Tiempo de ráfaga (ticks) [ej. 4]: ").strip() or "4")
        prio = int(input("Prioridad (1=Alta .. 5=Baja) [ej. 3]: ").strip() or "3")
        cpu = int(input("CPUs requeridas [ej. 1]: ").strip() or "1")
        ram = int(input("Memoria requerida en MB [ej. 512]: ").strip() or "512")
        pcb = self.scheduler.create_process(name, burst, prio, cpu, ram)
        print(f"Proceso creado -> {pcb}")

    def _force_terminate_menu(self) -> None:
        pid = int(input("Ingrese PID a terminar: ").strip())
        print("Causa de terminación:")
        print("1. Usuario (Forzada)")
        print("2. Error en ejecución")
        print("3. Interbloqueo (Deadlock)")
        c = input("Seleccione causa [1-3]: ").strip()
        cause_map = {
            "1": TerminationCause.USUARIO,
            "2": TerminationCause.ERROR,
            "3": TerminationCause.INTERBLOQUEO,
        }
        cause = cause_map.get(c, TerminationCause.USUARIO)
        if self.scheduler.terminate_process(pid, cause):
            print(f"PID {pid} terminado correctamente.")
        else:
            print("No se pudo terminar el proceso (PID inexistente o ya terminado).")

    def run(self) -> None:
        while True:
            print("\n================ MENÚ SIMULADOR DE PROCESOS ================")
            print("1. Crear proceso manualmente")
            print("2. Cargar lote de procesos de prueba")
            print("3. Ejecutar 1 ciclo de reloj (Tick)")
            print("4. Ejecutar hasta completar cola actual")
            print("5. Listar procesos (PCB), recursos y colas")
            print("6. Suspender proceso")
            print("7. Reanudar proceso")
            print("8. Forzar terminación de proceso (Usuario/Error/Deadlock)")
            print("9. Ejecutar Demo IPC: Productor-Consumidor (Mensajes + Semáforos)")
            print("10. Mostrar logs de eventos")
            print("0. Salir")
            opt = input("Opción: ").strip()

            try:
                if opt == "1":
                    self._create_process_menu()
                elif opt == "2":
                    load_sample_workload(self.scheduler)
                    print("Lote de procesos cargado en cola de listos.")
                elif opt == "3":
                    self.scheduler.step()
                    self._print_processes_and_queues()
                elif opt == "4":
                    ticks = 0
                    while self.scheduler.has_pending_work() and ticks < 100:
                        self.scheduler.step()
                        ticks += 1
                    print(f"Ejecución completada en {ticks} ticks.")
                    self._print_processes_and_queues()
                elif opt == "5":
                    self._print_processes_and_queues()
                elif opt == "6":
                    pid = int(input("PID a suspender: ").strip())
                    print("Suspendido." if self.scheduler.suspend_process(pid) else "Operación inválida.")
                elif opt == "7":
                    pid = int(input("PID a reanudar: ").strip())
                    print("Reanudado." if self.scheduler.resume_process(pid) else "Operación inválida.")
                elif opt == "8":
                    self._force_terminate_menu()
                elif opt == "9":
                    run_producer_consumer_demo(self.scheduler, self.logger)
                elif opt == "10":
                    print("\n--- LOGS DE EVENTOS DEL SISTEMA ---")
                    for line in self.logger.get_logs():
                        print(line)
                elif opt == "0":
                    print("Saliendo del simulador...")
                    break
                else:
                    print("Opción no válida.")
            except ValueError:
                print("Error: ingrese valores numéricos válidos.")