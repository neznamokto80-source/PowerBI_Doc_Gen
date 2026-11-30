# `gui/themes.py`

*Навигация:* [Техническая документация](../../TECHNICAL.md) · [gui](index.md)

**Модуль:** `gui.themes`

**Назначение:** Темы GUI: тёмная (Catppuccin Mocha) и светлая (Catppuccin Latte).

## Описание

Темы GUI: тёмная (Catppuccin Mocha) и светлая (Catppuccin Latte).

Оформление: боковой рельс, карточки-группы, акцентные кнопки, журнал внизу
окна.

## Что использует

Импортов нет.

## Константы

| Имя | Значение |
| --- | --- |
| `TAB_FONT_SIZE` | `11` |
| `FIELD_HEIGHT` | `30` |
| `FIELD_PADDING_V` | `8` |
| `FIELD_BORDER` | `1` |
| `FIELD_CONTENT_HEIGHT` | `FIELD_HEIGHT - 2 * FIELD_PADDING_V - 2 * FIELD_BORDER` |
| `FIELD_RULES` | `f'\nQLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{\n    min-height: {FIELD_CO` |
| `DARK_THEME` | `"\nQMainWindow { background-color: #1e1e2e; }\nQDialog { background-color: #1e1e` |
| `LIGHT_THEME` | `"\nQMainWindow { background-color: #eff1f5; }\nQDialog { background-color: #eff1` |
| `THEMES` | `{'Тёмная (Catppuccin Mocha)': DARK_THEME + FIELD_RULES, 'Светлая (Catppuccin Lat` |
| `DEFAULT_THEME` | `'Тёмная (Catppuccin Mocha)'` |
| `LOG_COLORS` | `{'dark': {'ok': '#a6e3a1', 'error': '#f38ba8', 'warning': '#f9e2af', 'info': '#9` |

## `is_dark()`

*Сигнатура:*

```python
def is_dark(theme_name: str) -> bool
```

Тёмная ли тема (для цветов журнала).

## Кто использует

- [`gui.context`](context.md)
- [`gui.log_panel`](log_panel.md)
- [`gui.views.settings`](views/settings.md)
