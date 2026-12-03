"""Capa de transporte TCP compartida por server.py y client.py.

Protocolo: mensajes JSON UTF-8, uno por línea (delimitados por '\n').
Los hilos de lectura son daemon y depositan eventos en una cola segura.
Este módulo no depende de pygame ni de las reglas del juego.
"""

from __future__ import annotations

import json
import queue
import socket
import threading
from typing import Any

Message = dict[str, Any]


def _encode(msg: Message) -> bytes:
    return (json.dumps(msg, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")


def _decode(line: bytes) -> Message | None:
    try:
        data = json.loads(line.decode("utf-8"))
        return data if isinstance(data, dict) else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None


class Peer:
    """Socket TCP conectado, con lectura en hilo daemon y cola de mensajes."""

    def __init__(self, sock: socket.socket, inbox: queue.SimpleQueue[Message]):
        self.sock = sock
        self.inbox = inbox
        self._lock = threading.Lock()
        self._closed = threading.Event()
        try:
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass
        self.sock.settimeout(0.5)
        threading.Thread(target=self._read_loop, daemon=True).start()

    @property
    def alive(self) -> bool:
        return not self._closed.is_set()

    def send(self, msg: Message) -> bool:
        if self._closed.is_set():
            return False
        try:
            data = _encode(msg)
            with self._lock:
                self.sock.sendall(data)
            return True
        except OSError:
            self.close(notify=True)
            return False

    def _read_loop(self) -> None:
        buf = b""
        while not self._closed.is_set():
            try:
                chunk = self.sock.recv(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            if not chunk:
                break
            buf += chunk
            if len(buf) > 256 * 1024:
                break
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                if not line.strip():
                    continue
                msg = _decode(line)
                if msg is not None:
                    self.inbox.put(msg)
        self.close(notify=True)

    def close(self, notify: bool = False) -> None:
        if self._closed.is_set():
            return
        self._closed.set()
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass
        if notify:
            self.inbox.put({"type": "_disconnected"})
