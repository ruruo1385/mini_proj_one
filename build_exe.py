from __future__ import annotations

import importlib.util
import os
import shutil
import ssl
import subprocess
import sys
from pathlib import Path


APP_NAME = "MoviePosterQuiz"
PROJECT_DIR = Path(__file__).resolve().parent
PYTHON_PREFIX = Path(sys.prefix)


def find_extension_module(module_name: str) -> Path:
    spec = importlib.util.find_spec(module_name)

    if spec is None or not spec.origin:
        raise RuntimeError(f"Cannot find module: {module_name}")

    path = Path(spec.origin)

    if not path.exists():
        raise RuntimeError(f"Module file does not exist: {path}")

    return path


def find_conda_dlls() -> list[Path]:
    """
    Conda 환경의 OpenSSL 관련 DLL을 자동 탐색한다.
    Python 3.13과 OpenSSL 패키지 버전에 따라 파일명이 달라질 수 있으므로
    특정 DLL 이름을 하드코딩하지 않는다.
    """
    search_dirs = [
        PYTHON_PREFIX / "Library" / "bin",
        PYTHON_PREFIX / "DLLs",
        PYTHON_PREFIX,
    ]

    patterns = [
        "libssl*.dll",
        "libcrypto*.dll",
        "openssl*.dll",
        "libffi*.dll",
        "zlib*.dll",
    ]

    found: dict[str, Path] = {}

    for folder in search_dirs:
        if not folder.exists():
            continue

        for pattern in patterns:
            for file_path in folder.glob(pattern):
                found[file_path.name.casefold()] = file_path

    return sorted(found.values(), key=lambda path: path.name.casefold())


def add_binary_argument(
    args: list[str],
    source: Path,
    destination: str = ".",
) -> None:
    args.extend(
        [
            "--add-binary",
            f"{source}{os.pathsep}{destination}",
        ]
    )


def add_data_argument(
    args: list[str],
    source: Path,
    destination: str = ".",
) -> None:
    args.extend(
        [
            "--add-data",
            f"{source}{os.pathsep}{destination}",
        ]
    )


def main() -> None:
    os.chdir(PROJECT_DIR)

    app_path = PROJECT_DIR / "app.py"
    csv_path = PROJECT_DIR / "poster.csv"

    if not app_path.exists():
        raise FileNotFoundError(f"app.py was not found: {app_path}")

    if not csv_path.exists():
        raise FileNotFoundError(f"poster.csv was not found: {csv_path}")

    print("=" * 64)
    print("MoviePosterQuiz final EXE build")
    print("=" * 64)
    print(f"Python       : {sys.executable}")
    print(f"Python prefix: {sys.prefix}")
    print(f"OpenSSL      : {ssl.OPENSSL_VERSION}")
    print()

    ssl_pyd = find_extension_module("_ssl")
    hashlib_pyd = find_extension_module("_hashlib")
    conda_dlls = find_conda_dlls()

    ssl_dlls = [
        path
        for path in conda_dlls
        if "ssl" in path.name.casefold()
        or "crypto" in path.name.casefold()
    ]

    if not ssl_dlls:
        raise RuntimeError(
            "No OpenSSL DLL was found under the Conda environment.\n"
            f"Checked: {PYTHON_PREFIX / 'Library' / 'bin'}\n"
            "Check README.md and repair the OpenSSL packages."
        )

    print(f"_ssl module : {ssl_pyd}")
    print(f"_hashlib    : {hashlib_pyd}")
    print("Included Conda DLLs:")

    for dll_path in conda_dlls:
        print(f"  - {dll_path}")

    print()

    for folder_name in ("build", "dist"):
        folder = PROJECT_DIR / folder_name

        if folder.exists():
            shutil.rmtree(folder)

    spec_path = PROJECT_DIR / f"{APP_NAME}.spec"

    if spec_path.exists():
        spec_path.unlink()

    args = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--noupx",
        "--paths",
        str(PROJECT_DIR),
        "--name",
        APP_NAME,
        "--hidden-import",
        "ssl",
        "--hidden-import",
        "_ssl",
        "--hidden-import",
        "_hashlib",
        "--collect-all",
        "certifi",
        "--collect-all",
        "requests",
        "--collect-all",
        "urllib3",
        "--collect-all",
        "charset_normalizer",
        "--collect-all",
        "idna",
        "--exclude-module",
        "PyQt5",
        "--exclude-module",
        "PyQt6",
        "--exclude-module",
        "PySide2",
    ]

    add_data_argument(args, csv_path)
    add_binary_argument(args, ssl_pyd)
    add_binary_argument(args, hashlib_pyd)

    for dll_path in conda_dlls:
        add_binary_argument(args, dll_path)

    args.append(str(app_path))

    print("Starting PyInstaller...")
    subprocess.run(args, check=True)

    exe_path = PROJECT_DIR / "dist" / f"{APP_NAME}.exe"

    if not exe_path.exists():
        raise RuntimeError(
            f"Build completed but EXE was not found: {exe_path}"
        )

    print()
    print("=" * 64)
    print("BUILD COMPLETE")
    print(exe_path)
    print("=" * 64)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print()
        print("=" * 64)
        print("BUILD FAILED")
        print(error)
        print("=" * 64)
        raise
