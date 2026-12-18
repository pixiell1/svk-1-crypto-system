from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel
from PySide6.QtCore import Qt
from theme import T


class TopBar(QFrame):
    def __init__(self, current_user="Гость"):
        super().__init__()
        self.setObjectName("TopBar")
        self.setFixedHeight(60)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 0, 24, 0)
        layout.setSpacing(16)

        layout.addStretch()

        # Только надпись, без кнопок
        self.user_label = QLabel(current_user)
        self.user_label.setStyleSheet(
            f"color: {T.GREEN}; font-size: 13px; font-weight: bold;"
        )
        layout.addWidget(self.user_label)

    def set_user(self, text: str):
        self.user_label.setText(text)