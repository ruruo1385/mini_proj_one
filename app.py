from __future__ import annotations

import csv
import hashlib
import os
import random
import sys
from pathlib import Path
from urllib.parse import urlparse

import certifi
import requests
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


APP_NAME = "MoviePosterChoiceQuiz"

# 게임 설정
QUESTIONS_PER_GAME = 10
CHOICE_COUNT = 6
MAX_WRONG_ATTEMPTS = 3

# 포스터 화면 설정
POSTER_WIDTH = 420
POSTER_HEIGHT = 630
GRID_ROWS = 6
GRID_COLS = 5

# 점수 설정
START_SCORE = 1000
WRONG_PENALTY = 300
HINT_PENALTY = 100

# 네트워크 설정
REQUEST_TIMEOUT = 12
MAX_POSTER_LOAD_ATTEMPTS = 80
USER_AGENT = "MoviePosterChoiceQuiz/Final"


def resource_path(filename: str) -> Path:
    """
    개발 중에는 app.py가 있는 폴더에서 파일을 찾는다.
    PyInstaller EXE에서는 임시 압축 해제 폴더(sys._MEIPASS)에서 찾는다.
    """
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / filename

    return Path(__file__).resolve().parent / filename


def get_cache_dir() -> Path:
    """
    포스터 캐시는 EXE 옆이 아닌 사용자 로컬 폴더에 저장한다.

    Windows 예:
    C:\\Users\\사용자명\\AppData\\Local\\MoviePosterChoiceQuiz\\cache
    """
    local_app_data = os.getenv("LOCALAPPDATA")

    if local_app_data:
        cache_dir = Path(local_app_data) / APP_NAME / "cache"
    else:
        cache_dir = Path.home() / f".{APP_NAME}" / "cache"

    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


CSV_PATH = resource_path("poster.csv")
CACHE_DIR = get_cache_dir()


def is_valid_url(url: str) -> bool:
    """HTTP 또는 HTTPS 형식의 주소인지 검사한다."""
    try:
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except ValueError:
        return False


def load_all_movies(csv_path: Path) -> list[dict]:
    """
    poster.csv 전체를 읽어 문제은행을 만든다.

    CSV 원본은 수정하지 않는다.
    객관식 정답이 중복되는 문제를 방지하기 위해 실행 중 다음 행만 제외한다.

    - 제목이 없는 행
    - 포스터 주소가 없는 행
    - 올바른 웹 주소가 아닌 행
    - 이미 등록된 동일 제목
    - 이미 등록된 동일 포스터 주소
    """
    if not csv_path.exists():
        raise FileNotFoundError(
            f"{csv_path.name} 파일을 찾을 수 없습니다.\n"
            "개발 실행 시 app.py와 poster.csv가 같은 폴더에 있어야 합니다."
        )

    movies: list[dict] = []
    seen_titles: set[str] = set()
    seen_posters: set[str] = set()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required_columns = {"title", "poster"}

        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError(
                "poster.csv에는 title, poster 두 컬럼이 필요합니다."
            )

        for source_row, row in enumerate(reader, start=1):
            title = (row.get("title") or "").strip()
            poster_url = (row.get("poster") or "").strip()

            if not title or not poster_url:
                continue

            if not is_valid_url(poster_url):
                continue

            title_key = title.casefold()

            if title_key in seen_titles:
                continue

            if poster_url in seen_posters:
                continue

            seen_titles.add(title_key)
            seen_posters.add(poster_url)

            movies.append(
                {
                    "title": title,
                    "poster": poster_url,
                    "source_row": source_row,
                }
            )

    if len(movies) < CHOICE_COUNT:
        raise RuntimeError(
            f"{CHOICE_COUNT}개의 객관식 보기를 만들 수 있을 만큼 "
            "유효한 영화 데이터가 없습니다."
        )

    return movies


