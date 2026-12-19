#!/usr/bin/env bash
# upload-octoprint.sh — загрузка G-code в OctoPrint 2.0+ через API.
# Использование: ./scripts/upload-octoprint.sh <path/to/file.gcode>
# Секреты только через окружение: OCTOPRINT_URL, OCTOPRINT_API_KEY.
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 <gcode_file>" >&2
  exit 1
fi

GCODE_FILE="$1"

: "${OCTOPRINT_URL:?OCTOPRINT_URL is not set}"
: "${OCTOPRINT_API_KEY:?OCTOPRINT_API_KEY is not set}"

echo "TODO: upload '${GCODE_FILE}' to ${OCTOPRINT_URL}" >&2
exit 1
