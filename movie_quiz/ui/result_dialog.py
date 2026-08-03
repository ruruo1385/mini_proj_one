from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout


class ResultDialog(QDialog):
    RETURN_TO_DIFF =2
    def __init__(
        self,
        difficulty_name: str,
        total_score: int,
        max_score: int,
        correct_count: int,
        timeout_count: int,
        total_hint_count: int,
        average_answer_time: float,
        parent=None,
    ):
        super().__init__(parent)
        self.setWindowTitle("최종 결과")
        self.setModal(True)
        self.setFixedSize(500, 430)
        self.setStyleSheet("""
            QDialog {
                background-color: #181a20;
                color: #f5f5f5;
                font-family: "Malgun Gothic";
            }
            QLabel#resultTitle { font-size: 26px; font-weight: 700; }
            QLabel#resultScore {
                font-size: 22px;
                font-weight: 700;
                color: #f0cc64;
            }
            QLabel#resultStats { font-size: 15px; color: #d2d5dc; }
            QPushButton {
                min-height: 46px;
                border-radius: 8px;
                padding: 8px 18px;
                font-size: 15px;
                font-weight: 700;
            }
            QPushButton#restartButton { background-color: #c89524; color: #141414; }
            QPushButton#exitButton {
                background-color: #343844;
                color: #ffffff;
                border: 1px solid #666c7a;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(32, 28, 32, 28)
        layout.setSpacing(18)

        title_label = QLabel("🎬 게임 종료")
        title_label.setObjectName("resultTitle")
        title_label.setAlignment(Qt.AlignCenter)

        score_label = QLabel(
            f"{difficulty_name} 난이도\n{total_score:,} / {max_score:,}점"
        )
        score_label.setObjectName("resultScore")
        score_label.setAlignment(Qt.AlignCenter)

        stats_label = QLabel(
            f"정답 수: {correct_count}문제\n"
            f"시간 초과: {timeout_count}문제\n"
            f"사용한 힌트: {total_hint_count}회\n"
            f"평균 정답 시간: {average_answer_time:.1f}초"
        )
        stats_label.setObjectName("resultStats")
        stats_label.setAlignment(Qt.AlignCenter)

        button_row = QHBoxLayout()
        restart_button = QPushButton("난이도 유지 후 다시 시작")
        restart_button.setObjectName("restartButton")
        restart_button.clicked.connect(self.accept)

        exit_button = QPushButton("종료")
        exit_button.setObjectName("exitButton")
        exit_button.clicked.connect(self.reject)

        return_button = QPushButton("시작화면으로 돌아가기")
        return_button.setObjectName("returnButton")
        return_button.clicked.connect(self.return_to_start)

        button_row.addWidget(restart_button)
        button_row.addWidget(exit_button)
        button_row.addWidget(return_button)
        
        layout.addWidget(title_label)
        layout.addWidget(score_label)
        layout.addWidget(stats_label)
        layout.addLayout(button_row)
        self.setLayout(layout)
    def return_to_start(self):
        self.done(self.RETURN_TO_DIFF)