class ResultDialog(QDialog):
    """10문제 종료 후 다시 시작 또는 종료를 선택하는 결과 창."""

    def __init__(
        self,
        total_score: int,
        max_score: int,
        parent: QWidget | None = None,
    ):
        super().__init__(parent)

        self.setWindowTitle("최종 결과")
        self.setModal(True)
        self.setFixedSize(440, 290)

        self.setStyleSheet("""
            QDialog {
                background-color: #181a20;
                color: #f5f5f5;
            }

            QLabel#resultTitle {
                font-size: 26px;
                font-weight: 700;
            }

            QLabel#resultScore {
                font-size: 22px;
                font-weight: 700;
                color: #f0cc64;
            }

            QPushButton {
                min-height: 46px;
                border-radius: 8px;
                padding: 8px 18px;
                font-size: 15px;
                font-weight: 700;
            }

            QPushButton#restartButton {
                background-color: #c89524;
                color: #141414;
            }

            QPushButton#restartButton:hover {
                background-color: #e0ae3d;
            }

            QPushButton#exitButton {
                background-color: #343844;
                color: #ffffff;
                border: 1px solid #666c7a;
            }

            QPushButton#exitButton:hover {
                background-color: #484e5e;
            }
        """)

        layout = QVBoxLayout()
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(18)

        title_label = QLabel("🎬 게임 종료")
        title_label.setObjectName("resultTitle")
        title_label.setAlignment(Qt.AlignCenter)

        score_label = QLabel(
            f"최종 점수\n{total_score:,} / {max_score:,}점"
        )
        score_label.setObjectName("resultScore")
        score_label.setAlignment(Qt.AlignCenter)

        guide_label = QLabel(
            "다시 시작하면 같은 CSV 전체 문제은행에서\n"
            "새로운 영화와 선택지가 무작위로 출제됩니다."
        )
        guide_label.setAlignment(Qt.AlignCenter)
        guide_label.setStyleSheet("color: #aeb2bc;")

        button_row = QHBoxLayout()

        restart_button = QPushButton("다시 시작")
        restart_button.setObjectName("restartButton")
        restart_button.clicked.connect(self.accept)

        exit_button = QPushButton("종료")
        exit_button.setObjectName("exitButton")
        exit_button.clicked.connect(self.reject)

        button_row.addWidget(restart_button)
        button_row.addWidget(exit_button)

        layout.addWidget(title_label)
        layout.addWidget(score_label)
        layout.addWidget(guide_label)
        layout.addLayout(button_row)

        self.setLayout(layout)


