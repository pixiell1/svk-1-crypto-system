from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QMessageBox, QDialog, QTextEdit, QApplication
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from theme import T
from core.storage import KeyStorage
from core.audit import EventCategory, EventAction, EventStatus, EventLevel


class KeyDetailDialog(QDialog):
    """Окно просмотра полного ключа с кнопками копирования и сохранения."""

    def __init__(self, key_record: dict, parent=None):
        super().__init__(parent)
        self._record = key_record
        self.setWindowTitle(f"Ключ ID {key_record.get('id')} — {key_record.get('algo')}")
        self.setMinimumSize(600, 420)
        self.setStyleSheet(f"background-color: {T.BG_CARD}; color: {T.TEXT};")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        meta = QLabel(
            f"Дата: {key_record.get('datetime')}\n"
            f"Алгоритм: {key_record.get('algo')}\n"
            f"Размер: {key_record.get('size')}\n"
            f"Владелец: {key_record.get('owner') or '—'}"
        )
        meta.setStyleSheet(f"color: {T.TEXT_MUTED}; font-size: 12px;")
        layout.addWidget(meta)

        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setPlainText(key_record.get("key_hex", ""))
        self.text.setStyleSheet(f"""
            QTextEdit {{
                background: {T.BG};
                border: 1px solid {T.BORDER};
                border-radius: 6px;
                color: {T.TEXT};
                font-family: Consolas, monospace;
                font-size: 12px;
                padding: 8px;
            }}
        """)
        layout.addWidget(self.text)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        copy_btn = QPushButton("📋 Копировать ключ")
        copy_btn.setObjectName("Primary")
        copy_btn.setCursor(Qt.PointingHandCursor)
        copy_btn.clicked.connect(self._copy_to_clipboard)
        btn_layout.addWidget(copy_btn)

        save_btn = QPushButton("💾 Сохранить в файл")
        save_btn.setObjectName("Ghost")
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self._save_to_file)
        btn_layout.addWidget(save_btn)

        close_btn = QPushButton("Закрыть")
        close_btn.setObjectName("Ghost")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)

        layout.addLayout(btn_layout)

    def _copy_to_clipboard(self):
        QGuiApplication.clipboard().setText(self._record.get("key_hex", ""))
        QMessageBox.information(self, "Готово", "Ключ скопирован в буфер обмена.")

    def _save_to_file(self):
        from PySide6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить ключ", f"key_{self._record.get('id')}.txt",
            "Текстовый файл (*.txt)"
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._record.get("key_hex", ""))
            QMessageBox.information(self, "Готово", f"Ключ сохранён в:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить файл:\n{e}")


