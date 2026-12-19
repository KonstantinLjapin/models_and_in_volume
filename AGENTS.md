# AGENTS.md

> Этот файл описывает структуру и правила работы с репозиторием `3d-print-archive`. Он предназначен для AI-агентов (и людей), которые создают, наполняют и сопровождают архив 3D-моделей, настроек слайсера и конфигов принтера.

## 1. Назначение репозитория

Монорепозиторий-архив для проектирования и печати на 3D-принтере:

- **Источник истины** — исходники CAD (FreeCAD `.FCStd`), профили Cura, конфиги принтера.
- **Производные артефакты** — STL, STEP, G-code. Они воспроизводимы из исходников + профилей, поэтому по умолчанию **не коммитятся** (или коммитятся через Git LFS — см. §6).
- **Синхронизация** — через Git; передача на принтер — по сети (Klipper/Moonraker или OctoPrint 2.0+), а не через флешку.

## 2. Целевая структура каталогов

Агент при создании базы **обязан** воспроизвести эту структуру (пустые каталоги — через `.gitkeep`):

```
3d-print-archive/
├── projects/
│   ├── processed/
│   │   └── <project_name>/
│   │       ├── cad/             # .FCStd (исходники FreeCAD)
│   │       ├── exports/         # STEP, DXF, PDF (производные CAD)
│   │       ├── stl/             # экспорт под печать (генерируется)
│   │       ├── gcode/           # результат слайсинга (генерируется)
│   │       └── README.md        # назначение, версия, заметки
│   └── downloaded/
│       └── <thing_id>/
│           ├── source/          # оригинальные файлы с агрегатора
│           ├── remix/           # ваши модификации (.FCStd)
│           └── README.md        # URL, автор, лицензия
├── library/
│   ├── parts/                   # повторно используемые детали
│   └── blanks/                  # заготовки/болванки
├── slicer/
│   └── cura/
│       ├── profiles/            # .curaprofile
│       └── definitions/         # пользовательские определения
├── printer-configs/
│   └── <printer_name>/
│       ├── printer.cfg
│       └── moonraker.conf
├── docs/
│   ├── naming-conventions.md
│   └── workflow.md
├── scripts/
│   ├── sync-gcode.sh
│   └── upload-octoprint.sh
├── .opencode/
│   └── skills/
│       ├── reorganize_raw/
│       │   ├── SKILL.md
│       │   └── scripts/
│       │       ├── reorganize.py
│       │       └── mapping.json
│       ├── cleanup_tmp/
│       │   ├── SKILL.md
│       │   └── scripts/
│       │       └── cleanup_tmp.py
│       └── new_project/
│           ├── SKILL.md
│           └── scripts/
│               └── new_project.py
├── .gitattributes
├── .gitignore
├── README.md                     # описание репозитория для людей
└── AGENTS.md
```

## 3. Правила именования

| Сущность | Шаблон | Пример |
|---|---|---|
| Проект | `<name>_v<major>` | `bracket_v2` |
| CAD-файл | `<name>_v<major>[_<variant>].FCStd` | `bracket_v2.FCStd` |
| STL | `<name>_v<major>_<material>_<layer>.stl` | `bracket_v2_PLA_0.2mm.stl` |
| G-code | `<name>_v<major>_<material>_<layer>_<profile>.gcode` | `bracket_v2_PLA_0.2mm_quality.gcode` |
| Профиль Cura | `<printer>_<material>_<quality>.curaprofile` | `ender3_PLA_0.2mm.curaprofile` |
| Скачанная модель | `<thing_id>` (числовой ID агрегатора) | `thing_12345` |
| Ремикс | `<name>_remix_v<major>.FCStd` | `bracket_remix_v1.FCStd` |

**Запрещено**: `final`, `final2`, `final_final`, `new`, `copy`, кириллица в именах файлов, пробелы (использовать `_`).

## 4. Обязательные README

- **`projects/processed/<name>/README.md`** — поля: `Назначение`, `Версия`, `Материал`, `Принтер`, `Профиль слайсера`, `Статус` (`draft` / `stable` / `deprecated`), `Заметки`.
- **`projects/downloaded/<id>/README.md`** — поля: `Источник (URL)`, `Автор`, `Лицензия`, `Дата скачивания`, `Что изменено`.

Агент при добавлении проекта/модели **создаёт README по шаблону** из `docs/`.

