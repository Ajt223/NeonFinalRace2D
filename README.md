# NEON RACE

Juego arcade 2D de carreras cenitales en Python con `pygame-ce`, que incluye modo local para 1 jugador y modo multijugador en red local (LAN) para 2 jugadores mediante sockets TCP.

Repositorio oficial: https://github.com/MikeMFDOOM/neon-race.git

---

## Estructura del proyecto

```text
neon-race/
├── Juego.py             # Bucle principal: ventana, reloj (dt acotado), eventos, red, update y draw
├── game_logic.py        # Lógica y simulación: estados, reglas, puntuación, colisiones y autoridad LAN
├── server.py            # Servidor TCP de la partida (host / J1)
├── client.py            # Cliente TCP de la partida (J2)
├── render.py            # Renderizado: lee el estado y dibuja en pantalla, sin modificar la lógica
├── net.py               # Transporte TCP compartido: mensajes JSON por líneas, hilos daemon y cola segura
├── INICIAR_WINDOWS.bat  # Lanzador automático para Windows (entorno virtual + dependencias + ejecución)
├── requirements.txt     # Dependencias del proyecto (pygame-ce>=2.5.8)
├── LICENSE
└── README.md
```

Los cuatro módulos base del esquema son `Juego.py`, `game_logic.py`, `server.py` y `client.py`. `render.py` y `net.py` actúan como módulos de apoyo para mantener desacoplados el renderizado y la capa de transporte TCP.

---

## Cómo ejecutarlo

### 1. Clonar el repositorio

```bash
git clone https://github.com/MikeMFDOOM/neon-race.git
cd neon-race
```

### 2. Ejecución en Windows

> Requisito: **Python 3.10+** instalado desde https://www.python.org/downloads/ con la opción **"Add Python to PATH"** marcada.

#### Opción rápida (recomendada): doble clic en `INICIAR_WINDOWS.bat`
El lanzador realiza automáticamente todo el proceso:
1. Comprueba que Python esté instalado.
2. Crea el entorno virtual `.venv` si no existe.
3. Instala `pygame-ce` desde `requirements.txt`.
4. Inicia `Juego.py`.

#### Opción manual (PowerShell o CMD)
```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python Juego.py
```

