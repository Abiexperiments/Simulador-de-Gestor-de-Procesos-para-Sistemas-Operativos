# Punto de entrada principal.
from src.ui.cli import SimulatorCLI


def main() -> None:
    cli = SimulatorCLI()
    cli.run()


if __name__ == "__main__":
    main()