from __future__ import annotations

import csv
from pathlib import Path
from urllib.parse import urlparse

from movie_quiz.core.config import CHOICE_COUNT


def is_valid_url(url: str) -> bool:
    try:
        parsed = urlparse(url)
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except ValueError:
        return False


def load_all_movies(csv_path: Path) -> list[dict]:
    """CSV 전체를 읽고 유효한 영화만 문제은행에 저장한다."""
    if not csv_path.exists():
        raise FileNotFoundError(
            f"{csv_path.name} 파일을 찾을 수 없습니다.\n"
            "app.py와 poster.csv가 같은 프로젝트 안에 있는지 확인하세요."
        )

    movies: list[dict] = []
    seen_titles: set[str] = set()
    seen_posters: set[str] = set()

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required_columns = {"title", "poster"}

        if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
            raise ValueError("poster.csv에는 title, poster 컬럼이 필요합니다.")

        for source_row, row in enumerate(reader, start=1):
            title = (row.get("title") or "").strip()
            poster_url = (row.get("poster") or "").strip()

            if not title or not poster_url:
                continue
            if not is_valid_url(poster_url):
                continue

            title_key = title.casefold()

            if title_key in seen_titles or poster_url in seen_posters:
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
            f"{CHOICE_COUNT}개의 보기를 만들 수 있을 만큼 "
            "유효한 영화 데이터가 없습니다."
        )

    return movies