## 5. Git-правила

- **Ветки**: `master` — стабильное состояние; `exp/<topic>` — эксперименты; `fix/<topic>` — исправления.
- **Коммиты**: Conventional Commits. Типы: `feat`, `fix`, `docs`, `chore`, `exp`.
  - Пример: `feat(bracket_v2): add mounting holes`
  - Пример: `chore(slicer): update ender3 PLA 0.2mm profile`
- **Один коммит = одно логическое изменение**. Не смешивать CAD-правку и правку конфига принтера.
- **Теги**: `printer-<name>-v<N>`, `project-<name>-v<N>` — для воспроизводимых состояний.

## 6. Бинарные файлы и Git LFS

- **В LFS** (обязательно): `*.FCStd`, `*.step`, `*.stp`, `*.3mf`, `*.stl`, `*.gcode`, `*.curaprofile`, `*.pdf`.
- **Не коммитить** (генерируется): содержимое `*/stl/`, `*/gcode/` — если только G-code не является эталонным артефактом конкретной печати (тогда — в LFS и с тегом).
- `.gitattributes` должен содержать:

```
*.FCStd       filter=lfs diff=lfs merge=lfs -text
*.step        filter=lfs diff=lfs merge=lfs -text
*.stp         filter=lfs diff=lfs merge=lfs -text
*.3mf         filter=lfs diff=lfs merge=lfs -text
*.stl         filter=lfs diff=lfs merge=lfs -text
*.gcode       filter=lfs diff=lfs merge=lfs -text
*.curaprofile filter=lfs diff=lfs merge=lfs -text
*.pdf         filter=lfs diff=lfs merge=lfs -text
```

- `.gitignore` должен исключать временные файлы FreeCAD (`*.FCBak`, `*.FCStd1`), бэкапы Cura, `*.tmp`, `.DS_Store`, `Thumbs.db`.

## 7. Синхронизация с принтером (сеть)

- **Klipper/Moonraker**: `printer-configs/<printer>/printer.cfg` — источник истины. G-code копируется в `virtual_sdcard`-папку хоста (Raspberry Pi / мини-ПК) скриптом `scripts/sync-gcode.sh` (создать при инициализации базы).
- **OctoPrint 2.0+**: загрузка через API; скрипт `scripts/upload-octoprint.sh` (создать при инициализации).
- **Запрещено** редактировать `printer.cfg` на хосте принтера напрямую — только через репозиторий + деплой.

## 8. Что агент делает при инициализации базы

1. Создать дерево каталогов из §2 с `.gitkeep` в пустых папках.
2. Создать `.gitattributes` и `.gitignore` из §6.
3. Создать `docs/naming-conventions.md` (таблица из §3) и `docs/workflow.md` (краткое описание: CAD → export STL → Cura → G-code → sync).
4. Создать шаблоны README в `docs/templates/project-README.md` и `docs/templates/downloaded-README.md`.
5. Создать пустые `scripts/sync-gcode.sh` и `scripts/upload-octoprint.sh` с заглушками и `chmod +x`.
6. Сделать первый коммит: `chore: initialize repository structure`.
7. **Не** добавлять реальные модели, STL, G-code и конфиги принтера — только скелет.

## 8.1. Навык `reorganize_raw`

Для импорта и повторного импорта «сырых» папок из `tmp/` (по умолчанию `tmp/remote/`) используется навык `.opencode/skills/reorganize_raw/`:

- `SKILL.md` — инструкция для агента;
- `scripts/reorganize.py` — универсальный скрипт раскладки по расширениям (`cad/`, `exports/`, `stl/`, `gcode/`), генерации `README.md` и `.gitkeep`;
- `scripts/mapping.json` — соответствие исходных имён папок именам проектов.

```bash
# предпросмотр
python3 .opencode/skills/reorganize_raw/scripts/reorganize.py --dry-run

# полная замена содержимого проектов данными из tmp/remote
python3 .opencode/skills/reorganize_raw/scripts/reorganize.py --replace
```

Скрипт раскладывает проекты в `projects/processed/<name>/`. Перед `--replace` проверить `git status`: затрагиваемые папки проектов удаляются и создаются заново. `projects/downloaded/` не затрагивается. Неизвестные папки получают имя транслитерацией в `snake_case`, если для них нет записи в `mapping.json` или в существующем `README.md`.

