# Caso de uso IPC + Semáforos
from src.core.scheduler import Scheduler
from src.ipc.channel import MessageChannel
from src.ipc.semaphore import Mutex, Semaphore
from src.ui.logger import EventLogger


def run_producer_consumer_demo(scheduler: Scheduler, logger: EventLogger, buffer_size: int = 3, items: int = 5) -> None:
    print(f"\n--- INICIANDO DEMO PRODUCTOR-CONSUMIDOR (Buffer={buffer_size}, Ítems={items}) ---")
    logger.log("DEMO", "Iniciando demostración Productor-Consumidor con IPC y Semáforos.")

    prod = scheduler.create_process(name="Productor", burst_time=items * 2, priority=2, cpu_required=1, memory_required=512)
    cons = scheduler.create_process(name="Consumidor", burst_time=items * 2, priority=2, cpu_required=1, memory_required=512)

    channel = MessageChannel(name="BufferPC", capacity=buffer_size, logger=logger)
    mutex = Mutex(name="MutexBuffer", scheduler=scheduler, logger=logger)
    empty_slots = Semaphore(name="EspaciosVacios", initial_value=buffer_size, scheduler=scheduler, logger=logger)
    full_slots = Semaphore(name="EspaciosLlenos", initial_value=0, scheduler=scheduler, logger=logger)

    produced_count = 0
    consumed_count = 0
    step_guard = 0

    while consumed_count < items and step_guard < 50:
        step_guard += 1
        # Turno del Productor
        if produced_count < items and prod.state.value != "ESPERANDO":
            if empty_slots.wait(prod.pid):
                if mutex.lock(prod.pid):
                    produced_count += 1
                    item_data = f"Paquete-{produced_count}"
                    channel.send(sender_pid=prod.pid, payload=item_data, receiver_pid=cons.pid)
                    mutex.unlock(prod.pid)
                    full_slots.signal()

        # Turno del Consumidor
        if consumed_count < items and cons.state.value != "ESPERANDO":
            if full_slots.wait(cons.pid):
                if mutex.lock(cons.pid):
                    msg = channel.receive(receiver_pid=cons.pid)
                    if msg:
                        consumed_count += 1
                    mutex.unlock(cons.pid)
                    empty_slots.signal()

        scheduler.step()

    # Finalizar ambos procesos al completar la demostración
    if prod.state.value != "TERMINADO":
        scheduler.terminate_process(prod.pid)
    if cons.state.value != "TERMINADO":
        scheduler.terminate_process(cons.pid)

    print(f"--- DEMO FINALIZADA: Producidos={produced_count}, Consumidos={consumed_count} ---\n")