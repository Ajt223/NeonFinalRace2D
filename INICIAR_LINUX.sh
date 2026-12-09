#!/usr/bin/env bash
set -e

cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
    echo ""
    echo "No se encontro Python 3 en el sistema."
    if command -v apt >/dev/null 2>&1; then
        PKG_MGR="apt"
    elif command -v dnf >/dev/null 2>&1; then
        PKG_MGR="dnf"
    elif command -v pacman >/dev/null 2>&1; then
        PKG_MGR="pacman"
    else
        PKG_MGR=""
    fi

    if [ -z "$PKG_MGR" ]; then
        echo "No se pudo detectar un gestor de paquetes compatible (apt, dnf o pacman)."
        echo "Instala Python 3 manualmente (incluyendo venv y pip) y vuelve a ejecutar este script."
        echo ""
        read -r -p "Presiona Enter para salir..."
        exit 1
    fi

    read -r -p "¿Deseas instalar Python 3 automaticamente usando $PKG_MGR? (s/n): " RESP
    case "$RESP" in
        s|S|si|SI|Si)
            echo "Instalando Python 3 con $PKG_MGR..."
            if [ "$PKG_MGR" = "apt" ]; then
                sudo apt update && sudo apt install -y python3 python3-venv python3-pip
            elif [ "$PKG_MGR" = "dnf" ]; then
                sudo dnf install -y python3
            elif [ "$PKG_MGR" = "pacman" ]; then
                sudo pacman -Sy --noconfirm python
            fi
            ;;
        *)
            echo ""
            echo "Instalacion cancelada. Instala Python 3 manualmente y vuelve a ejecutar INICIAR_LINUX.sh."
            echo ""
            read -r -p "Presiona Enter para salir..."
            exit 1
            ;;
    esac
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
