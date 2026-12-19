# Workflow: CAD → печать

1. **CAD** — моделирование в FreeCAD, исходник кладётся в `projects/processed/<name>/cad/` (`<name>_v<major>.FCStd`).
2. **Export** — при необходимости STEP/DXF/PDF в `projects/processed/<name>/exports/`.
3. **STL** — экспорт меша в `projects/processed/<name>/stl/` по правилам именования (`<name>_v<major>_<material>_<layer>.stl`).
4. **Cura** — слайсинг с профилем из `slicer/cura/profiles/`, результат в `projects/processed/<name>/gcode/` (`..._<profile>.gcode`).
5. **Sync** — передача G-code на принтер по сети:
   - Klipper/Moonraker: `./scripts/sync-gcode.sh <gcode_file> <printer_name>`;
   - OctoPrint 2.0+: `./scripts/upload-octoprint.sh <gcode_file>`.

STL и G-code — производные артефакты: по умолчанию не коммитятся (см. `.gitignore`); эталонная печать фиксируется в Git LFS + тегом.
