"""Темы GUI: тёмная (Catppuccin Mocha) и светлая (Catppuccin Latte).

Оформление: боковой рельс, карточки-группы, акцентные кнопки, журнал внизу
окна.
"""

TAB_FONT_SIZE = 11

# Единая высота полей ввода (блок «Подключение»).
FIELD_HEIGHT = 30
FIELD_PADDING_V = 8
FIELD_BORDER = 1
FIELD_CONTENT_HEIGHT = FIELD_HEIGHT - 2 * FIELD_PADDING_V - 2 * FIELD_BORDER

FIELD_RULES = f"""
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {{
    min-height: {FIELD_CONTENT_HEIGHT}px;
    max-height: {FIELD_CONTENT_HEIGHT}px;
    padding-top: {FIELD_PADDING_V}px;
    padding-bottom: {FIELD_PADDING_V}px;
}}
"""

DARK_THEME = """
QMainWindow { background-color: #1e1e2e; }
QDialog { background-color: #1e1e2e; }
QScrollArea { background-color: #1e1e2e; border: none; }
QScrollArea > QWidget { background-color: #1e1e2e; }
#sidebar { background-color: #181825; border-right: 1px solid #313244; }
#sidebar QPushButton { background-color: transparent; color: #cdd6f4; border: none; border-radius: 8px; padding: 12px 16px; text-align: left; font-size: 13px; font-weight: 500; }
#sidebar QPushButton:hover { background-color: #313244; }
#sidebar QPushButton:checked { background-color: #45475a; color: #89b4fa; font-weight: 600; }
#sidebar_title { color: #89b4fa; font-size: 15px; font-weight: 700; padding: 16px; }
#sidebar_version { color: #6c7086; font-size: 11px; padding: 0 16px 12px 16px; }
#sidebar_separator { background-color: #313244; max-height: 1px; min-height: 1px; }
#content_area { background-color: #1e1e2e; }
#log_frame { background-color: #181825; border-top: 1px solid #313244; }
#log_title { color: #9399b2; font-size: 11px; font-weight: 600; padding: 6px 12px; text-transform: uppercase; letter-spacing: 1px; }
#card { background-color: #181825; border: 1px solid #313244; border-radius: 10px; }
#card_value { color: #cdd6f4; font-size: 20px; font-weight: 700; }
#card_title { color: #9399b2; font-size: 11px; }
QGroupBox { background-color: #1e1e2e; border: 1px solid #313244; border-radius: 10px; margin-top: 12px; padding-top: 20px; font-size: 13px; font-weight: 600; color: #cdd6f4; }
QGroupBox::title { subcontrol-origin: margin; left: 16px; padding: 0 8px; color: #89b4fa; }
QLineEdit { background-color: #313244; color: #cdd6f4; border: 1px solid #45475a; border-radius: 6px; padding: 8px 12px; font-size: 13px; selection-background-color: #89b4fa; }
QLineEdit:focus { border-color: #89b4fa; }
QPushButton#primary { background-color: #89b4fa; color: #1e1e2e; border: none; border-radius: 8px; padding: 10px 24px; font-size: 13px; font-weight: 600; }
QPushButton#primary:hover { background-color: #74c7ec; }
QPushButton#primary:disabled { background-color: #45475a; color: #6c7086; }
QPushButton#secondary { background-color: #313244; color: #cdd6f4; border: 1px solid #45475a; border-radius: 8px; padding: 8px 16px; font-size: 12px; }
QPushButton#secondary:hover { background-color: #45475a; border-color: #585b70; }
QPushButton#launcher { background-color: #313244; color: #cdd6f4; border: 1px solid #45475a; border-radius: 12px; padding: 18px 24px; font-size: 14px; font-weight: 600; }
QPushButton#launcher:hover { background-color: #45475a; border-color: #89b4fa; }
QComboBox { background-color: #313244; color: #cdd6f4; border: 1px solid #45475a; border-radius: 6px; padding: 8px 12px; font-size: 13px; min-width: 200px; }
QComboBox::drop-down { border: none; width: 30px; }
QComboBox QAbstractItemView { background-color: #313244; color: #cdd6f4; border: 1px solid #45475a; selection-background-color: #45475a; }
QTableWidget { background-color: #1e1e2e; color: #cdd6f4; border: 1px solid #313244; border-radius: 8px; gridline-color: #313244; font-size: 12px; alternate-background-color: #2a2a3d; }
/* padding у ячеек не задаётся: со стилями Qt добавляет его повторно
   чётным строкам, и текст смещается вправо. */
QTableWidget::item:alternate { background-color: #2a2a3d; color: #cdd6f4; }
QTableWidget::item:selected { background-color: #45475a; color: #cdd6f4; }
QHeaderView { background-color: #181825; }
QHeaderView::section { background-color: #181825; color: #89b4fa; border: none; border-bottom: 1px solid #313244; padding: 8px; font-weight: 600; font-size: 12px; }
QHeaderView::section:last { border-right: none; }
QTableCornerButton::section { background-color: #181825; border: none; }
QAbstractScrollArea::corner { background-color: #181825; }
QTextEdit#help_text, QTextBrowser#help_text { background-color: #11111b; color: #cdd6f4; border: none; font-family: 'Cascadia Code', 'Consolas', monospace; font-size: 12px; padding: 12px; }
QTabWidget::pane { border: 1px solid #313244; border-radius: 8px; background-color: #1e1e2e; }
QTabBar::tab { background-color: #181825; color: #6c7086; border: none; border-bottom: 2px solid transparent; padding: 8px; font-size: 11px; font-weight: 500; }
QTabBar::tab:selected { color: #89b4fa; border-bottom-color: #89b4fa; }
QTabBar::tab:hover { color: #cdd6f4; }
QTabBar QToolButton { background-color: #181825; border: 1px solid #313244; border-radius: 4px; color: #cdd6f4; }
QTabBar QToolButton:hover { background-color: #313244; }
QLabel { color: #cdd6f4; }
QLabel#subtitle { color: #6c7086; font-size: 12px; }
QLabel#section_title { color: #cdd6f4; font-size: 16px; font-weight: 700; }
QLabel#tooltip { color: #9399b2; font-size: 11px; font-style: italic; }
QScrollBar:vertical { background: #181825; width: 12px; margin: 0; border: none; }
QScrollBar::handle:vertical { background: #45475a; min-height: 28px; border-radius: 6px; margin: 2px; }
QScrollBar::handle:vertical:hover { background: #585b70; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; border: none; background: none; }
QScrollBar:horizontal { background: #181825; height: 12px; margin: 0; border: none; }
QScrollBar::handle:horizontal { background: #45475a; min-width: 28px; border-radius: 6px; margin: 2px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; border: none; background: none; }
#log_area { background-color: #11111b; border: none; font-family: 'Cascadia Code', 'Consolas', monospace; font-size: 12px; color: #cdd6f4; padding: 8px; }
QStatusBar { background-color: #181825; color: #cdd6f4; border-top: 1px solid #313244; font-size: 11px; padding: 4px 12px; }
QCheckBox { color: #cdd6f4; spacing: 6px; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #45475a; background-color: #313244; }
QCheckBox::indicator:checked { background-color: #89b4fa; border-color: #89b4fa; }
QProgressBar { background-color: #313244; border: none; border-radius: 6px; height: 6px; text-align: center; color: #cdd6f4; font-size: 10px; }
QProgressBar::chunk { background-color: #89b4fa; border-radius: 6px; }
QMessageBox { background-color: #1e1e2e; }
"""

