"""Cliente TCP de la partida (J2).

Se conecta al host y recibe los snapshots del estado por sockets TCP
(SOCK_STREAM) usando la capa compartida de net.py.
"""

from __future__ import annotations

import queue
import socket
import threading

from net import Message, Peer


class Client:
    """Cliente TCP que se conecta al anfitrión."""

    def __init__(self):
        self.inbox: queue.SimpleQueue[Message] = queue.SimpleQueue()
        self.peer: Peer | None = None
        self._closed = threading.Event()

    def connect(self, host: str, port: int, timeout: float = 6.0) -> None:
        def _run():
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                s.settimeout(timeout)
                s.connect((host, port))
            except (OSError, OverflowError) as e:
                s.close()
                if not self._closed.is_set():
                    self.inbox.put({"type": "_error", "message": f"No se pudo conectar: {e}"})
                return
            if self._closed.is_set():
                s.close()
                return
            self.peer = Peer(s, self.inbox)
            self.inbox.put({"type": "_connected"})

        threading.Thread(target=_run, daemon=True).start()

    def poll(self) -> list[Message]:
        msgs: list[Message] = []
        while True:
            try:
                msgs.append(self.inbox.get_nowait())
            except queue.Empty:
                return msgs

    def send(self, msg: Message) -> bool:
        return self.peer is not None and self.peer.send(msg)

    @property
    def connected(self) -> bool:
        return self.peer is not None and self.peer.alive

    def close(self) -> None:
        self._closed.set()
        if self.peer:
            self.peer.close()
            self.peer = None
