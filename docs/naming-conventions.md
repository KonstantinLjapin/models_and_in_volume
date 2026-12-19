# Правила именования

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
