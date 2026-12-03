"""Servidor TCP de la partida (host autoritativo).

Escucha en un puerto local y acepta a un único cliente (J2).
Usa sockets TCP (SOCK_STREAM) a través de la capa compartida de net.py.
"""

from __future__ import annotations

import queue
import socket
import threading

from net import Message, Peer


class Server:
    """Servidor TCP para una partida (1 cliente)."""

    def __init__(self):
        self.inbox: queue.SimpleQueue[Message] = queue.SimpleQueue()
        self._listener: socket.socket | None = None
        self.peer: Peer | None = None
        self._closed = threading.Event()
        self.port = 0

    def start(self, port: int = 0) -> None:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("0.0.0.0", port))
        s.listen(1)
        s.settimeout(0.5)
        self.port = int(s.getsockname()[1])
        self._listener = s
        threading.Thread(target=self._accept_loop, daemon=True).start()

    def _accept_loop(self) -> None:
        while not self._closed.is_set():
            try:
                conn, _ = self._listener.accept()  # type: ignore[union-attr]
            except socket.timeout:
                continue
            except OSError:
                break
            try:
                self._listener.close()  # type: ignore[union-attr]
            except OSError:
                pass
            self._listener = None
            if self._closed.is_set():
                conn.close()
                return
            self.peer = Peer(conn, self.inbox)
            self.inbox.put({"type": "_connected"})
            return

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
        if self._listener:
            try:
                self._listener.close()
            except OSError:
                pass
            self._listener = None
        if self.peer:
            self.peer.close()
            self.peer = None
