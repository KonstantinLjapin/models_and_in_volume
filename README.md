# 3D Print Work Archive

Личный монорепозиторий-архив для проектирования и печати на 3D-принтере: исходники CAD (FreeCAD), профили Cura, конфиги принтеров и документация.

Цель — хранить **исходники** и воспроизводимые настройки, а производные файлы (STL, G-code) получать из них при необходимости.

## Структура репозитория

```
.
├── projects/
│   ├── processed/            # обработанные проекты
│   │   └── <project_name>/   # один проект = одна папка
│   │       ├── cad/          # исходники FreeCAD (.FCStd)
│   │       ├── exports/      # STEP, DXF, PDF (производные CAD)
│   │       ├── stl/          # экспорт под печать (генерируется, не коммитится)
│   │       ├── gcode/        # результат слайсинга (генерируется, не коммитится)
│   │       └── README.md     # назначение, версия, материал, принтер, статус
│   └── downloaded/           # скачанные модели с агрегаторов
│       └── <thing_id>/
│           ├── source/       # оригинальные файлы
│           ├── remix/        # ваши модификации (.FCStd)
│           └── README.md     # URL, автор, лицензия, что изменено
├── library/
│   ├── parts/                # повторно используемые детали
│   └── blanks/               # заготовки/болванки
├── slicer/
│   └── cura/
│       ├── profiles/         # .curaprofile
│       └── definitions/      # пользовательские определения
├── printer-configs/
│   └── <printer_name>/       # printer.cfg, moonraker.conf
├── docs/
│   ├── naming-conventions.md # правила именования
│   ├── workflow.md           # процесс CAD → печать
│   └── templates/            # шаблоны README
├── scripts/
│   ├── sync-gcode.sh         # отправка G-code на Klipper/Moonraker
│   └── upload-octoprint.sh   # загрузка G-code в OctoPrint
├── AGENTS.md                 # правила для AI-агентов и людей
├── .gitattributes            # настройки Git LFS
└── .gitignore
```

Пустые каталоги хранятся через `.gitkeep`.

## Быстрый старт

```bash
# клонирование
git clone git@github.com:KonstantinLjapin/models_and_in_volume.git
cd models_and_in_volume

# обязательная инициализация Git LFS для бинарных CAD-файлов
git lfs install
git lfs pull

# проверка, что LFS установлен и файлы скачаны
./scripts/check-lfs.sh
```

## Основные правила

### Ветки и коммиты

