from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from movie_quiz.core.config import QUESTION_TIME_LIMIT
from movie_quiz.features.difficulty import DIFFICULTIES, DifficultyConfig


class DifficultyDialog(QDialog):
    """프로그램 실행 직후 나타나는 난이도 선택 화면."""

    def __init__(self):
        super().__init__()
        self.selected_difficulty: DifficultyConfig | None = None

        self.setWindowTitle("난이도 선택")
        self.setFixedSize(760, 430)
        self.setStyleSheet("""
            QDialog {
                background-color: #17191f;
                color: #f5f5f5;
                font-family: "Malgun Gothic";
            }
            QLabel#titleLabel {
                font-size: 30px;
                font-weight: 700;
                color: #f0cc64;
            }
            QLabel#guideLabel {
                font-size: 15px;
                color: #c7cad1;
            }
            QPushButton {
                min-width: 200px;
                min-height: 150px;
                border-radius: 12px;
                border: 2px solid #656b78;
                background-color: #30343f;
                color: white;
                font-size: 17px;
                font-weight: 700;
                padding: 14px;
            }
            QPushButton:hover {
                border-color: #e0ae3d;
                background-color: #464c5a;
            }
            QPushButton#easyButton:hover { background-color: #315b3c; }
            QPushButton#normalButton:hover { background-color: #66551f; }
            QPushButton#hardButton:hover { background-color: #6b3038; }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 28, 30, 28)
        layout.setSpacing(22)

        title_label = QLabel("🎬 영화 포스터 퀴즈")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)

        guide_label = QLabel(
            "난이도를 선택해 주세요.\n"
            f"모든 난이도는 문항당 제한시간 {QUESTION_TIME_LIMIT}초입니다."
        )
        guide_label.setObjectName("guideLabel")
        guide_label.setAlignment(Qt.AlignCenter)

        button_row = QHBoxLayout()
        button_row.setSpacing(18)

        for difficulty in DIFFICULTIES.values():
            button = QPushButton(
                f"{difficulty.name}\n\n"
                f"{difficulty.rows} × {difficulty.cols} 조각\n"
                f"{difficulty.total_tiles}개 영역\n\n"
            )
            button.setObjectName(f"{difficulty.key}Button")
            button.clicked.connect(
                lambda checked=False, d=difficulty: self.select_difficulty(d)
            )
            button_row.addWidget(button)

        layout.addWidget(title_label)
        layout.addWidget(guide_label)
        layout.addLayout(button_row)
        self.setLayout(layout)

    def select_difficulty(self, difficulty: DifficultyConfig) -> None:
        self.selected_difficulty = difficulty
        self.accept()
