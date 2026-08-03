from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication, QDialog, QMessageBox

from movie_quiz.ui.difficulty_dialog import DifficultyDialog
from movie_quiz.ui.game_window import MoviePosterQuizWindow


def main() -> None:
    app = QApplication(sys.argv)

    difficulty_dialog = DifficultyDialog()
    dialog_result = difficulty_dialog.exec()

    if dialog_result != QDialog.Accepted:
        sys.exit(0)

    difficulty = difficulty_dialog.selected_difficulty

    if difficulty is None:
        QMessageBox.critical(None, "실행 오류", "난이도가 선택되지 않았습니다.")
        sys.exit(1)

    try:
        window = MoviePosterQuizWindow(difficulty)
    except Exception as error:
        QMessageBox.critical(None, "실행 오류", str(error))
        sys.exit(1)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