- Основная ветка — `master`.
- Временные ветки: `exp/<topic>` для экспериментов, `fix/<topic>` для исправлений.
- Коммиты — в стиле [Conventional Commits](https://www.conventionalcommits.org/):
  - `feat(project): ...` — новая функциональность/модель;
  - `fix(project): ...` — исправление;
  - `docs: ...` — документация;
  - `chore: ...` — обслуживание.
- Один коммит = одно логическое изменение. Не смешивайте правку CAD и конфига принтера.
- Теги для воспроизводимых состояний: `project-<name>-v<N>`, `printer-<name>-v<N>`.

### Именование

| Сущность | Шаблон | Пример |
|---|---|---|
| Проект | `<name>_v<major>` | `bracket_v2` |
| CAD-файл | `<name>_v<major>[_<variant>].FCStd` | `bracket_v2.FCStd` |
| STL | `<name>_v<major>_<material>_<layer>.stl` | `bracket_v2_PLA_0.2mm.stl` |
| G-code | `<name>_v<major>_<material>_<layer>_<profile>.gcode` | `bracket_v2_PLA_0.2mm_quality.gcode` |
| Профиль Cura | `<printer>_<material>_<quality>.curaprofile` | `ender3_PLA_0.2mm.curaprofile` |
| Скачанная модель | `<thing_id>` | `thing_12345` |
| Ремикс | `<name>_remix_v<major>.FCStd` | `bracket_remix_v1.FCStd` |

Запрещено: `final`, `final2`, `final_final`, `new`, `copy`, кириллица в именах файлов, пробелы (используйте `_`).

### Добавление проекта

1. Создайте `projects/processed/<name>/` с подпапками `cad/`, `exports/`, `stl/`, `gcode/` (или автоматически скриптом ниже).
2. Создайте `README.md` по шаблону `docs/templates/project-README.md` и заполните обязательные поля.
3. Положите `.FCStd` в `cad/`, при необходимости STEP/PDF — в `exports/`.
4. STL и G-code не коммитятся. Исключение — эталонная печать: тогда файлы добавляются через Git LFS и помечаются тегом.
5. Закоммитьте изменение в Conventional Commits-стиле.

Скелет проекта (папки, `.gitkeep`, `README.md`) создаётся скриптом без участия AI-агента:

```bash
# предпросмотр
python3 .opencode/skills/new_project/scripts/new_project.py my_project --dry-run

# создать проект
python3 .opencode/skills/new_project/scripts/new_project.py my_project
```

Скрипт проверяет имя (`snake_case`, без запрещённых слов), не перезаписывает существующий проект и берёт шаблон из `docs/templates/project-README.md`. Нужен только `python3`.

### Добавление скачанной модели

1. Создайте `projects/downloaded/<thing_id>/`.
2. Оригиналы — в `source/`, свои модификации — в `remix/`.
3. В `README.md` по шаблону `docs/templates/downloaded-README.md` укажите URL, автора, лицензию, дату и что изменено.
4. Проверьте лицензию: если ремиксы или коммерческое использование запрещены, зафиксируйте это в README и не коммитьте ремикс без явного разрешения автора.

### Бинарные файлы и Git LFS

Через LFS обязательно хранятся: `*.FCStd`, `*.step`, `*.stp`, `*.3mf`, `*.stl`, `*.gcode`, `*.curaprofile`, `*.pdf`.

- Не коммитьте бинарники в обход LFS.
- `*/stl/` и `*/gcode/` по умолчанию в `.gitignore` — это генерируемые артефакты.
- Временные файлы FreeCAD (`*.FCBak`, `*.FCStd1`), бэкапы Cura, `*.tmp`, `.DS_Store`, `Thumbs.db` игнорируются.

### Процесс работы

Полное описание — в `docs/workflow.md`:

1. **CAD** — моделирование в FreeCAD, исходник в `projects/processed/<name>/cad/`.
2. **Export** — при необходимости STEP/DXF/PDF в `projects/processed/<name>/exports/`.
3. **STL** — экспорт в `projects/processed/<name>/stl/`.
4. **Cura** — слайсинг профилем из `slicer/cura/profiles/`, результат в `projects/processed/<name>/gcode/`.
5. **Sync** — отправка G-code на принтер:
   ```bash
   ./scripts/sync-gcode.sh <gcode_file> <printer_name>   # Klipper/Moonraker
   ./scripts/upload-octoprint.sh <gcode_file>            # OctoPrint
   ```

### Принтеры

- Конфиг принтера — источник истины в `printer-configs/<printer_name>/`.
- Не редактируйте `printer.cfg` на хосте принтера напрямую — только через репозиторий и деплой.
- Токены OctoPrint, пароли Wi-Fi и прочие секреты храните в переменных окружения или `.env` (не коммитится).

### Прочее

- Проекты со статусом `deprecated` не удаляются — только помечаются в README.
- Не переименовывайте проекты и файлы без обновления ссылок в README и тегов.
- Язык общения в чате с AI-агентом — русский.

## Документация

- `AGENTS.md` — полные правила репозитория для AI-агентов и людей.
- `docs/naming-conventions.md` — правила именования.
- `docs/workflow.md` — сквозной процесс CAD → печать.
- `docs/templates/` — шаблоны README для проектов и скачанных моделей.
- `printer-configs/<printer>/README.md` — особенности конкретного принтера.
- `.opencode/skills/new_project/` — навык и скрипт создания скелета нового проекта в `projects/processed/` (работает автономно: `python3 .opencode/skills/new_project/scripts/new_project.py <name>`).
