---
name: cleanup_tmp
description: Safely delete raw files from tmp/ that are already imported into projects/ (verified by content hash), after reorganize_raw. Use when cleaning tmp after import, removing source dumps/staging, or pruning leftover raw folders while keeping unmatched/skipped files.
---

# cleanup_tmp

Удаляет из `tmp/` только те файлы, которые уже есть в `projects/` (проверка по SHA-256), и сохраняет всё, что не было импортировано. Применяется после `reorganize_raw`.

## Скрипт

`scripts/cleanup_tmp.py`:

- путь по умолчанию — `<repo>/tmp`; назначение — `<repo>/projects`; корень определяется через git, скрипт работает из любого каталога;
- считает SHA-256 исходных файлов и сравнивает с хешами файлов в `projects/` (сначала по размеру, затем по содержимому), поэтому находит и переименованные при импорте файлы, и дубликаты;
- по умолчанию работает в режиме **dry-run** и ничего не удаляет; удаление — только с `--apply`;
- `--prune-empty` удаляет каталоги `tmp/`, опустевшие после чистки;
- не трогает файлы без совпадения в `projects/` (`.FCBak`, `settings/`, `*.py`, `*.sys`, `*.bgcode`, неопознанные и т.п.) и выводит их списком;
- отказывается работать, если `--src` и `--dst` пересекаются.

## Запуск

```bash
# предпросмотр (ничего не удаляет)
python3 .opencode/skills/cleanup_tmp/scripts/cleanup_tmp.py --dry-run

# удалить импортированные файлы и пустые каталоги
python3 .opencode/skills/cleanup_tmp/scripts/cleanup_tmp.py --apply --prune-empty

# произвольные пути
python3 .opencode/skills/cleanup_tmp/scripts/cleanup_tmp.py \
  --src tmp --dst projects --apply

# удалить дубликаты настроек принтера после переноса в printer-configs
python3 .opencode/skills/cleanup_tmp/scripts/cleanup_tmp.py \
  --src tmp --dst printer-configs --apply --prune-empty
```

| Флаг | Назначение |
|---|---|
| `--src DIR` | что чистить (по умолчанию `<repo>/tmp`) |
| `--dst DIR` | где искать импортированные копии (по умолчанию `<repo>/projects`) |
| `--apply` | реально удалить совпавшие файлы (без флага — dry-run) |
| `--prune-empty` | удалить опустевшие после чистки каталоги в `--src` |

## Порядок действий агента

1. Убедиться, что `reorganize_raw` уже выполнен и `projects/processed/` содержит нужные файлы.
2. Запустить `--dry-run` и проверить: в `delete` — импортированные файлы, в `kept` — то, что останется в `tmp/`.
3. Если в `kept` нет нужных файлов, выполнить `--apply --prune-empty`.
4. Проверить `find tmp -type f` (должны остаться только пропущенные файлы) и `git status` (проекты не должны измениться).
5. Не коммитить `tmp/`; отчитаться о количестве удалённых и оставленных файлов.
