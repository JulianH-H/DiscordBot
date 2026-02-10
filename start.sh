#!/bin/bash

echo "========================================"
echo " Discord Combat Bot - Iniciando..."
echo "========================================"
echo ""

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 no está instalado"
    echo "Por favor instala Python 3.8 o superior"
    exit 1
fi

# Verificar si las dependencias están instaladas
if ! python3 -c "import discord" &> /dev/null; then
    echo "Instalando dependencias..."
    pip3 install -r requirements.txt
    echo ""
fi

# Ejecutar el bot
echo "Iniciando bot..."
echo ""
python3 main.py
