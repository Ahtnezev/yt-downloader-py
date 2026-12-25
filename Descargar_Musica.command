#!/bin/bash

cd "$(dirname "$0")" || exit 1

echo "================================"
echo "       MEDIA DOWNLOADER"
echo "================================"
echo ""

./.venv/bin/python main.py

echo ""
read -n 1 -s -r -p "Presiona cualquier tecla para cerrar..."
exit 0