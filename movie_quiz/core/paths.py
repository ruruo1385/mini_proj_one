from __future__ import annotations

import os
import sys
from pathlib import Path

from movie_quiz.core.config import APP_NAME


def resource_path(filename: str) -> Path:
    """개발 실행과 PyInstaller EXE 실행에서 공통으로 리소스 경로를 찾는다."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / filename

    return Path(__file__).resolve().parents[2] / filename


def get_cache_dir() -> Path:
    """포스터 캐시 폴더를 생성하고 반환한다."""
    local_app_data = os.getenv("LOCALAPPDATA")

    if local_app_data:
        cache_dir = Path(local_app_data) / APP_NAME / "cache"
    else:
        cache_dir = Path.home() / f".{APP_NAME}" / "cache"

    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


CSV_PATH = resource_path("poster.csv")
CACHE_DIR = get_cache_dir()
