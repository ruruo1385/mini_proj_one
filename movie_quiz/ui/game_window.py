from __future__ import annotations

import random

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from movie_quiz.core.config import (
    CHOICE_COUNT,
    HINT_PENALTY,
    MAX_POSTER_LOAD_ATTEMPTS,
    MAX_WRONG_ATTEMPTS,
    POSTER_HEIGHT,
    POSTER_WIDTH,
    QUESTION_TIME_LIMIT,
    QUESTIONS_PER_GAME,
    START_SCORE,
    WRONG_PENALTY,
)
from movie_quiz.core.paths import CACHE_DIR, CSV_PATH
from movie_quiz.data.movie_repository import load_all_movies
from movie_quiz.features.difficulty import DifficultyConfig
from movie_quiz.features.poster_tiles import choose_hidden_tiles
from movie_quiz.features.question_timer import QuestionTimer
from movie_quiz.services.poster_service import PosterService
from movie_quiz.ui.result_dialog import ResultDialog
from movie_quiz.ui.difficulty_dialog import DifficultyDialog

class MoviePosterQuizWindow(QWidget):
    def __init__(self, difficulty: DifficultyConfig):
        super().__init__()

        self.difficulty = difficulty
        self.grid_rows = difficulty.rows
        self.grid_cols = difficulty.cols

        self.movies = load_all_movies(CSV_PATH)
        self.poster_service = PosterService(CACHE_DIR)

        self.remaining_movies: list[dict] = []
        self.question_number = 0
        self.total_score = 0

        self.correct_count = 0
        self.timeout_count = 0
        self.total_hint_count = 0
        self.correct_answer_times: list[int] = []

        self.current_movie: dict | None = None
        self.current_pixmap: QPixmap | None = None
        self.current_choices: list[str] = []
        self.choice_buttons: list[QPushButton] = []

        self.revealed_tiles: set[int] = set()
        self.wrong_attempts = 0
        self.hint_count = 0
        self.round_score = START_SCORE
        self.round_finished = False

        self.question_timer = QuestionTimer(QUESTION_TIME_LIMIT, parent=self)
        self.question_timer.tick.connect(self.update_timer_display)
        self.question_timer.timeout.connect(self.handle_timeout)

        self.init_ui()
        self.restart_game()

    def init_ui(self) -> None:
        self.setWindowTitle(
            f"영화 포스터 조각 맞추기 - {self.difficulty.name}"
        )
        self.setMinimumSize(980, 1000)

        # 사용자 요청 반영: 실행 시 초기 창 크기
        self.resize(1080, 1100)

        self.setStyleSheet("""
            QWidget {
                background-color: #17191f;
                color: #f5f5f5;
                font-family: "Malgun Gothic", Arial;
            }
            QLabel#titleLabel { font-size: 28px; font-weight: 700; }
            QLabel#infoLabel { font-size: 15px; color: #e8d18a; }
            QLabel#timerLabel {
                font-size: 20px;
                font-weight: 700;
                color: #f0cc64;
            }
            QLabel#posterLabel {
                background-color: #252832;
                border: 3px solid #d8aa38;
                border-radius: 10px;
            }
            QLabel#statusLabel {
                font-size: 16px;
                font-weight: 600;
                color: #f2d57c;
                padding: 6px;
            }
            QProgressBar {
                min-height: 20px;
                border: 1px solid #565c69;
                border-radius: 6px;
                background-color: #2b2f38;
                text-align: center;
                color: white;
                font-weight: 700;
            }
            QProgressBar::chunk {
                border-radius: 5px;
                background-color: #c89a2b;
            }
            QPushButton {
                background-color: #343844;
                color: #ffffff;
                border: 1px solid #666c7a;
                border-radius: 8px;
                padding: 11px;
                font-size: 14px;
                font-weight: 600;
                text-align: left;
            }
            QPushButton:hover {
                background-color: #484e5e;
                border-color: #d8aa38;
            }
            QPushButton:disabled {
                color: #8c9099;
                background-color: #292c34;
                border-color: #444852;
            }
            QPushButton#hintButton,
            QPushButton#nextButton {
                text-align: center;
                font-size: 15px;
            }
            QPushButton#hintButton { background-color: #755b20; }
            QPushButton#nextButton {
                background-color: #b88922;
                color: #151515;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(28, 16, 28, 18)
        main_layout.setSpacing(9)

        title_label = QLabel("🎬 영화 포스터 조각 맞추기")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)

        self.info_label = QLabel()
        self.info_label.setObjectName("infoLabel")
        self.info_label.setAlignment(Qt.AlignCenter)

        timer_row = QHBoxLayout()
        self.timer_label = QLabel()
        self.timer_label.setObjectName("timerLabel")
        self.timer_label.setAlignment(Qt.AlignCenter)
        self.timer_label.setFixedWidth(130)

        self.timer_bar = QProgressBar()
        self.timer_bar.setRange(0, QUESTION_TIME_LIMIT)
        self.timer_bar.setValue(QUESTION_TIME_LIMIT)
        self.timer_bar.setFormat("%v초")

        timer_row.addWidget(self.timer_label)
        timer_row.addWidget(self.timer_bar)

        self.poster_label = QLabel()
        self.poster_label.setObjectName("posterLabel")
        self.poster_label.setFixedSize(POSTER_WIDTH, POSTER_HEIGHT)
        self.poster_label.setAlignment(Qt.AlignCenter)

        poster_row = QHBoxLayout()
        poster_row.addStretch()
        poster_row.addWidget(self.poster_label)
        poster_row.addStretch()

        self.status_label = QLabel()
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setWordWrap(True)

        choices_layout = QGridLayout()
        choices_layout.setHorizontalSpacing(12)
        choices_layout.setVerticalSpacing(8)

        for index in range(CHOICE_COUNT):
            button = QPushButton()
            button.setMinimumHeight(54)
            button.clicked.connect(
                lambda checked=False, i=index: self.select_choice(i)
            )
            self.choice_buttons.append(button)
            choices_layout.addWidget(button, index // 2, index % 2)

        control_row = QHBoxLayout()
        self.hint_button = QPushButton(
            "힌트: 제목 예상 영역을 피해 조각 공개 (-100점)"
        )
        self.hint_button.setObjectName("hintButton")
        self.hint_button.clicked.connect(self.use_hint)

        self.next_button = QPushButton("다음 문제")
        self.next_button.setObjectName("nextButton")
        self.next_button.setEnabled(False)
        self.next_button.clicked.connect(self.start_next_question)

        control_row.addWidget(self.hint_button)
        control_row.addWidget(self.next_button)

        self.data_label = QLabel(
            f"난이도: {self.difficulty.name} "
            f"({self.grid_rows}×{self.grid_cols}, "
            f"{self.difficulty.total_tiles}조각) · "
            f"문제은행 {len(self.movies):,}개 · "
            f"문항당 {QUESTION_TIME_LIMIT}초"
        )
        self.data_label.setAlignment(Qt.AlignCenter)
        self.data_label.setStyleSheet("color: #9297a3; font-size: 12px;")

        main_layout.addWidget(title_label)
        main_layout.addWidget(self.info_label)
        main_layout.addLayout(timer_row)
        main_layout.addLayout(poster_row)
        main_layout.addWidget(self.status_label)
        main_layout.addLayout(choices_layout)
        main_layout.addLayout(control_row)
        main_layout.addWidget(self.data_label)
        self.setLayout(main_layout)

    def restart_game(self) -> None:
        self.question_timer.stop()
        self.remaining_movies = self.movies.copy()
        random.shuffle(self.remaining_movies)

        self.question_number = 0
        self.total_score = 0
        self.correct_count = 0
        self.timeout_count = 0
        self.total_hint_count = 0
        self.correct_answer_times.clear()

        self.start_next_question()

    def start_next_question(self) -> None:
        self.question_timer.stop()

        if self.question_number >= QUESTIONS_PER_GAME:
            self.show_final_result()
            return

        self.status_label.setText("포스터를 불러오는 중입니다.")
        QApplication.processEvents()

        movie, pixmap = self.pick_working_movie()

        if movie is None or pixmap is None:
            QMessageBox.critical(
                self,
                "포스터 불러오기 실패",
                "포스터를 연속으로 불러오지 못했습니다.\n"
                "인터넷 연결, 방화벽 또는 SSL 환경을 확인해 주세요.",
            )
            return

        self.current_movie = movie
        self.current_pixmap = self.fit_to_poster_canvas(pixmap)

        self.question_number += 1
        self.wrong_attempts = 0
        self.hint_count = 0
        self.round_score = START_SCORE
        self.round_finished = False
        self.revealed_tiles.clear()

        initial_tiles = choose_hidden_tiles(
            rows=self.grid_rows,
            cols=self.grid_cols,
            revealed_tiles=self.revealed_tiles,
            count=1,
            avoid_title=True,
        )
        self.revealed_tiles.update(initial_tiles)
        self.make_choices()

        for index, button in enumerate(self.choice_buttons):
            title = self.current_choices[index]
            button.setText(f"{index + 1}. {title}")
            button.setToolTip(title)
            button.setEnabled(True)
            self.set_default_button_style(button)

        self.hint_button.setEnabled(True)
        self.next_button.setEnabled(False)
        self.next_button.setText("다음 문제")
        self.status_label.setText(
            "제목 예상 영역을 피한 첫 조각입니다. "
            "30초 안에 정답을 선택하세요."
        )

        self.render_masked_poster()
        self.update_info()

        # 다운로드와 화면 구성이 모두 끝난 뒤 제한시간 시작
        self.question_timer.start()

    def pick_working_movie(self) -> tuple[dict | None, QPixmap | None]:
        attempts = 0

        while self.remaining_movies and attempts < MAX_POSTER_LOAD_ATTEMPTS:
            movie = self.remaining_movies.pop()
            attempts += 1
            pixmap = self.poster_service.load_poster(movie["poster"])

            if pixmap is not None and not pixmap.isNull():
                return movie, pixmap

        return None, None

    def make_choices(self) -> None:
        if self.current_movie is None:
            return

        correct_title = self.current_movie["title"]
        distractor_pool = [
            movie["title"]
            for movie in self.movies
            if movie["title"].casefold() != correct_title.casefold()
        ]

        wrong_titles = random.sample(distractor_pool, CHOICE_COUNT - 1)
        self.current_choices = wrong_titles + [correct_title]
        random.shuffle(self.current_choices)

    def fit_to_poster_canvas(self, source: QPixmap) -> QPixmap:
        canvas = QPixmap(POSTER_WIDTH, POSTER_HEIGHT)
        canvas.fill(QColor("#111318"))

        scaled = source.scaled(
            POSTER_WIDTH,
            POSTER_HEIGHT,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )

        x = (POSTER_WIDTH - scaled.width()) // 2
        y = (POSTER_HEIGHT - scaled.height()) // 2

        painter = QPainter(canvas)
        painter.drawPixmap(x, y, scaled)
        painter.end()
        return canvas

    def render_masked_poster(self) -> None:
        if self.current_pixmap is None:
            return

        canvas = QPixmap(POSTER_WIDTH, POSTER_HEIGHT)
        canvas.fill(QColor("#242730"))

        painter = QPainter(canvas)
        painter.setRenderHint(QPainter.Antialiasing)

        tile_width = POSTER_WIDTH / self.grid_cols
        tile_height = POSTER_HEIGHT / self.grid_rows

        for row in range(self.grid_rows):
            for col in range(self.grid_cols):
                tile_index = row * self.grid_cols + col
                x1 = round(col * tile_width)
                y1 = round(row * tile_height)
                x2 = round((col + 1) * tile_width)
                y2 = round((row + 1) * tile_height)
                width = x2 - x1
                height = y2 - y1

                if tile_index in self.revealed_tiles:
                    piece = self.current_pixmap.copy(x1, y1, width, height)
                    painter.drawPixmap(x1, y1, piece)
                else:
                    painter.fillRect(x1, y1, width, height, QColor("#30343f"))
                    painter.setPen(QPen(QColor("#5d6370"), 1))
                    painter.drawRect(x1, y1, width, height)

                    font_size = max(7, min(15, int(tile_height * 0.28)))
                    painter.setPen(QColor("#818794"))
                    painter.setFont(QFont("", font_size, QFont.Bold))
                    painter.drawText(x1, y1, width, height, Qt.AlignCenter, "?")

        painter.end()
        self.poster_label.setPixmap(canvas)

    def reveal_random_tiles(
        self,
        count: int = 1,
        avoid_title: bool = False,
    ) -> bool:
        chosen_tiles = choose_hidden_tiles(
            rows=self.grid_rows,
            cols=self.grid_cols,
            revealed_tiles=self.revealed_tiles,
            count=count,
            avoid_title=avoid_title,
        )

        if not chosen_tiles:
            self.hint_button.setEnabled(False)
            return False

        self.revealed_tiles.update(chosen_tiles)
        self.render_masked_poster()

        if len(self.revealed_tiles) >= self.difficulty.total_tiles:
            self.hint_button.setEnabled(False)

        return True

    def use_hint(self) -> None:
        if self.round_finished:
            return

        if self.reveal_random_tiles(count=1, avoid_title=True):
            self.hint_count += 1
            self.total_hint_count += 1
            self.round_score = max(0, self.round_score - HINT_PENALTY)
            self.status_label.setText(
                "힌트로 제목 예상 영역을 피한 조각 1개를 공개했습니다."
            )
            self.update_info()

    def select_choice(self, index: int) -> None:
        if self.round_finished or self.current_movie is None:
            return

        selected_title = self.current_choices[index]
        selected_button = self.choice_buttons[index]
        correct_title = self.current_movie["title"]

        if selected_title.casefold() == correct_title.casefold():
            self.correct_count += 1
            self.correct_answer_times.append(
                self.question_timer.elapsed_seconds()
            )
            self.total_score += self.round_score
            self.set_correct_button_style(selected_button)
            self.finish_round(
                f"정답입니다! 이번 문제 {self.round_score}점 획득 · "
                f"정답: {correct_title}"
            )
            return

        self.wrong_attempts += 1
        self.round_score = max(0, self.round_score - WRONG_PENALTY)
        selected_button.setEnabled(False)
        self.set_wrong_button_style(selected_button)

        self.reveal_random_tiles(
            count=1,
            avoid_title=self.wrong_attempts == 1,
        )

        if self.wrong_attempts >= MAX_WRONG_ATTEMPTS:
            self.round_score = 0
            self.highlight_correct_choice()
            self.finish_round(
                "세 번 모두 오답입니다. 이번 문제는 0점입니다. "
                f"정답: {correct_title}"
            )
            return

        remaining = MAX_WRONG_ATTEMPTS - self.wrong_attempts
        self.status_label.setText(
            "오답입니다. 조각 1개가 추가 공개되었습니다. "
            f"남은 선택 기회: {remaining}번"
        )
        self.update_info()

    def update_timer_display(self, remaining: int) -> None:
        self.timer_label.setText(f"⏱ {remaining}초")
        self.timer_bar.setValue(max(0, remaining))

        if remaining <= 5:
            chunk_color = "#c4474f"
            text_color = "#ff7b82"
        elif remaining <= 10:
            chunk_color = "#d27a2d"
            text_color = "#ffb25e"
        else:
            chunk_color = "#c89a2b"
            text_color = "#f0cc64"

        self.timer_label.setStyleSheet(f"color: {text_color};")
        self.timer_bar.setStyleSheet(f"""
            QProgressBar {{
                min-height: 20px;
                border: 1px solid #565c69;
                border-radius: 6px;
                background-color: #2b2f38;
                text-align: center;
                color: white;
                font-weight: 700;
            }}
            QProgressBar::chunk {{
                border-radius: 5px;
                background-color: {chunk_color};
            }}
        """)

    def handle_timeout(self) -> None:
        if self.round_finished or self.current_movie is None:
            return

        self.timeout_count += 1
        self.round_score = 0
        self.highlight_correct_choice()
        self.finish_round(
            "시간 초과입니다. 이번 문제는 0점입니다. "
            f"정답: {self.current_movie['title']}"
        )

    def finish_round(self, message: str) -> None:
        self.question_timer.stop()
        self.round_finished = True

        if self.current_pixmap is not None:
            self.poster_label.setPixmap(self.current_pixmap)

        for button in self.choice_buttons:
            button.setEnabled(False)

        self.hint_button.setEnabled(False)
        self.next_button.setEnabled(True)
        self.next_button.setText(
            "최종 결과 보기"
            if self.question_number >= QUESTIONS_PER_GAME
            else "다음 문제"
        )
        self.status_label.setText(message)
        self.update_info()

    def highlight_correct_choice(self) -> None:
        if self.current_movie is None:
            return

        correct_title = self.current_movie["title"]
        for index, title in enumerate(self.current_choices):
            if title.casefold() == correct_title.casefold():
                self.set_correct_button_style(self.choice_buttons[index])
                break

    @staticmethod
    def set_default_button_style(button: QPushButton) -> None:
        button.setStyleSheet("")

    @staticmethod
    def set_wrong_button_style(button: QPushButton) -> None:
        button.setStyleSheet("""
            QPushButton {
                background-color: #7b2d35;
                color: #ffffff;
                border: 2px solid #d56770;
                border-radius: 8px;
                padding: 11px;
                font-size: 14px;
                font-weight: 600;
                text-align: left;
            }
        """)

    @staticmethod
    def set_correct_button_style(button: QPushButton) -> None:
        button.setStyleSheet("""
            QPushButton {
                background-color: #27653d;
                color: #ffffff;
                border: 2px solid #5fd087;
                border-radius: 8px;
                padding: 11px;
                font-size: 14px;
                font-weight: 700;
                text-align: left;
            }
        """)

    def update_info(self) -> None:
        self.info_label.setText(
            f"난이도 {self.difficulty.name}"
            f"   |   문제 {self.question_number} / {QUESTIONS_PER_GAME}"
            f"   |   총점 {self.total_score:,}점"
            f"   |   현재 문제 {self.round_score}점"
            f"   |   오답 {self.wrong_attempts} / {MAX_WRONG_ATTEMPTS}"
            f"   |   공개 {len(self.revealed_tiles)} / "
            f"{self.difficulty.total_tiles}"
        )

    def show_final_result(self) -> None:
        self.question_timer.stop()
        max_score = QUESTIONS_PER_GAME * START_SCORE

        if self.correct_answer_times:
            average_answer_time = (
                sum(self.correct_answer_times) / len(self.correct_answer_times)
            )
        else:
            average_answer_time = 0.0

        result_dialog = ResultDialog(
            difficulty_name=self.difficulty.name,
            total_score=self.total_score,
            max_score=max_score,
            correct_count=self.correct_count,
            timeout_count=self.timeout_count,
            total_hint_count=self.total_hint_count,
            average_answer_time=average_answer_time,
            parent=self,
        )

        result = result_dialog.exec()
        if result == QDialog.Accepted:
            self.restart_game()
        elif result == ResultDialog.RETURN_TO_DIFF:
            self.show_difficulty_page()
        else:
            QApplication.quit()

    def closeEvent(self, event) -> None:
        self.question_timer.stop()
        super().closeEvent(event)

    def show_difficulty_page(self):
        dialog = DifficultyDialog()
        if dialog.exec() == QDialog.Accepted:
            self.difficulty = dialog.selected_difficulty
            self.restart_game()
        else:
            QApplication.quit()