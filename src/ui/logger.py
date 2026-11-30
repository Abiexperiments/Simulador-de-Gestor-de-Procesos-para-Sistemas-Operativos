# Registro de eventos del SO
from datetime import datetime
from typing import List


class EventLogger:
    def __init__(self) -> None:
        self._logs: List[str] = []

    def log(self, category: str, message: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        entry = f"[{timestamp}] [{category.upper()}] {message}"
        self._logs.append(entry)

    def get_logs(self, last_n: int = 0) -> List[str]:
        if last_n > 0:
            return self._logs[-last_n:]
        return list(self._logs)

    def clear(self) -> None:
        self._logs.clear()