class KeysPage(QWidget):
    def __init__(self, audit, role="admin"):
        super().__init__()
        self._audit = audit
        self._role = role
        self._storage = KeyStorage()

        v = QVBoxLayout(self)
        v.setContentsMargins(24, 24, 24, 24)
        v.setSpacing(20)

        v.addWidget(QLabel("🗝  Хранилище ключей",
                           styleSheet="font-size: 26px; font-weight: 700; color: #ffffff;"))

        card = QFrame()
        card.setObjectName("Card")
        cv = QVBoxLayout(card)
        cv.setContentsMargins(20, 20, 20, 20)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Дата", "Алгоритм", "Размер", "Ключ"])
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.cellDoubleClicked.connect(self._on_double_click)
        cv.addWidget(self.table)

        btn_layout = QHBoxLayout()

        if role == "admin":
            self.clear_btn = QPushButton("🗑 Удалить все ключи")
            self.clear_btn.setObjectName("Ghost")
            self.clear_btn.setCursor(Qt.PointingHandCursor)
            self.clear_btn.setStyleSheet(f"color: {T.RED}; border: 1px solid {T.RED};")
            self.clear_btn.clicked.connect(self._clear_all_keys)
            btn_layout.addWidget(self.clear_btn)

            btn_layout.addStretch()

            self.del_btn = QPushButton("Удалить выбранный")
            self.del_btn.setObjectName("Ghost")
            self.del_btn.setCursor(Qt.PointingHandCursor)
            self.del_btn.clicked.connect(self._delete_key)
            btn_layout.addWidget(self.del_btn)
        else:
            btn_layout.addStretch()
            lbl = QLabel("🔒 Только просмотр (роль: Пользователь)")
            lbl.setStyleSheet(f"color: {T.TEXT_MUTED}; font-size: 12px;")
            btn_layout.addWidget(lbl)

        cv.addLayout(btn_layout)

        hint = QLabel("💡 Дважды кликните по строке, чтобы открыть полный ключ и скопировать его.")
        hint.setStyleSheet(f"color: {T.TEXT_MUTED}; font-size: 12px;")
        cv.addWidget(hint)

        v.addWidget(card)
        self.refresh()

    def refresh(self):
        self.table.setRowCount(0)
        keys = self._storage.get_all()
        if not keys:
            self.table.insertRow(0)
            item = QTableWidgetItem("Нет сгенерированных ключей")
            item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(0, 0, item)
            self.table.setSpan(0, 0, 1, 5)
            return

        for k in keys:
            row = self.table.rowCount()
            self.table.insertRow(row)

            full_key = k.get("key_hex", "")

            self.table.setItem(row, 0, QTableWidgetItem(str(k.get("id", ""))))
            self.table.setItem(row, 1, QTableWidgetItem(k.get("datetime", "")))
            self.table.setItem(row, 2, QTableWidgetItem(k.get("algo", "")))
            self.table.setItem(row, 3, QTableWidgetItem(k.get("size", "")))

            short_key = full_key[:16] + "..." if len(full_key) > 16 else full_key
            key_item = QTableWidgetItem(short_key)
            # Сохраняем полный ключ в скрытых данных строки
            key_item.setData(Qt.UserRole, full_key)
            self.table.setItem(row, 4, key_item)

    def _on_double_click(self, row: int, _col: int):
        if self.table.rowCount() == 0:
            return
        item = self.table.item(row, 0)
        if not item or item.text() == "Нет сгенерированных ключей":
            return

        key_id = item.text()
        # Найдём запись в БД по ID
        keys = self._storage.get_all()
        record = next((k for k in keys if str(k.get("id")) == key_id), None)
        if not record:
            return

        dialog = KeyDetailDialog(record, self)
        dialog.exec()

    def _delete_key(self):
        if self._role != "admin":
            return
        row = self.table.currentRow()
        if row < 0 or self.table.rowCount() == 0 or self.table.item(row, 0).text() == "Нет сгенерированных ключей":
            QMessageBox.warning(self, "Внимание", "Выберите ключ для удаления")
            return

        key_id = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(
            self, "Удаление",
            f"Удалить ключ ID {key_id}? Это действие необратимо.",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self._storage.delete_key(key_id)
            self.refresh()
            if self._audit:
                self._audit.log(
                    source="keys", user="admin",
                    description=f"Удаление ключа ID {key_id}",
                    category=EventCategory.OBJECT,
                    action=EventAction.DELETE,
                    status=EventStatus.SUCCESS
                )

    def _clear_all_keys(self):
        if self._role != "admin":
            return
        if self.table.rowCount() == 0 or self.table.item(0, 0).text() == "Нет сгенерированных ключей":
            return

        reply = QMessageBox.question(
            self, "Очистка хранилища",
            "Вы уверены, что хотите удалить ВСЕ ключи?\nЭто действие необратимо.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            self._storage.clear_all()
            self.refresh()
            if self._audit:
                self._audit.log(
                    source="keys", user="admin",
                    description="Полная очистка хранилища ключей",
                    category=EventCategory.OBJECT,
                    action=EventAction.DELETE,
                    status=EventStatus.SUCCESS,
                    level=EventLevel.WARNING
                )