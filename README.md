# NEON RACE

Juego arcade 2D de carreras cenitales en Python con `pygame-ce`, que incluye modo local para 1 jugador y modo multijugador en red local (LAN) para 2 jugadores mediante sockets TCP.

Repositorio oficial: https://github.com/MikeMFDOOM/neon-race.git

---

## Inicio rápido

Puedes ejecutar **NEON RACE** directamente con doble clic usando el lanzador de tu sistema operativo:

- **Windows:** haz doble clic en `INICIAR_WINDOWS.bat`
- **Linux:** haz doble clic en `NEON_RACE.desktop` (o ejecuta `bash INICIAR_LINUX.sh` desde la terminal)
- **macOS:** haz doble clic en `INICIAR_MAC.command`

Todos los lanzadores realizan la configuración de forma automática: crean el entorno virtual `.venv`, instalan `pygame-ce` (desde `requirements.txt`), inician el juego y, si no tienes Python instalado, te ofrecen instalarlo automáticamente.

> **Nota sobre descargas en `.zip`:**
> - En **Windows**, si aparece la alerta de SmartScreen al abrir `INICIAR_WINDOWS.bat`, haz clic en **"Más información"** -> **"Ejecutar de todas formas"**.
> - En **Linux**, la primera vez haz **clic derecho** sobre `NEON_RACE.desktop` -> **"Permitir lanzar"** (luego se abrirá siempre con doble clic). Si prefieres usar `INICIAR_LINUX.sh` y se abre como texto, ejecútalo con `bash INICIAR_LINUX.sh`.
> - En **macOS**, la primera vez haz **clic derecho** sobre `INICIAR_MAC.command` -> **"Abrir"**.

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
├── INICIAR_LINUX.sh     # Lanzador automático para Linux (entorno virtual + dependencias + ejecución)
├── NEON_RACE.desktop    # Acceso directo de escritorio para iniciar con doble clic en Linux
├── INICIAR_MAC.command  # Lanzador automático para macOS (entorno virtual + dependencias + ejecución)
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

## Resumen general de los archivos

| Archivo | Qué hace | Qué cambió desde la Fase 3 |
| :--- | :--- | :--- |
| `Juego.py` | Es el punto de entrada: abre la ventana del juego, lee el teclado, revisa si llegaron mensajes de red y mantiene todo corriendo fluido a 60 cuadros por segundo. | Pasó de ser un bucle simple de lógica básica a controlar la ventana gráfica completa en `pygame-ce` y coordinar eventos y red. |
| `game_logic.py` | Contiene todas las reglas del juego: movimiento de los coches, obstáculos, ítems, puntajes, choques, tiempo de partida, ganador/empate y sincronización en multijugador. | Se amplió por completo con estados de pantalla (menú, lobby, pausa, fin), ítems de turbo/escudo, velocidad sin tope y reglas para 2 jugadores en LAN. |
| `render.py` | Se encarga únicamente de dibujar en pantalla: la carretera, los coches, los obstáculos, los puntajes, los menús y los emojis, sin tocar la lógica. | **Archivo nuevo:** en la Fase 3 no existía; ahora separa toda la parte visual del resto del código. |
| `net.py` | Funciona como el cartero de la red: convierte los mensajes del juego en texto JSON y los envía o recibe en segundo plano sin congelar la ventana. | **Archivo nuevo:** en la Fase 3 no existía; permite que `server.py` y `client.py` compartan la misma forma de comunicarse por TCP. |
| `server.py` | Hace el papel del anfitrión (Jugador 1): abre un puerto en la red y espera a que el Jugador 2 se conecte para iniciar la partida. | En la Fase 3 era solo un comentario explicando lo que haría; ahora crea el socket real del servidor y atiende al cliente. |
| `client.py` | Hace el papel del invitado (Jugador 2): busca la IP y el puerto del anfitrión y mantiene abierta la conexión durante la carrera. | En la Fase 3 era solo un comentario; ahora conecta al Jugador 2 con el anfitrión por TCP sin bloquear el juego. |
| `INICIAR_WINDOWS.bat` | Lanzador automático para Windows que prepara Python, instala dependencias si faltan y abre el juego con doble clic. | Se mantiene para facilitar la ejecución directa en Windows sin usar comandos manuales. |

---

## Cambios desde la Fase 3

En la **Fase 3**, el proyecto tenía únicamente la estructura básica del juego con bucles y condicionales, `server.py` y `client.py` eran solo comentarios de referencia, y `render.py` junto con `net.py` todavía no existían. Desde esa versión se evolucionó a un juego completo:

- **De lógica básica a juego visual completo:** se creó `render.py` para dibujar todo en `pygame-ce` y se conectó con `Juego.py` para tener menús, lobby LAN, pausa, pantalla de fin de partida, ítems y emojis.
- **Multijugador real en red local:** se creó `net.py` y se implementaron `server.py` y `client.py` con sockets TCP reales para que dos computadoras puedan jugar juntas sin que la pantalla se trabe.
- **Un solo dueño de las reglas (`game_logic.py`):** toda la simulación y validación sigue viviendo en `game_logic.py`; el anfitrión calcula la carrera y el cliente envía sus movimientos y muestra lo que recibe.

---

## Enlace al video
-Video Fase 4 Proyecto Integrador

https://drive.google.com/file/d/110N0KMfIK3klAJqz0FxI2TaNR1wep8aI/view?usp=sharing

-Video Fase 5 Proyecto Integrador

https://drive.google.com/file/d/1A2tD3oxemlz5HsnOgh_VuubfTqI0nTfe/view?usp=sharing

---

## Autores
-Michael Cadena
-Agustín Jara
-David Jácome 

---

## Uso de IA

-Open Code: Open Code ayudo a depurar partes incorrectas del codígo y facilito el renderizado 

-Gemini: Gemini ayudo con el apartado multijugador, especialmente en problemas que referían a los sockets

---

## Compatibilidad

- Rutas manejadas sin asumir separadores de Unix; si se agregan archivos externos, usar `pathlib.Path` y `encoding="utf-8"`.
- Sin comandos de shell específicos de plataforma ni llamadas exclusivas de Linux.

