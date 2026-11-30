from collections import deque
from dataclasses import dataclass
from typing import Any, Deque, Optional
from src.ui.logger import EventLogger


@dataclass
class Message:
    sender_pid: int
    receiver_pid: Optional[int]
    payload: Any


class MessageChannel:
    def __init__(self, name: str, capacity: int, logger: EventLogger) -> None:
        self.name = name
        self.capacity = capacity
        self.buffer: Deque[Message] = deque()
        self.logger = logger

    def send(self, sender_pid: int, payload: Any, receiver_pid: Optional[int] = None) -> bool:
        if len(self.buffer) >= self.capacity:
            self.logger.log("IPC", f"Canal '{self.name}' LLENO. PID {sender_pid} no pudo enviar '{payload}'.")
            return False
        msg = Message(sender_pid=sender_pid, receiver_pid=receiver_pid, payload=payload)
        self.buffer.append(msg)
        self.logger.log(
            "IPC",
            f"Canal '{self.name}': PID {sender_pid} envió '{payload}' (ocupación {len(self.buffer)}/{self.capacity}).",
        )
        return True

    def receive(self, receiver_pid: int) -> Optional[Message]:
        if not self.buffer:
            self.logger.log("IPC", f"Canal '{self.name}' VACÍO. PID {receiver_pid} sin mensajes.")
            return None
        msg = self.buffer.popleft()
        self.logger.log(
            "IPC",
            f"Canal '{self.name}': PID {receiver_pid} recibió '{msg.payload}' de PID {msg.sender_pid} "
            f"(ocupación {len(self.buffer)}/{self.capacity}).",
        )
        return msg

    def count(self) -> int:
        return len(self.buffer)