---
name: new_project
description: Create a new empty processed 3D-print project skeleton under projects/processed/<name> with cad/, exports/, stl/, gcode/ folders, .gitkeep files, and README.md from the standard template. Use when starting a new project in the archive or adding a processed project folder before importing CAD/STL/G-code.
---

# new_project

Создаёт скелет нового проекта в `projects/processed/<name>/` по структуре из `AGENTS.md`: каталоги `cad/`, `exports/`, `stl/`, `gcode/`, `.gitkeep` в пустых каталогах и `README.md` из `docs/templates/project-README.md` со статусом `draft`.

## Скрипт

`scripts/new_project.py`:

- путь по умолчанию — `<repo>/projects` (определяется от корня git, скрипт работает из любого каталога); проект создаётся в `<dst>/processed/<name>/`;
- проверяет имя проекта: только `snake_case` из латинских букв в нижнем регистре, цифр и `_`; запрещённые имена (`final`, `final2`, `final_final`, `new`, `copy`) отклоняются;
- отказывается перезаписывать существующий проект;
- создаёт `README.md` по шаблону `docs/templates/project-README.md` (если шаблона нет — использует встроенную копию) и подставляет имя проекта в заголовок;
- заполняет поля `README.md` из флагов (`--purpose`, `--version`, `--material`, `--printer`, `--slicer-profile`, `--notes`) или в интерактивном режиме `--interactive`; `Статус` всегда остаётся `draft`;
- `--dry-run` только показывает планируемые действия;
- `stl/` и `gcode/` игнорируются `.gitignore`, поэтому их `.gitkeep` не попадут в git; `cad/exports` с `.gitkeep` отслеживаются.

## Опрос пользователя (обязательно)

Перед созданием проекта агент **обязан опросить пользователя** (инструмент `question`) о недостающих полях README:

- `Назначение` — краткое описание детали/проекта;
- `Версия` — например `v1`;
- `Материал` — PLA / PETG / ABS / TPU и т.п.;
- `Принтер` — модель принтера;
- `Профиль слайсера` — имя профиля Cura;
- `Заметки` — дополнительно (можно пропустить).

Вопросы можно объединить в один вызов `question` (несколько вопросов сразу). Полученные ответы передать в скрипт флагами или запустить с `--interactive`; незаполненные поля остаются пустыми/`—`, статус — `draft`. Если пользователь уже указал данные в запросе — не переспрашивать.

## Запуск

```bash
# создать проект с данными README
python3 .opencode/skills/new_project/scripts/new_project.py 45_degrise_lamp_holder_on_wall \
  --purpose "Держатель лампы" --version v1 --material PLA \
  --printer ender3 --slicer-profile ender3_PLA_0.2mm

# интерактивный опрос в терминале
python3 .opencode/skills/new_project/scripts/new_project.py my_project --interactive

# предпросмотр
python3 .opencode/skills/new_project/scripts/new_project.py my_project --dry-run

# произвольный корень проектов
python3 .opencode/skills/new_project/scripts/new_project.py my_project --dst projects
```

| Флаг | Назначение |
|---|---|
| `NAME` | имя проекта в `snake_case` (позиционный аргумент) |
| `--dst DIR` | корень проектов, результат в `<dst>/processed/<name>` (по умолчанию `<repo>/projects`) |
| `--dry-run` | показать действия, ничего не создавая |
| `--interactive` | спросить поля README в терминале |
| `--purpose TEXT` | поле `Назначение` |
| `--version TEXT` | поле `Версия` |
| `--material TEXT` | поле `Материал` |
| `--printer TEXT` | поле `Принтер` |
| `--slicer-profile TEXT` | поле `Профиль слайсера` |
| `--notes TEXT` | поле `Заметки` |

## Порядок действий агента

1. Проверить, что имя проекта соответствует правилам (`snake_case`, без кириллицы, пробелов и запрещённых слов).
2. Опросить пользователя (`question`) о полях README (`Назначение`, `Версия`, `Материал`, `Принтер`, `Профиль слайсера`, `Заметки`), если они не заданы в запросе.
3. При необходимости выполнить `--dry-run` и проверить путь.
4. Запустить скрипт без `--dry-run`, передав ответы флагами (или `--interactive`).
5. Убедиться, что поля `README.md` заполнены, а `Статус: draft` сохранён до готовности.
6. Поместить исходники в `cad/`, при необходимости — STEP/PDF в `exports/`; STL/G-code генерируются и в git не коммитятся.
7. Не коммитить без явной просьбы пользователя; при коммите — Conventional Commits (`feat(<name>): ...`).
