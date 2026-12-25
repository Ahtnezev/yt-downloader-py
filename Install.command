#!/bin/bash

cd "$(dirname "$0")" || exit 1

echo "================================"
echo "    INSTALADOR MEDIA DOWNLOADER YT"
echo "================================"
echo ""

echo "Creando entorno virtual..."
python3 -m venv .venv || {
    echo "Error al crear el entorno virtual."
    read -n 1 -s -r -p "Presiona una tecla para cerrar..."
    exit 1
}

echo "Instalando dependencias..."
./.venv/bin/python -m pip install --upgrade pip
./.venv/bin/python -m pip install -r requirements.txt || {
    echo "Error al instalar las dependencias."
    read -n 1 -s -r -p "Presiona una tecla para cerrar..."
    exit 1
}

chmod +x Iniciar.command

echo ""
echo "================================"
echo "    INSTALACIÓN COMPLETADA"
echo "================================"
echo ""
echo "Ya puedes abrir el archivo Descargar_Musica.command"

read -n 1 -s -r -p "Presiona cualquier tecla para cerrar..."
exit 0