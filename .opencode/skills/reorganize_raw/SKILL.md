---
name: reorganize_raw
description: Reorganize raw 3D-print dumps from tmp/ (tmp/remote) into the archive layout under projects/processed/ — route FCStd/STL/G-code/exports into cad/, stl/, gcode/, exports/, generate project README.md, and optionally replace existing project folders. Use when importing or re-importing raw folders, cleaning up /tmp dumps, or syncing projects/processed/ with tmp/remote.
---

# reorganize_raw

Раскладывает «сырые» папки проектов (например, `tmp/remote/<исходная папка>`) в структуру архива `projects/processed/<project_name>/` по правилам `AGENTS.md`.

## Скрипт

`scripts/reorganize.py` — универсальная версия исходного скрипта:

- пути по умолчанию определяются от корня git-репозитория (`tmp/remote` → `projects`), поэтому скрипт работает из любого каталога;
- маршрутизация по расширениям:
  - `.FCStd` → `cad/`
  - `.stl` → `stl/`
  - `.gcode` → `gcode/`
  - `.step`, `.stp`, `.3mf`, `.pdf`, `.dxf` → `exports/`
- временные файлы (`.FCBak`, `.FCStd1`, `.tmp`, `.bak`) и неизвестные расширения пропускаются и выводятся в отчёте;
- результаты складываются в `<dst>/processed/<project_name>/`, а `projects/downloaded/` не затрагивается;
- соответствие имён берётся из `scripts/mapping.json`; если исходной папки там нет, используется имя проекта из существующего `projects/processed/*/README.md` (строка «исходная папка `...`»), иначе — транслитерация с приведением к `snake_case`;
- для каждого проекта создаются `cad/`, `exports/`, `stl/`, `gcode/`, `.gitkeep` в пустых `cad/` и `exports/`, а также `README.md` по шаблону;
- `--replace` удаляет существующий каталог проекта перед заполнением (полная замена содержимого проекта данными из источника).

## Запуск

```bash
# из корня репозитория (defaults: tmp/remote -> projects/processed)
python3 .opencode/skills/reorganize_raw/scripts/reorganize.py --dry-run
python3 .opencode/skills/reorganize_raw/scripts/reorganize.py
python3 .opencode/skills/reorganize_raw/scripts/reorganize.py --replace

# произвольные пути и своя карта имён
python3 .opencode/skills/reorganize_raw/scripts/reorganize.py \
  --src /path/to/raw --dst /path/to/projects --map my-mapping.json
```

Полезные флаги:

| Флаг | Назначение |
|---|---|
| `--src DIR` | каталог с сырыми папками проектов (по умолчанию `<repo>/tmp/remote`) |
| `--dst DIR` | корень проектов, результат в `<dst>/processed/` (по умолчанию `<repo>/projects`) |
| `--map FILE` | дополнительный JSON `{исходная_папка: имя_проекта}`, перекрывает `mapping.json` |
| `--replace` | удалить существующие папки затрагиваемых проектов и заполнить заново |
| `--dry-run` | только показать действия, ничего не менять |

## Порядок действий агента

1. Проверить `git status`: `--replace` удаляет каталоги проектов без возможности восстановить незакоммиченные изменения.
2. Выполнить `--dry-run` и проверить список пропущенных файлов и сопоставление имён.
3. При необходимости добавить соответствия в `scripts/mapping.json` (или передать `--map`).
4. Запустить скрипт (с `--replace`, если нужно полностью заменить проекты содержимым из `tmp/`).
5. Проверить `git status` / `git diff`: CAD-исходники и README меняются в git, STL/G-code остаются локально (игнорируются `.gitignore`).
6. Не коммитить `tmp/`, бинарники в обход Git LFS и не трогать `projects/downloaded/`.
