from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QTabWidget, QWidget, QComboBox
)
from PySide6.QtCore import Qt
from theme import T
from core.audit import EventCategory, EventStatus, EventLevel
from core.users import UserManager


class AuthDialog(QDialog):
    def __init__(self, audit, parent=None):
        super().__init__(parent)
        self._audit = audit
        self._user_manager = UserManager()
        self._username = None
        self._role = None

        self.setWindowTitle("Вход в систему")
        self.setFixedSize(400, 420)
        self.setStyleSheet(f"background-color: {T.BG_CARD}; color: {T.TEXT};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        title = QLabel("🛡 Авторизация в СВК-1")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #fff;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(f"""
            QTabWidget::pane {{ border: 1px solid {T.BORDER}; border-radius: 6px; }}
            QTabBar::tab {{ background: {T.BG}; color: {T.TEXT_MUTED}; padding: 8px 18px; }}
            QTabBar::tab:selected {{ background: {T.BG_CARD}; color: {T.ACCENT}; font-weight: bold; }}
        """)
        layout.addWidget(self.tabs)

        # --- Вкладка "Вход" ---
        login_tab = QWidget()
        lv = QVBoxLayout(login_tab)
        lv.setContentsMargins(16, 16, 16, 16)
        lv.setSpacing(10)

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Логин")
        self.login_input.setStyleSheet(f"padding: 8px; border: 1px solid {T.BORDER}; border-radius: 4px; background: {T.BG};")
        lv.addWidget(self.login_input)

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Пароль")
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setStyleSheet(f"padding: 8px; border: 1px solid {T.BORDER}; border-radius: 4px; background: {T.BG};")
        lv.addWidget(self.pass_input)

        self.login_btn = QPushButton("Войти")
        self.login_btn.setObjectName("Primary")
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self._try_login)
        lv.addWidget(self.login_btn)
        lv.addStretch()
        self.tabs.addTab(login_tab, "Вход")

        # --- Вкладка "Регистрация" ---
        reg_tab = QWidget()
        rv = QVBoxLayout(reg_tab)
        rv.setContentsMargins(16, 16, 16, 16)
        rv.setSpacing(10)

        self.reg_login = QLineEdit()
        self.reg_login.setPlaceholderText("Логин (3–32 символа)")
        self.reg_login.setStyleSheet(f"padding: 8px; border: 1px solid {T.BORDER}; border-radius: 4px; background: {T.BG};")
        rv.addWidget(self.reg_login)

        self.reg_pass = QLineEdit()
        self.reg_pass.setPlaceholderText("Пароль (мин. 6 символов)")
        self.reg_pass.setEchoMode(QLineEdit.Password)
        self.reg_pass.setStyleSheet(f"padding: 8px; border: 1px solid {T.BORDER}; border-radius: 4px; background: {T.BG};")
        rv.addWidget(self.reg_pass)

        self.reg_pass2 = QLineEdit()
        self.reg_pass2.setPlaceholderText("Подтверждение пароля")
        self.reg_pass2.setEchoMode(QLineEdit.Password)
        self.reg_pass2.setStyleSheet(f"padding: 8px; border: 1px solid {T.BORDER}; border-radius: 4px; background: {T.BG};")
        rv.addWidget(self.reg_pass2)

        self.reg_role = QComboBox()
        self.reg_role.addItems(["Пользователь", "Администратор"])
        self.reg_role.setStyleSheet(f"padding: 8px; border: 1px solid {T.BORDER}; border-radius: 4px; background: {T.BG};")
        rv.addWidget(self.reg_role)

        self.reg_btn = QPushButton("Зарегистрироваться")
        self.reg_btn.setObjectName("Primary")
        self.reg_btn.setCursor(Qt.PointingHandCursor)
        self.reg_btn.clicked.connect(self._try_register)
        rv.addWidget(self.reg_btn)
        rv.addStretch()
        self.tabs.addTab(reg_tab, "Регистрация")

    def _try_login(self):
        user = self.login_input.text().strip()
        pwd = self.pass_input.text().strip()

        is_blocked, seconds_left = self._user_manager.check_block(user)
        if is_blocked:
            mins = seconds_left // 60
            secs = seconds_left % 60
            QMessageBox.critical(self, "Заблокировано",
                f"Превышено количество попыток.\nПопробуйте через {mins} мин. {secs} сек.")
            if self._audit:
                self._audit.log("auth_module", user,
                    "Попытка входа в заблокированный аккаунт",
                    EventCategory.AUTH, EventStatus.FAILURE, level=EventLevel.WARNING)
            return

        if self._user_manager.authenticate(user, pwd):
            self._username = user
            self._role = self._user_manager.get_role(user)
            if self._audit:
                self._audit.log("auth_module", user,
                    f"Вход в систему (роль: {self._role})",
                    EventCategory.AUTH, EventStatus.SUCCESS, level=EventLevel.INFO)
            self.accept()
        else:
            attempts_left = self._user_manager.get_attempts_left(user)
            if self._audit:
                self._audit.log("auth_module", user or "Неизвестно",
                    "Неуспешная аутентификация",
                    EventCategory.AUTH, EventStatus.FAILURE, level=EventLevel.WARNING)
            if attempts_left <= 0:
                QMessageBox.critical(self, "Блокировка",
                    "Вы превысили лимит попыток. Аккаунт заблокирован на 5 минут.")
            else:
                QMessageBox.warning(self, "Ошибка",
                    f"Неверный логин или пароль!\nОсталось попыток: {attempts_left}")
            self.pass_input.clear()

    def _try_register(self):
        user = self.reg_login.text().strip()
        pwd = self.reg_pass.text()
        pwd2 = self.reg_pass2.text()
        role_label = self.reg_role.currentText()
        role = "admin" if role_label == "Администратор" else "user"

        if pwd != pwd2:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают!")
            return

        ok, msg = self._user_manager.register(user, pwd, role)
        if ok:
            QMessageBox.information(self, "Успех", f"{msg}\nРоль: {role_label}")
            if self._audit:
                self._audit.log("auth_module", "system",
                    f"Зарегистрирован пользователь '{user}' с ролью {role}",
                    EventCategory.ACCOUNT, EventStatus.SUCCESS)
            self.reg_login.clear()
            self.reg_pass.clear()
            self.reg_pass2.clear()
            self.tabs.setCurrentIndex(0)
        else:
            QMessageBox.warning(self, "Ошибка", msg)

    def get_username(self) -> str:
        return self._username

    def get_role(self) -> str:
        return self._role