LIGHT_THEME = """
QMainWindow { background-color: #eff1f5; }
QDialog { background-color: #eff1f5; }
QScrollArea { background-color: #eff1f5; border: none; }
QScrollArea > QWidget { background-color: #eff1f5; }
#sidebar { background-color: #e6e9ef; border-right: 1px solid #ccd0da; }
#sidebar QPushButton { background-color: transparent; color: #4c4f69; border: none; border-radius: 8px; padding: 12px 16px; text-align: left; font-size: 13px; font-weight: 500; }
#sidebar QPushButton:hover { background-color: #ccd0da; }
#sidebar QPushButton:checked { background-color: #bcc0cc; color: #1e66f5; font-weight: 600; }
#sidebar_title { color: #1e66f5; font-size: 15px; font-weight: 700; padding: 16px; }
#sidebar_version { color: #9ca0b0; font-size: 11px; padding: 0 16px 12px 16px; }
#sidebar_separator { background-color: #ccd0da; max-height: 1px; min-height: 1px; }
#content_area { background-color: #eff1f5; }
#log_frame { background-color: #e6e9ef; border-top: 1px solid #ccd0da; }
#log_title { color: #7c7f93; font-size: 11px; font-weight: 600; padding: 6px 12px; text-transform: uppercase; letter-spacing: 1px; }
#card { background-color: #ffffff; border: 1px solid #ccd0da; border-radius: 10px; }
#card_value { color: #4c4f69; font-size: 20px; font-weight: 700; }
#card_title { color: #7c7f93; font-size: 11px; }
QGroupBox { background-color: #eff1f5; border: 1px solid #ccd0da; border-radius: 10px; margin-top: 12px; padding-top: 20px; font-size: 13px; font-weight: 600; color: #4c4f69; }
QGroupBox::title { subcontrol-origin: margin; left: 16px; padding: 0 8px; color: #1e66f5; }
QLineEdit { background-color: #ffffff; color: #4c4f69; border: 1px solid #ccd0da; border-radius: 6px; padding: 8px 12px; font-size: 13px; selection-background-color: #1e66f5; }
QLineEdit:focus { border-color: #1e66f5; }
QPushButton#primary { background-color: #1e66f5; color: #ffffff; border: none; border-radius: 8px; padding: 10px 24px; font-size: 13px; font-weight: 600; }
QPushButton#primary:hover { background-color: #2a7ae9; }
QPushButton#primary:disabled { background-color: #ccd0da; color: #9ca0b0; }
QPushButton#secondary { background-color: #e6e9ef; color: #4c4f69; border: 1px solid #ccd0da; border-radius: 8px; padding: 8px 16px; font-size: 12px; }
QPushButton#secondary:hover { background-color: #ccd0da; border-color: #bcc0cc; }
QPushButton#launcher { background-color: #e6e9ef; color: #4c4f69; border: 1px solid #ccd0da; border-radius: 12px; padding: 18px 24px; font-size: 14px; font-weight: 600; }
QPushButton#launcher:hover { background-color: #ccd0da; border-color: #1e66f5; }
QComboBox { background-color: #ffffff; color: #4c4f69; border: 1px solid #ccd0da; border-radius: 6px; padding: 8px 12px; font-size: 13px; min-width: 200px; }
QComboBox::drop-down { border: none; width: 30px; }
QComboBox QAbstractItemView { background-color: #ffffff; color: #4c4f69; border: 1px solid #ccd0da; selection-background-color: #e6e9ef; }
QTableWidget { background-color: #ffffff; color: #4c4f69; border: 1px solid #ccd0da; border-radius: 8px; gridline-color: #ccd0da; font-size: 12px; alternate-background-color: #f2f4f7; }
/* padding у ячеек не задаётся: со стилями Qt добавляет его повторно
   чётным строкам, и текст смещается вправо. */
QTableWidget::item:alternate { background-color: #f2f4f7; color: #4c4f69; }
QTableWidget::item:selected { background-color: #dce0e8; color: #4c4f69; }
QHeaderView { background-color: #e6e9ef; }
QHeaderView::section { background-color: #e6e9ef; color: #1e66f5; border: none; border-bottom: 1px solid #ccd0da; padding: 8px; font-weight: 600; font-size: 12px; }
QHeaderView::section:last { border-right: none; }
QTableCornerButton::section { background-color: #e6e9ef; border: none; }
QAbstractScrollArea::corner { background-color: #e6e9ef; }
QTextEdit#help_text, QTextBrowser#help_text { background-color: #ffffff; color: #4c4f69; border: none; font-family: 'Cascadia Code', 'Consolas', monospace; font-size: 12px; padding: 12px; }
QTabWidget::pane { border: 1px solid #ccd0da; border-radius: 8px; background-color: #eff1f5; }
QTabBar::tab { background-color: #e6e9ef; color: #9ca0b0; border: none; border-bottom: 2px solid transparent; padding: 8px; font-size: 11px; font-weight: 500; }
QTabBar::tab:selected { color: #1e66f5; border-bottom-color: #1e66f5; }
QTabBar::tab:hover { color: #4c4f69; }
QTabBar QToolButton { background-color: #e6e9ef; border: 1px solid #ccd0da; border-radius: 4px; color: #4c4f69; }
QTabBar QToolButton:hover { background-color: #ccd0da; }
QLabel { color: #4c4f69; }
QLabel#subtitle { color: #9ca0b0; font-size: 12px; }
QLabel#section_title { color: #4c4f69; font-size: 16px; font-weight: 700; }
QLabel#tooltip { color: #7c7f93; font-size: 11px; font-style: italic; }
QScrollBar:vertical { background: #e6e9ef; width: 12px; margin: 0; border: none; }
QScrollBar::handle:vertical { background: #bcc0cc; min-height: 28px; border-radius: 6px; margin: 2px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; border: none; background: none; }
QScrollBar:horizontal { background: #e6e9ef; height: 12px; margin: 0; border: none; }
QScrollBar::handle:horizontal { background: #bcc0cc; min-width: 28px; border-radius: 6px; margin: 2px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; border: none; background: none; }
#log_area { background-color: #ffffff; border: none; font-family: 'Cascadia Code', 'Consolas', monospace; font-size: 12px; color: #4c4f69; padding: 8px; }
QStatusBar { background-color: #e6e9ef; color: #9ca0b0; border-top: 1px solid #ccd0da; font-size: 11px; padding: 4px 12px; }
QCheckBox { color: #4c4f69; spacing: 6px; }
QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #ccd0da; background-color: #ffffff; }
QCheckBox::indicator:checked { background-color: #1e66f5; border-color: #1e66f5; }
QProgressBar { background-color: #ccd0da; border: none; border-radius: 6px; height: 6px; text-align: center; color: #4c4f69; font-size: 10px; }
QProgressBar::chunk { background-color: #1e66f5; border-radius: 6px; }
QMessageBox { background-color: #eff1f5; }
"""

THEMES = {
    "Тёмная (Catppuccin Mocha)": DARK_THEME + FIELD_RULES,
    "Светлая (Catppuccin Latte)": LIGHT_THEME + FIELD_RULES,
}

DEFAULT_THEME = "Тёмная (Catppuccin Mocha)"

LOG_COLORS = {
    "dark": {"ok": "#a6e3a1", "error": "#f38ba8", "warning": "#f9e2af", "info": "#9399b2"},
    "light": {"ok": "#40a02b", "error": "#d20f39", "warning": "#df8e1d", "info": "#7c7f93"},
}


def is_dark(theme_name: str) -> bool:
    """Тёмная ли тема (для цветов журнала)."""
    return theme_name == "Тёмная (Catppuccin Mocha)"
