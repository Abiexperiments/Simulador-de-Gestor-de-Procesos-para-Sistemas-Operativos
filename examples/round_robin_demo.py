from src.core.scheduler import Scheduler


def load_sample_workload(scheduler: Scheduler) -> None:
    scheduler.create_process(name="KernelWorker", burst_time=4, priority=1, cpu_required=1, memory_required=1024)
    scheduler.create_process(name="Compilador", burst_time=6, priority=3, cpu_required=1, memory_required=2048)
    scheduler.create_process(name="BaseDatos", burst_time=5, priority=2, cpu_required=1, memory_required=2560)
    scheduler.create_process(name="Navegador", burst_time=3, priority=4, cpu_required=1, memory_required=1024)