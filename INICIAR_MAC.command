#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
    echo ""
    echo "No se encontro Python 3 en el sistema."
    if command -v brew >/dev/null 2>&1; then
        read -r -p "¿Deseas instalar Python 3.12 automaticamente usando Homebrew (brew install python@3.12)? (s/n): " RESP
        case "$RESP" in
            s|S|si|SI|Si)
                echo "Instalando Python 3.12 con Homebrew..."
                brew install python@3.12
                BREW_PY_BIN="$(brew --prefix python@3.12 2>/dev/null)/libexec/bin"
                if [ -d "$BREW_PY_BIN" ]; then
                    export PATH="$BREW_PY_BIN:$PATH"
                fi
                ;;
            *)
                echo ""
                echo "Instalacion cancelada. Puedes instalar Python desde https://www.python.org/downloads/macos/"
                echo ""
                read -r -p "Presiona Enter para salir..."
                exit 1
                ;;
        esac
    else
        echo "No se encontro Homebrew. Abriendo la pagina oficial de descarga de Python para macOS..."
        open "https://www.python.org/downloads/macos/"
        echo "Instala Python desde la pagina que se abrio y vuelve a abrir INICIAR_MAC.command."
        echo ""
        read -r -p "Presiona Enter para salir..."
        exit 1
    fi
fi

if [ ! -f ".venv/bin/python" ]; then
    echo "Creando entorno virtual..."
    python3 -m venv .venv
fi

echo "Instalando/verificando dependencias..."
.venv/bin/python -m pip install --upgrade pip >/dev/null
.venv/bin/python -m pip install -r requirements.txt

echo ""
echo "Iniciando Neon Race 2D..."
.venv/bin/python Juego.py
