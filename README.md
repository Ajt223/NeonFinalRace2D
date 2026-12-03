# NEON RACE

Versión compacta y fácil de explicar del juego **NEON RACE** en Python con `pygame`.

## Estructura del proyecto

```
ProyectoJuego/
├── Juego.py        # bucle principal: ventana, reloj (dt acotado), eventos, red, update y draw
├── game_logic.py   # lógica/simulación: estado, reglas, puntuación, colisiones, temporizadores, autoridad multijugador
├── server.py       # servidor TCP de la partida (host / J1)
├── client.py       # cliente TCP de la partida (J2)
├── render.py       # renderizado: lee el estado y dibuja, no modifica la lógica
├── net.py          # transporte TCP compartido: JSON por líneas, hilos daemon y cola segura
├── LICENSE
├── README.md
└── requirements.txt
```

Los cuatro módulos obligatorios del esquema son `Juego.py`, `game_logic.py`, `server.py` y `client.py`. `render.py` y `net.py` son módulos adicionales de apoyo.

## Reglas principales

### 1 jugador (local)
- Carrera cenital por 2 carriles esquivando obstáculos que descienden.
- Puntuación continua: **1000 puntos por cada minuto** transcurrido.
- **Velocidad sin tope:** la velocidad base aumenta de forma indefinida con el tiempo de partida (no hay máximo).
- Ítems con duración limitada: **Velocidad/Turbo (T)** y **Escudo/invulnerabilidad (S)**.
  - Turbo: **+800 puntos** al recogerlo.
  - Escudo/invulnerabilidad: **+500 puntos** al recogerlo.
- Los ítems aparecen con mayor frecuencia: cada **1.8 a 3.5 segundos**.
- Al chocar sin escudo termina la partida. El récord de la sesión se conserva al reiniciar o volver al menú.

**Controles (1 jugador):** `←/→` o `A/D` mover, `P` o `ESC` pausar, `Q` volver al menú desde pausa, `ENTER/R` reiniciar al terminar.

### Multijugador LAN (2 jugadores, host autoritativo)
- Pista de 4 carriles, ronda de 120 segundos.
- **Velocidad sin tope:** igual que en local, la velocidad aumenta indefinidamente durante la ronda.
- Solo existen dos ítems (**Velocidad** y **Escudo**); en multijugador **no hay ítem de eliminación de obstáculos**.
  - Velocidad: **+800 puntos**.
  - Escudo/invulnerabilidad: **+500 puntos**.
- El **host (J1)** simula la partida (coches, obstáculos, ítems, colisiones, puntuación) y envía periódicamente el estado al cliente.
- El **cliente (J2)** envía movimientos (`←/→`) y dibuja el estado recibido.
- Cada impacto sin escudo resta **600 puntos** al jugador que choca (con un breve tiempo de gracia para evitar restas repetidas). La partida no termina por chocar.
- **Emojis en partida:** teclas `1-4` (`😄 🔥 😎 💀`) envían una reacción por la misma conexión TCP (JSON). Se muestra brevemente sobre el jugador con cooldown para evitar spam. `Q`/`ESC` salir de la partida.

**Controles de lobby:** `TAB/↑/↓` cambiar campo, escribir IP/puerto, `H` crear partida (host), `J` unirse, `ESC` volver.

## Ejecución en Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pygame
python Juego.py
```

## Ejecución en Windows

### Opción rápida (recomendada): doble clic en `INICIAR_WINDOWS.bat`

Incluido en el ZIP `NeonRace2D-Windows.zip`. El lanzador:
1. Comprueba que Python esté instalado.
2. Crea un entorno virtual `.venv` si no existe.
3. Instala `pygame` desde `requirements.txt`.
4. Abre el juego.

> Requisito: **Python 3.10+** instalado desde https://www.python.org/downloads/ con la opción **"Add Python to PATH"** marcada.

### Opción manual

1. Abre PowerShell o CMD en la carpeta del juego.
2. Crea y activa el entorno virtual:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. Instala pygame:

   ```powershell
   pip install -r requirements.txt
   ```

4. Ejecuta el juego:

   ```powershell
   python Juego.py
   ```

### Notas para LAN en Windows (Firewall)

- El host y el cliente deben estar en la misma red local.
- En el equipo **host**, Windows puede mostrar un aviso del Firewall al abrir el puerto: permite el acceso en **redes privadas**. Si no aparece o hay bloqueo, crea una regla de entrada para `python.exe` o para el puerto TCP elegido (por defecto el que indiques en el lobby, ej. `5000`) en **Firewall de Windows Defender con seguridad avanzada**.
- El cliente debe introducir la IP local del host (ej. `192.168.x.x`) y el mismo puerto.

## Compatibilidad

- Rutas manejadas sin asumir separadores de Unix; si se agregan archivos externos, usar `pathlib.Path` y `encoding="utf-8"`.
- Sin comandos de shell específicos de plataforma ni llamadas exclusivas de Linux.
