---
name: reorganize_raw
description: Reorganize raw 3D-print dumps from tmp/ (mixed dumps like tmp/3d + tmp/flash4 or staged tmp/remote) into the archive layout under projects/processed/ — route FCStd/STL/G-code/exports into cad/, stl/, gcode/, exports/, generate project README.md, and optionally replace existing project folders. Use when importing or re-importing raw folders, cleaning up /tmp dumps, or syncing projects/processed/ with tmp/remote.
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
- `--replace` удаляет существующий каталог проекта перед заполнением (полная замена содержимого проекта данными из источника);
- скрипт обрабатывает только непосредственные подпапки `--src`; файлы, лежащие прямо в `--src`, игнорируются — для них создайте папку проекта в staging (или передайте `--src` на неё).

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

## Подготовка реального дампа из `tmp/`

Сырой дамп часто не соответствует формату «одна папка = проект». Встречающийся случай:

```
tmp/
├── 3d/
│   ├── box_for_crown/          # явная папка проекта
│   ├── plate_lamp_holder/
│   ├── spray_holdey/           # имя папки → mapping → spray_holder
│   ├── tube_drain_pod/
│   ├── cad_q/
│   ├── old/                    # смесь старых проектов + одиночные STL/G-code
│   ├── kitchencr* / scr_hold*  # файлы в корне 3d, относятся к своим проектам
│   └── settings/               # настройки принтера/слайсера, НЕ проект
├── flash4/
│   ├── old/                    # gcode старых проектов (многое — к существующим)
│   └── *.gcode                 # отдельные файлы
└── <файлы>.stl / *.3mf         # одиночные модели в корне tmp
```

Порядок подготовки:

1. **Не запускать `--src tmp` напрямую** — скрипт сделает проекты `3d` и `flash4` с вложенными путями. Собрать staging `tmp/remote/<project>/` (копированием, оригиналы в `tmp/` не трогать).
2. **Группировка файлов в `tmp/remote/<project>/`:**
   - явные подпапки → проект с соответствующим именем (`box_for_crown/` → `box_for_crown`);
   - файлы в корне группы распределяются по префиксу/имени к своему проекту (`kitchencr*` → `kitchencr`, `FBG5_scr_hold_*` → `scr_hold`, `FBG5_box_for_crown-*` → `box_for_crown`);
   - смешанный `old/` разбирается по семействам имён в отдельные проекты (`8bitdogampad`, `hand_part_holder`, `tamplate_gorshok`, `test_cub`, ...); одиночные STL/G-code без пары — отдельный проект по имени файла;
   - **файлы в корне `tmp/`** — новый проект по имени файла (`Tape Cutter.stl` → `tape_cutter`, `Factorio gear.3mf` → `factorio_gear`); связанные по смыслу файлы можно объединять в один проект;
   - **существующие проекты** (`projects/processed/<name>/README.md` уже перечисляет производные): не использовать `--replace` и не запускать по ним скрипт (он перезапишет README и не знает про CAD из дампа). Копировать только недостающие `stl/`/`gcode/` прямо в проект, CAD и README не трогать;
   - одинаковые по содержимому дубликаты (`Bierkiste-Batterien-AAA(1).3mf`, одинаковые gcode) пропускать; различающиеся файлы с одинаковым именем сохранять оба с суффиксом (`*_flash4.gcode`).
3. **Нормализация имён новых файлов:** пробелы → `_`, кириллица → транслит, сохраняя расширение (`.FCStd` — важно для LFS-паттернов). Примеры: `Caliper Holder 4mm Screw.stl` → `Caliper_Holder_4mm_Screw.stl`, `Безымянный.FCStd` → `tube_drain_pod_unnamed.FCStd`, `FBG5_куб.gcode` → `FBG5_kub.gcode`. Для существующих проектов имена оставлять как в README.
4. **Что оставить в `tmp/` и упомянуть в отчёте:** `*.FCBak`, `*.FCStd1`, `*.py`, `*.sys`, `*.bgcode`, неопознанные одиночные файлы (`1.gcode`), дубликаты. `settings/` — не проект: настройки принтера/слайсера переносятся в `printer-configs/<printer_name>/` с `README.md` (например, `3d/settings/` → `printer-configs/flying_bear_ghost_5/`: профиль PrusaSlicer и ассеты стола).
5. **Запуск:** `reorganize.py --src tmp/remote --dry-run`, проверить количество проектов/файлов, затем без `--dry-run`; после успеха дополнить существующие проекты производными. Staging `tmp/remote/` и уже импортированные исходники из `tmp/` удаляются навыком `cleanup_tmp` (см. `.opencode/skills/cleanup_tmp/`).
6. **Проверка:** число README = существующие + новые проекты; новые `.FCStd` подпадают под `filter=lfs` (`git check-attr filter -- <file>`); `git status` показывает новые проекты как untracked, но не `stl/`/`gcode/` (они в `.gitignore`); `tmp/` не коммитится. После проверки запустить `cleanup_tmp --dry-run`, затем `--apply --prune-empty`, чтобы в `tmp/` остались только пропущенные файлы.

## Порядок действий агента

1. Проверить `git status`: `--replace` удаляет каталоги проектов без возможности восстановить незакоммиченные изменения.
2. Классифицировать дамп: определить явные папки проектов, существующие проекты, группы файлов в корне и мусор; при смешанной структуре собрать staging `tmp/remote/`.
3. Нормализовать имена новых файлов (пробелы/кириллица) и при необходимости добавить соответствия в `scripts/mapping.json` (или передать `--map`).
4. Выполнить `--dry-run` и проверить список пропущенных файлов и сопоставление имён.
5. Запустить скрипт (с `--replace`, только если нужно полностью заменить проекты данными из staging) и дополнить существующие проекты производными.
6. Проверить `git status` / `git diff`: CAD-исходники и README меняются в git, STL/G-code остаются локально (игнорируются `.gitignore`).
7. Очистить `tmp/` навыком `cleanup_tmp` (сначала `--dry-run`, затем `--apply --prune-empty`), чтобы удалить импортированные исходники и staging, сохранив пропущенные файлы.
8. Не коммитить `tmp/`, бинарники в обход Git LFS и не трогать `projects/downloaded/`; отчитаться о новых проектах, дополненных существующих и пропущенных файлах.
