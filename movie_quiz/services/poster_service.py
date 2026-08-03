from __future__ import annotations

import hashlib
from pathlib import Path

import certifi
import requests
from PySide6.QtGui import QPixmap

from movie_quiz.core.config import REQUEST_TIMEOUT, USER_AGENT


class PosterService:
    """포스터 HTTPS 다운로드와 로컬 캐시를 담당한다."""

    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir

    def load_poster(self, poster_url: str) -> QPixmap | None:
        download_url = poster_url.replace("/t/p/original/", "/t/p/w500/")
        filename = hashlib.sha1(download_url.encode("utf-8")).hexdigest() + ".jpg"
        cache_path = self.cache_dir / filename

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
