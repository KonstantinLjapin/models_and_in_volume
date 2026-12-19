#!/usr/bin/env bash
# sync-gcode.sh — копирование G-code на хост принтера (Klipper/Moonraker).
# Использование: ./scripts/sync-gcode.sh <path/to/file.gcode> <printer_name>
# TODO: реализовать передачу в virtual_sdcard-папку хоста.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "Usage: $0 <gcode_file> <printer_name>" >&2
  exit 1
fi

GCODE_FILE="$1"
PRINTER="$2"

echo "TODO: sync '${GCODE_FILE}' to printer '${PRINTER}'" >&2
exit 1