class MoviePosterChoiceQuiz(QWidget):
    def __init__(self):
        super().__init__()

        self.movies = load_all_movies(CSV_PATH)

        self.remaining_movies: list[dict] = []
        self.question_number = 0
        self.total_score = 0

        self.current_movie: dict | None = None
        self.current_pixmap: QPixmap | None = None
        self.current_choices: list[str] = []
        self.choice_buttons: list[QPushButton] = []

        self.revealed_tiles: set[int] = set()
        self.wrong_attempts = 0
        self.hint_count = 0
        self.round_score = START_SCORE
        self.round_finished = False

        self.init_ui()
        self.restart_game()

    def init_ui(self) -> None:
        self.setWindowTitle("영화 포스터 퀴즈")
        self.setMinimumSize(980, 930)
        self.resize(1080, 1100)

        self.setStyleSheet("""
            QWidget {
                background-color: #17191f;
                color: #f5f5f5;
                font-family: "Malgun Gothic", Arial;
            }

            QLabel#titleLabel {
                font-size: 28px;
                font-weight: 700;
            }

            QLabel#infoLabel {
                font-size: 15px;
                color: #e8d18a;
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

            QPushButton#hintButton {
                background-color: #755b20;
            }

            QPushButton#hintButton:hover {
                background-color: #96752c;
            }

            QPushButton#nextButton {
                background-color: #b88922;
                color: #151515;
            }

            QPushButton#nextButton:hover {
                background-color: #d3a438;
            }
        """)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(28, 16, 28, 18)
        main_layout.setSpacing(9)

        title_label = QLabel("🎬 영화 포스터 퀴즈")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignCenter)

        self.info_label = QLabel()
        self.info_label.setObjectName("infoLabel")
        self.info_label.setAlignment(Qt.AlignCenter)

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

        # 선택지 6개를 2열 × 3행으로 배치
        for index in range(CHOICE_COUNT):
            button = QPushButton()
            button.setMinimumHeight(54)
            button.clicked.connect(
                lambda checked=False, i=index: self.select_choice(i)
            )

            self.choice_buttons.append(button)
            choices_layout.addWidget(
                button,
                index // 2,
                index % 2,
            )

        control_row = QHBoxLayout()

        self.hint_button = QPushButton(
            "힌트: 조각 1개 더 보기 (-100점)"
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
            f"문제은행: poster.csv 전체 유효 영화 "
            f"{len(self.movies):,}개 · 한 게임 {QUESTIONS_PER_GAME}문제"
        )
        self.data_label.setAlignment(Qt.AlignCenter)
        self.data_label.setStyleSheet(
            "color: #9297a3; font-size: 12px;"
        )

        main_layout.addWidget(title_label)
        main_layout.addWidget(self.info_label)
        main_layout.addLayout(poster_row)
        main_layout.addWidget(self.status_label)
        main_layout.addLayout(choices_layout)
        main_layout.addLayout(control_row)
        main_layout.addWidget(self.data_label)

        self.setLayout(main_layout)

    def restart_game(self) -> None:
        """최종 결과 창의 다시 시작 버튼에서 호출된다."""
        self.remaining_movies = self.movies.copy()
        random.shuffle(self.remaining_movies)

        self.question_number = 0
        self.total_score = 0

        self.start_next_question()

    def start_next_question(self) -> None:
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
                "인터넷 연결, 보안 프로그램 또는 SSL 환경을 확인해 주세요.",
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

        first_tile = random.randrange(GRID_ROWS * GRID_COLS)
        self.revealed_tiles.add(first_tile)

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
            "포스터 조각을 보고 6개 보기 중 정답을 선택하세요. "
            "오답을 고르면 조각이 하나 더 공개됩니다."
        )

        self.render_masked_poster()
        self.update_info()

    def pick_working_movie(self) -> tuple[dict | None, QPixmap | None]:
        """
        포스터 다운로드가 실패한 CSV 행은 삭제하지 않고
        현재 게임에서만 건너뛴다.
        """
        attempts = 0

        while self.remaining_movies and attempts < MAX_POSTER_LOAD_ATTEMPTS:
            movie = self.remaining_movies.pop()
            attempts += 1

            pixmap = self.load_poster(movie["poster"])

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

        wrong_titles = random.sample(
            distractor_pool,
            CHOICE_COUNT - 1,
        )

        self.current_choices = wrong_titles + [correct_title]
        random.shuffle(self.current_choices)

    def load_poster(self, poster_url: str) -> QPixmap | None:
        """
        CSV의 주소는 수정하지 않는다.
        메모리에서만 original 주소를 w500으로 바꿔 다운로드한다.
        """
        download_url = poster_url.replace(
            "/t/p/original/",
            "/t/p/w500/",
        )

        filename = (
            hashlib.sha1(download_url.encode("utf-8")).hexdigest()
            + ".jpg"
        )
        cache_path = CACHE_DIR / filename

        if cache_path.exists():
            cached_pixmap = QPixmap(str(cache_path))

            if not cached_pixmap.isNull():
                return cached_pixmap

            cache_path.unlink(missing_ok=True)

        try:
            response = requests.get(
                download_url,
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": USER_AGENT},
                verify=certifi.where(),
            )
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")

            if "image" not in content_type.casefold():
                return None

            pixmap = QPixmap()

            if not pixmap.loadFromData(response.content):
                return None

            try:
                cache_path.write_bytes(response.content)
            except OSError as error:
                print(f"[캐시 저장 실패] {cache_path}: {error}")

            return pixmap

        except requests.RequestException as error:
            print(f"[포스터 다운로드 실패] {download_url}: {error}")
            return None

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

        tile_width = POSTER_WIDTH / GRID_COLS
        tile_height = POSTER_HEIGHT / GRID_ROWS

        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                tile_index = row * GRID_COLS + col

                x1 = round(col * tile_width)
                y1 = round(row * tile_height)
                x2 = round((col + 1) * tile_width)
                y2 = round((row + 1) * tile_height)

                width = x2 - x1
                height = y2 - y1

                if tile_index in self.revealed_tiles:
                    piece = self.current_pixmap.copy(
                        x1,
                        y1,
                        width,
                        height,
                    )
                    painter.drawPixmap(x1, y1, piece)
                else:
                    painter.fillRect(
                        x1,
                        y1,
                        width,
                        height,
                        QColor("#30343f"),
                    )
                    painter.setPen(QPen(QColor("#5d6370"), 1))
                    painter.drawRect(x1, y1, width, height)
                    painter.setPen(QColor("#818794"))
                    painter.setFont(QFont("", 15, QFont.Bold))
                    painter.drawText(
                        x1,
                        y1,
                        width,
                        height,
                        Qt.AlignCenter,
                        "?",
                    )

        painter.end()
        self.poster_label.setPixmap(canvas)

    def reveal_random_tile(self) -> bool:
        total_tiles = GRID_ROWS * GRID_COLS

        hidden_tiles = [
            index
            for index in range(total_tiles)
            if index not in self.revealed_tiles
        ]

        if not hidden_tiles:
            self.hint_button.setEnabled(False)
            return False

        self.revealed_tiles.add(random.choice(hidden_tiles))
        self.render_masked_poster()

        if len(self.revealed_tiles) >= total_tiles:
            self.hint_button.setEnabled(False)

        return True

    def use_hint(self) -> None:
        if self.round_finished:
            return

        if self.reveal_random_tile():
            self.hint_count += 1
            self.round_score = max(
                0,
                self.round_score - HINT_PENALTY,
            )

            self.status_label.setText(
                "힌트로 무작위 조각 1개를 공개했습니다. "
                f"현재 획득 가능 점수: {self.round_score}점"
            )
            self.update_info()

    def select_choice(self, index: int) -> None:
        if self.round_finished or self.current_movie is None:
            return

        selected_title = self.current_choices[index]
        selected_button = self.choice_buttons[index]
        correct_title = self.current_movie["title"]

        if selected_title.casefold() == correct_title.casefold():
            self.total_score += self.round_score
            self.set_correct_button_style(selected_button)

            self.finish_round(
                f"정답입니다! 이번 문제 {self.round_score}점 획득 · "
                f"정답: {correct_title}"
            )
            return

        self.wrong_attempts += 1
        self.round_score = max(
            0,
            self.round_score - WRONG_PENALTY,
        )

        selected_button.setEnabled(False)
        self.set_wrong_button_style(selected_button)

        # 오답마다 조각 1개 자동 공개
        self.reveal_random_tile()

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
            f"남은 선택 기회: {remaining}번 · "
            f"현재 획득 가능 점수: {self.round_score}점"
        )
        self.update_info()

    def finish_round(self, message: str) -> None:
        self.round_finished = True

        if self.current_pixmap is not None:
            self.poster_label.setPixmap(self.current_pixmap)

        for button in self.choice_buttons:
            button.setEnabled(False)

        self.hint_button.setEnabled(False)
        self.next_button.setEnabled(True)

        if self.question_number >= QUESTIONS_PER_GAME:
            self.next_button.setText("최종 결과 보기")
        else:
            self.next_button.setText("다음 문제")

        self.status_label.setText(message)
        self.update_info()

    def highlight_correct_choice(self) -> None:
        if self.current_movie is None:
            return

        correct_title = self.current_movie["title"]

        for index, title in enumerate(self.current_choices):
            if title.casefold() == correct_title.casefold():
                self.set_correct_button_style(
                    self.choice_buttons[index]
                )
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
            f"문제 {self.question_number} / {QUESTIONS_PER_GAME}"
            f"   |   총점 {self.total_score:,}점"
            f"   |   현재 문제 {self.round_score}점"
            f"   |   오답 {self.wrong_attempts} / {MAX_WRONG_ATTEMPTS}"
            f"   |   공개 조각 {len(self.revealed_tiles)}개"
        )

    def show_final_result(self) -> None:
        max_score = QUESTIONS_PER_GAME * START_SCORE

        result_dialog = ResultDialog(
            total_score=self.total_score,
            max_score=max_score,
            parent=self,
        )

        result = result_dialog.exec()

        if result == QDialog.Accepted:
            self.restart_game()
        else:
            QApplication.quit()


def main() -> None:
    app = QApplication(sys.argv)

    try:
        window = MoviePosterChoiceQuiz()
    except Exception as error:
        QMessageBox.critical(
            None,
            "실행 오류",
            str(error),
        )
        sys.exit(1)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
