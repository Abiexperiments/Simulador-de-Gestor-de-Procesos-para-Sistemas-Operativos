#Simulador de Gestor de Procesos en Python

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![StdLib](https://img.shields.io/badge/Dependencias-100%25%20Biblioteca%20Est%C3%A1ndar-brightgreen)
![Architecture](https://img.shields.io/badge/Arquitectura-Modular%20(Core%20%7C%20IPC%20%7C%20UI)-orange)

Simulador modular de un sistema operativo desarrollado en Python que emula el ciclo de vida completo de los procesos (PCB), la asignación controlada de recursos físicos (CPU y memoria RAM), cuatro algoritmos clásicos de planificación, comunicación y sincronización entre procesos (IPC) y auditoría de eventos en tiempo real mediante CLI.

---

## Información del Curso

| Campo | Detalle |
| :--- | :--- |
| **Materia** | Sistemas Operativos |
| **Institución** | [Nombre de tu Universidad / Instituto] |
| **Semestre** | Semestre 2026-3 |
| **Profesor** | [Nombre completo del profesor] |

### Integrantes del Equipo
* **[Nombre completo Integrante 1]** — Núcleo y gestión del ciclo de vida (`PCB`)
* **[Nombre completo Integrante 2]** — Algoritmos de planificación (`Scheduler`)
* **[Nombre completo Integrante 3]** — Gestión de recursos y sincronización (`IPC` / `Semaphore`)
* **[Nombre completo Integrante 4]** — Interfaz CLI, bitácora de eventos y pruebas (`unittest`)

---

##  Funcionalidades Implementadas

* **Gestión del Ciclo de Vida (`PCB`):** Creación, suspensión, reanudación y terminación de procesos con PID único, prioridad, ráfaga restante, recursos asignados y estados (`LISTO`, `EJECUTANDO`, `ESPERANDO`, `SUSPENDIDO`, `TERMINADO`).
* **Asignación y Control de Recursos:** Administración de cuotas limitadas de CPU y RAM con validación previa al despacho, detección de conflictos temporales/estructurales y liberación normal o abrupta.
* **Planificación de CPU:** Selección configurable al inicio entre **FCFS**, **SJF**, **Round Robin** (con *quantum* ajustable) y **Prioridades** (apropiativo).
* **Comunicación y Sincronización (`IPC`):** Canal FIFO acotado de paso de mensajes (`MessageChannel`), semáforos contadores (`Semaphore`) y exclusión mutua (`Mutex`), integrados en una demostración funcional del problema **Productor-Consumidor**.
* **Terminación y Bitácora (`EventLogger`):** Clasificación explícita de causas de finalización (`NORMAL`, `USUARIO`, `ERROR`, `INTERBLOQUEO`) y registro cronológico con precisión de milisegundos.

---

##  Arquitectura y Estructura del Proyecto

El sistema está dividido en tres capas desacopladas (`core`, `ipc`, `ui`) dentro de `src/`:

```text
simulador-gestor-procesos/
├── .gitignore
├── README.md                    # Documentación del repositorio
├── main.py                      # Punto de entrada principal
├── src/
│   ├── __init__.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── process.py           # PCB, ProcessState y TerminationCause
│   │   ├── resource.py          # Control de CPU/RAM, conflictos y liberación
│   │   └── scheduler.py         # Planificadores FCFS, SJF, Round Robin y Prioridad
│   ├── ipc/
│   │   ├── __init__.py
│   │   ├── channel.py           # Cola FIFO acotada de paso de mensajes
│   │   └── semaphore.py         # Semáforos contadores y Mutex
│   └── ui/
│       ├── __init__.py
│       ├── cli.py               # Menú interactivo de consola
│       └── logger.py            # Bitácora cronológica de eventos
├── examples/
│   ├── __init__.py
│   ├── productor_consumidor.py  # Caso de uso IPC + Semáforos
│   └── round_robin_demo.py      # Lote de procesos de prueba
├── tests/
│   ├── __init__.py
│   └── test_simulador.py        # Pruebas unitarias y de integración
├── docs/
│   └── entregable_final.pdf     # Reporte técnico del proyecto
└── capturas/
    └── ...                      # Evidencias de ejecución