## 8.2. Навык `cleanup_tmp`

После импорта уже скопированные из `tmp/` файлы удаляются навыком `.opencode/skills/cleanup_tmp/`:

```bash
# предпросмотр (ничего не удаляет)
python3 .opencode/skills/cleanup_tmp/scripts/cleanup_tmp.py --dry-run

# удалить импортированное и пустые каталоги
python3 .opencode/skills/cleanup_tmp/scripts/cleanup_tmp.py --apply --prune-empty
```

Файл считается импортированным, если его SHA-256 совпадает с файлом в `projects/`. Файлы без совпадения (`.FCBak`, `*.py`, `*.sys`, `*.bgcode`, неопознанные) остаются в `tmp/` и выводятся в отчёте. `projects/` и `tmp/remote/` после импорта очищаются от staging. Настройки принтера/слайсера из `tmp/*/settings/` переносятся в `printer-configs/<printer_name>/`; их дубликаты в `tmp/` удаляются тем же скриптом с `--dst printer-configs`.

## 8.3. Навык `new_project`

Для создания скелета нового проекта в `projects/processed/<name>/` используется навык `.opencode/skills/new_project/`:

```bash
# создать проект
python3 .opencode/skills/new_project/scripts/new_project.py 45_degrise_lamp_holder_on_wall

# предпросмотр
python3 .opencode/skills/new_project/scripts/new_project.py my_project --dry-run
```

Скрипт создаёт `cad/`, `exports/`, `stl/`, `gcode/`, `.gitkeep` в пустых каталогах и `README.md` из `docs/templates/project-README.md`; проверяет имя (`snake_case`, без запрещённых слов) и отказывается перезаписывать существующий проект.

## 9. Что агент делает при добавлении проекта

1. Создать `projects/processed/<name>/` по шаблону §2.
2. Создать `README.md` из шаблона, заполнить обязательные поля.
3. Поместить `.FCStd` в `cad/`, при необходимости — STEP/PDF в `exports/`.
4. STL и G-code — только если пользователь явно просит зафиксировать эталонную печать (тогда — в LFS + тег).
5. Коммит по Conventional Commits.

## 10. Что агент делает при добавлении скачанной модели

1. Создать `projects/downloaded/<thing_id>/`.
2. Поместить оригиналы в `source/`, ремиксы — в `remix/`.
3. Заполнить `README.md`: URL, автор, лицензия, дата, что изменено.
4. **Проверить лицензию**: если запрещает ремиксы/коммерческое использование — зафиксировать в README и не коммитить ремикс без явного разрешения пользователя.

## 11. Ограничения для агента

- Не коммитить бинарники в обход LFS.
- Не менять `printer.cfg` без записи в README принтера и коммита с типом `chore(printer)`.
- Не переименовывать проекты и файлы без обновления ссылок в README и тегов.
- Не удалять `deprecated`-проекты — только помечать статусом в README.
- Не добавлять секреты (токены OctoPrint, пароли Wi-Fi) в репозиторий — только через переменные окружения или `.env` (в `.gitignore`).
- Отвечать пользователю в чате на русском языке.

## 12. Полезные команды

```bash
# инициализация LFS в новом клоне
git lfs install && git lfs pull

# проверка, что бинарники идут через LFS
git lfs ls-files

# синхронизация G-code на принтер (пример)
./scripts/sync-gcode.sh projects/processed/bracket_v2/gcode/bracket_v2_PLA_0.2mm.gcode ender3

# загрузка в OctoPrint
./scripts/upload-octoprint.sh projects/processed/bracket_v2/gcode/bracket_v2_PLA_0.2mm.gcode
```

## 13. Ссылки

- `README.md` — описание репозитория, структуры и правил для людей.
- `docs/naming-conventions.md` — правила именования.
- `docs/workflow.md` — сквозной процесс CAD → печать.
- `docs/templates/` — шаблоны README.
- `.opencode/skills/reorganize_raw/` — навык и скрипт реорганизации сырых папок из `tmp/`.
- `.opencode/skills/cleanup_tmp/` — навык безопасной очистки `tmp/` от уже импортированных файлов.
- `.opencode/skills/new_project/` — навык создания скелета нового проекта в `projects/processed/`.
- `printer-configs/<printer>/README.md` — особенности конкретного принтера.