### 3. Ejecución en Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python Juego.py
```

### Notas para multijugador LAN (Firewall en Windows)
- El host (J1) y el cliente (J2) deben estar en la misma red local.
- En el equipo **host**, Windows puede mostrar un aviso del Firewall al abrir el puerto: permite el acceso en **redes privadas**. Si no aparece o se bloquea la conexión, crea una regla de entrada para `python.exe` o para el puerto TCP elegido (por defecto `5000`) en **Firewall de Windows Defender con seguridad avanzada**.
- El cliente debe introducir la IP local del host (por ejemplo, `192.168.x.x`) y el mismo puerto.

---

## Reglas principales y controles

### 1 jugador (local)
- Carrera cenital por 2 carriles esquivando obstáculos que descienden.
- Puntuación continua: **1000 puntos por cada minuto** transcurrido.
- **Velocidad sin tope:** la velocidad base aumenta de forma indefinida con el tiempo de partida.
- Ítems temporales: **Turbo (`T`)** (**+800 puntos**) y **Escudo/invulnerabilidad (`S`)** (**+500 puntos**), generados cada **1.8 a 3.5 segundos**.
- Al chocar sin escudo termina la partida. El récord de la sesión se conserva al reiniciar o volver al menú.

**Controles (1 jugador):** `←/→` o `A/D` mover, `P` o `ESC` pausar, `M/Q` volver al menú desde pausa, `ENTER/R/ESPACIO` reiniciar al terminar.

### Multijugador LAN (2 jugadores, host autoritativo)
- Pista de 4 carriles y ronda cronometrada de **120 segundos**.
- **Velocidad sin tope:** igual que en local, aumenta indefinidamente durante la ronda.
- Ítems disponibles: **Turbo (`T`)** (**+800 puntos**) y **Escudo (`S`)** (**+500 puntos**).
- El **host (J1)** simula toda la partida (coches, obstáculos, ítems, colisiones y puntajes) y envía periódicamente el estado al cliente (20 Hz).
- El **cliente (J2)** envía sus movimientos (`←/→`) y dibuja el estado recibido del host.
- Cada impacto sin escudo resta **600 puntos** al jugador que choca (con 1 s de tiempo de gracia). La partida no termina por chocar; al finalizar los 120 s gana quien tenga mayor puntaje (o empate).
- **Emojis en partida:** teclas `1-4` (`😄 🔥 😎 💀`) envían una reacción por la misma conexión TCP (con cooldown de `1.5` s). `Q`/`ESC` para salir de la partida.

**Controles de lobby:** `TAB/↑/↓` cambiar campo, escribir IP/puerto, `H` crear partida (host), `J` unirse como cliente, `ESC` volver.

---

## Tabla de funciones principales

| Función | Archivo | Recibe | Devuelve |
| :--- | :--- | :--- | :--- |
| `main()` | `Juego.py` | Nada | `int` (`0` al cerrar la aplicación) |
| `handle_key(game, event)` | `Juego.py` | `game: Game`, `event: pygame.event.Event` | `"quit"` si se cierra desde el menú, o `None` |
| `road_geom(lanes)` | `game_logic.py` | `lanes: int` (`2` o `4`) | `tuple[int, float, list[float]]` (`left`, ancho de carril y centros) |
| `rects_hit(ax, ay, aw, ah, bx, by, bw, bh)` | `game_logic.py` | Coordenadas y dimensiones de dos rectángulos (`float`) | `bool` (`True` si colisionan) |
| `Player.move(d)` | `game_logic.py` | `d: int` (`-1` izquierda, `1` derecha) | `None` (actualiza `target_lane` dentro de los límites) |
| `Player.update(dt)` | `game_logic.py` | `dt: float` | `None` (interpola posición y descuenta temporizadores) |
| `Game.action_up()` / `action_down()` / `action_confirm()` | `game_logic.py` | Nada | `None` (navegación y confirmación en menú/lobby/fin) |
| `Game.action_back()` | `game_logic.py` | Nada | `"quit"` desde el menú o `None` en el resto de estados |
| `Game.action_quit_match()` | `game_logic.py` | Nada | `None` (envía `"leave"` en multijugador y vuelve al menú) |
| `Game.action_pause_toggle()` | `game_logic.py` | Nada | `None` (alterna pausa en modo 1 jugador) |
| `Game.action_left()` / `action_right()` | `game_logic.py` | Nada | `None` (mueve al jugador local y envía `"input"` si es cliente) |
| `Game.action_emoji(idx)` | `game_logic.py` | `idx: int` (`0` a `3`) | `None` (muestra emoji y lo envía por red si es cliente) |
| `Game.lobby_char(ch)` / `lobby_backspace()` / `lobby_toggle_field()` | `game_logic.py` | `ch: str` en `lobby_char`; nada en los demás | `None` (edita IP/puerto en el lobby) |
| `Game.lobby_host()` / `lobby_join()` | `game_logic.py` | Nada (usa `lobby_ip` y `lobby_port`) | `None` (inicia `Server` o conecta `Client`) |
| `Game.start_single()` / `start_multi_host()` / `start_multi_client()` | `game_logic.py` | Nada | `None` (inicializa mundo y jugadores según el modo) |
| `Game.end_single()` | `game_logic.py` | Nada | `None` (actualiza récord de sesión y pasa a `GAME_OVER`) |
| `Game.end_multi(reason)` | `game_logic.py` | `reason: str = ""` | `None` (calcula ganador/empate o motivo de fin) |
| `Game.return_menu()` / `close_net()` | `game_logic.py` | Nada | `None` (cierra sockets activos y vuelve al menú) |
| `Game.poll_network()` | `game_logic.py` | Nada | `list[dict]` (mensajes recibidos de `Server` o `Client`) |
| `Game.handle_network(messages)` | `game_logic.py` | `messages: list[dict]` | `None` (procesa conexión, `start`, `input`, `emoji`, `state`, `leave`, errores) |
| `Game.update(dt)` | `game_logic.py` | `dt: float` | `None` (avanza simulación local, host o interpolación del cliente) |
| `Game.send_snapshot()` | `game_logic.py` | Nada | `None` (serializa y envía el estado `"state"` al cliente) |
| `Game._apply_snapshot(msg)` | `game_logic.py` | `msg: dict` | `None` (sincroniza jugadores, obstáculos, ítems y emojis en el cliente) |
| `Server.start(port)` | `server.py` | `port: int = 0` | `None` (crea socket TCP, hace `bind`/`listen` y lanza `_accept_loop`) |
| `Server._accept_loop()` | `server.py` | Nada | `None` (acepta al cliente y crea `Peer` en hilo daemon) |
| `Server.poll()` | `server.py` | Nada | `list[Message]` (extrae mensajes pendientes de `inbox`) |
| `Server.send(msg)` | `server.py` | `msg: Message` (`dict[str, Any]`) | `bool` (`True` si el envío tuvo éxito) |
| `Server.close()` | `server.py` | Nada | `None` (cierra socket escuchador y `Peer`) |
| `Client.connect(host, port, timeout)` | `client.py` | `host: str`, `port: int`, `timeout: float = 6.0` | `None` (conecta por TCP en hilo daemon y crea `Peer`) |
| `Client.poll()` | `client.py` | Nada | `list[Message]` (extrae mensajes pendientes de `inbox`) |
| `Client.send(msg)` | `client.py` | `msg: Message` (`dict[str, Any]`) | `bool` (`True` si el envío tuvo éxito) |
| `Client.close()` | `client.py` | Nada | `None` (cierra la conexión del cliente) |
| `_encode(msg)` | `net.py` | `msg: Message` (`dict[str, Any]`) | `bytes` (JSON UTF-8 terminado en `\n`) |
| `_decode(line)` | `net.py` | `line: bytes` | `Message` o `None` (diccionario decodificado o `None` si es inválido) |
| `Peer.send(msg)` | `net.py` | `msg: Message` | `bool` (envía bytes por el socket con `sendall`) |
| `Peer._read_loop()` | `net.py` | Nada | `None` (lee `recv(4096)` en hilo daemon y llena `inbox`) |
| `Peer.close(notify)` | `net.py` | `notify: bool = False` | `None` (cierra el socket y opcionalmente notifica `"_disconnected"`) |
| `Renderer.draw(game)` | `render.py` | `game: Game` | `None` (dibuja el estado actual en `screen` sin alterar la lógica) |

---

## Cambios desde la Fase 3

En la **Fase 3**, el proyecto contaba únicamente con una estructura simple de lógica basada en bucles y condicionales; `server.py` y `client.py` contenían solo comentarios describiendo su propósito futuro, y `net.py` junto con `render.py` todavía no existían. A partir de esa base se implementaron los siguientes cambios:

1. **Creación de `render.py` (módulo nuevo):**
   - Se separó todo el dibujado visual de `Juego.py` y `game_logic.py` hacia la clase `Renderer`.
   - Implementa el renderizado completo de menús, lobby LAN, pantallas de espera/conexión, pista con desplazamiento (`scroll`), vehículos, obstáculos, ítems, HUD, pausa, fin de partida y burbujas de emojis.

2. **Evolución de `Juego.py` a aplicación gráfica completa:**
   - Se reemplazó el flujo básico por un bucle principal a 60 FPS en `pygame-ce` con delta de tiempo acotado (`MAX_DT`), manejo de eventos por estado (`handle_key`), lectura no bloqueante de mensajes de red (`poll_network`/`handle_network`) y cierre limpio de sockets al salir.

3. **Ampliación y modularización de `game_logic.py`:**
   - Se estructuraron los estados del juego con el `Enum` `State` y las entidades con `@dataclass` (`Player`, `Obstacle`, `Item`) dentro de la clase `Game`.
   - **Modo 1 jugador:** pista de 2 carriles, velocidad sin límite, puntuación continua, ítems de Turbo y Escudo, detección de colisiones y récord de sesión.
   - **Modo multijugador LAN:** pista de 4 carriles, ronda de 120 segundos, penalización de puntos por choque con tiempo de gracia, sistema de emojis con cooldown y determinación automática de ganador o empate (`end_multi`).

4. **Creación de `net.py` (módulo nuevo de transporte TCP):**
   - Se implementó `Peer` para compartir la lógica de sockets TCP entre servidor y cliente.
   - Usa protocolo de mensajes JSON UTF-8 delimitados por `\n`, `TCP_NODELAY` para reducir latencia, lectura continua en hilo daemon (`_read_loop`) y cola segura entre hilos (`queue.SimpleQueue`) para evitar que la interfaz gráfica se congele.

5. **Implementación completa de `server.py` y `client.py` (antes solo comentarios):**
   - **`server.py`:** implementa `Server` para abrir el puerto (`bind` + `listen`), aceptar al Jugador 2 en segundo plano (`_accept_loop`) y exponer `poll`, `send` y `close`.
   - **`client.py`:** implementa `Client` para conectarse de forma asíncrona al host (`connect`) y exponer la misma interfaz `poll`, `send` y `close`.
   - **Arquitectura autoritativa:** `game_logic.py` coordina ambos roles sin duplicar reglas; el cliente envía eventos (`input`, `emoji`, `leave`) y el host simula la partida enviando snapshots de estado (`send_snapshot`) a 20 Hz.

---

## Compatibilidad

- Rutas manejadas sin asumir separadores de Unix; si se agregan archivos externos, usar `pathlib.Path` y `encoding="utf-8"`.
- Sin comandos de shell específicos de plataforma ni llamadas exclusivas de Linux.
