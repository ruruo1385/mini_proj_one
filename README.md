# MoviePosterQuiz Feature Final

영화 포스터의 일부 조각만 보고 6개의 영화 제목 중 정답을 선택하는 PySide6 GUI 게임입니다.

이번 최종본에 반영된 핵심 기능:

- 실행 직후 난이도 선택 화면
- 쉬움: 4 × 5 조각
- 보통: 7 × 8 조각
- 어려움: 10 × 12 조각
- 문항별 제한시간 30초
- 포스터 로딩이 끝난 뒤 타이머 시작
- 10초 이하 주황색, 5초 이하 빨간색 타이머
- 시간 초과 시 해당 문제 0점
- 첫 공개 조각·힌트·첫 오답은 제목 예상 영역 우선 회피
- 두 번째 오답부터 제목 영역도 공개 가능
- 최종 결과에 정답 수, 시간 초과, 힌트 수, 평균 정답 시간 표시
- 메인 창 초기 크기 `self.resize(1080, 1100)`
- 팀 기능 분담을 고려한 모듈형 파일 구조
- SSL을 포함한 단일 EXE 빌드 지원

---

# A. 최종 폴더 구조

```text
MoviePosterQuiz_FEATURE_FINAL
├─ app.py
├─ poster.csv
├─ build_exe.py
├─ build_exe.bat
├─ README.md
├─ PPT_GUIDE.md
├─ TEAM_FEATURE_DIVISION.md
├─ requirements.txt
├─ .gitignore
└─ movie_quiz
   ├─ __init__.py
   ├─ core
   │  ├─ __init__.py
   │  ├─ config.py
   │  └─ paths.py
   ├─ data
   │  ├─ __init__.py
   │  └─ movie_repository.py
   ├─ features
   │  ├─ __init__.py
   │  ├─ difficulty.py
   │  ├─ poster_tiles.py
   │  └─ question_timer.py
   ├─ services
   │  ├─ __init__.py
   │  └─ poster_service.py
   └─ ui
      ├─ __init__.py
      ├─ difficulty_dialog.py
      ├─ game_window.py
      └─ result_dialog.py
```

---

# B. 파일별 역할

## `app.py`

프로그램 시작점입니다.

```text
QApplication 생성
→ 난이도 선택창 실행
→ 선택한 난이도 전달
→ 메인 게임창 실행
```

## `movie_quiz/core/config.py`

문제 수, 제한시간, 포스터 크기, 점수와 같은 공통 설정을 관리합니다.

## `movie_quiz/core/paths.py`

개발 실행과 EXE 실행에서 `poster.csv`와 캐시 폴더를 올바르게 찾습니다.

## `movie_quiz/features/difficulty.py`

난이도별 격자를 정의합니다.

```text
쉬움: 4 × 5
보통: 7 × 8
어려움: 10 × 12
```

## `movie_quiz/features/question_timer.py`

PySide6 `QTimer`를 이용해 30초 제한시간을 관리합니다.

## `movie_quiz/features/poster_tiles.py`

- 제목 위험 영역 계산
- 아직 숨겨진 조각 계산
- 중복 없는 랜덤 조각 선택
- 안전 영역이 부족하면 전체 영역에서 보충

## `movie_quiz/data/movie_repository.py`

CSV 전체를 읽고 유효한 영화 목록을 만듭니다.

## `movie_quiz/services/poster_service.py`

포스터 HTTPS 다운로드와 캐시 저장을 담당합니다.

## `movie_quiz/ui/difficulty_dialog.py`

게임 시작 전 난이도 선택 화면입니다.

## `movie_quiz/ui/game_window.py`

게임 상태, 점수, 포스터, 선택지, 타이머를 통합합니다.

## `movie_quiz/ui/result_dialog.py`

10문제 종료 후 최종 통계를 보여줍니다.

## `build_exe.py`

PyInstaller 빌드에서 SSL 확장 모듈과 Anaconda OpenSSL DLL을 포함합니다.

---

# C. 기준 개발환경

```text
운영체제: Windows
개발도구: Visual Studio Code
Python 관리: Anaconda
Conda 환경: myenv
Python 버전: 3.13.14
Python 실행파일:
C:\ProgramData\anaconda3\envs\myenv\python.exe
```

이 프로젝트는 수업에서 사용한 `myenv` 환경을 기준으로 작성했습니다.

---

# D. 압축 해제 위치

권장 경로:

```text
C:\Users\kccistc\Desktop\workspace\MoviePosterQuiz_FEATURE_FINAL
```

압축 해제 후 다음 항목이 바로 보여야 합니다.

```text
app.py
poster.csv
movie_quiz
build_exe.bat
README.md
```

폴더 안에 동일한 폴더가 한 번 더 들어간 이중 압축 구조는 피하는 것이 좋습니다.

---

# E. VS Code에서 프로젝트 열기

1. VS Code 실행
2. `파일`
3. `폴더 열기`
4. 다음 폴더 선택

```text
C:\Users\kccistc\Desktop\workspace\MoviePosterQuiz_FEATURE_FINAL
```

`app.py`만 단독으로 열지 말고 프로젝트 폴더 전체를 여세요.

---

# F. Python 인터프리터 선택

```text
Ctrl + Shift + P
→ Python: Select Interpreter
```

다음 환경을 선택합니다.

```text
Python 3.13.14 ('myenv': conda)
```

목록에 없다면:

```text
Enter interpreter path
→ Find
```

다음 파일을 선택합니다.

```text
C:\ProgramData\anaconda3\envs\myenv\python.exe
```

---

# G. 터미널 위치 확인

VS Code에서:

```text
터미널 → 새 터미널
```

현재 위치 확인:

```powershell
pwd
```

정상 예:

```text
C:\Users\kccistc\Desktop\workspace\MoviePosterQuiz_FEATURE_FINAL
```

다른 위치라면:

```powershell
cd C:\Users\kccistc\Desktop\workspace\MoviePosterQuiz_FEATURE_FINAL
```

---

# H. Python 경로와 버전 확인

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" --version
```

정상 결과 예:

```text
Python 3.13.14
```

실제 Python 경로:

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -c "import sys; print(sys.executable)"
```

정상 결과:

```text
C:\ProgramData\anaconda3\envs\myenv\python.exe
```

---

# I. 필요한 패키지 확인

## PySide6

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -c "from PySide6.QtCore import Qt; print('PySide6 정상')"
```

## requests

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -c "import requests; print('requests 정상')"
```

## certifi

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -c "import certifi; print(certifi.where())"
```

## SSL

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -c "import ssl; print(ssl.OPENSSL_VERSION)"
```

---

# J. 패키지가 없을 때 설치

## requests와 certifi

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -m pip install requests certifi
```

## PySide6

```powershell
& "C:\ProgramData\anaconda3\Scripts\conda.exe" install -p "C:\ProgramData\anaconda3\envs\myenv" -c conda-forge pyside6 -y
```

## SSL 관련 패키지

```powershell
& "C:\ProgramData\anaconda3\Scripts\conda.exe" install -p "C:\ProgramData\anaconda3\envs\myenv" -c conda-forge openssl ca-certificates certifi requests -y
```

`C:\ProgramData` 환경은 PC 설정에 따라 관리자 권한이 필요할 수 있습니다.

---

# K. 개발 상태 실행

프로젝트 폴더의 VS Code 터미널에서:

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" app.py
```

정상 진행:

```text
난이도 선택창
→ 난이도 클릭
→ 포스터 로딩
→ 30초 타이머 시작
→ 문제 진행
```

---

# L. 난이도 동작

| 난이도 | 행 × 열 | 전체 조각 |
|---|---:|---:|
| 쉬움 | 4 × 5 | 20 |
| 보통 | 7 × 8 | 56 |
| 어려움 | 10 × 12 | 120 |

모든 난이도에서 첫 공개 조각은 1개입니다.

난이도가 높아질수록 한 조각이 보여주는 포스터 면적이 작아집니다.

---

# M. 제한시간 동작

문항별 제한시간:

```text
30초
```

포스터 다운로드와 화면 구성이 끝난 뒤 타이머가 시작됩니다.

```text
30~11초: 기본 색상
10~6초: 주황색
5~0초: 빨간색
```

0초가 되면:

```text
해당 문제 0점
선택지 비활성화
정답 초록색 표시
전체 포스터 공개
다음 문제 버튼 활성화
```

---

# N. 제목 예상 영역 회피

실제 OCR로 제목 글자를 검출하는 방식은 아닙니다.

다음 영역을 제목 위험 구역으로 추정합니다.

```text
포스터 하단 약 25%
하단 바로 위 행의 중앙 부분
```

회피 적용:

```text
첫 공개 조각
힌트 조각
첫 번째 오답 조각
```

두 번째 오답부터는 제목 영역도 단서로 나올 수 있습니다.

안전 영역이 모두 공개되면 남은 전체 숨김 영역에서 선택합니다.

---

# O. 점수 규칙

| 행동 | 점수 |
|---|---:|
| 문제 시작 | 1,000점 |
| 오답 1회 | -300점 |
| 힌트 1회 | -100점 |
| 세 번째 오답 | 0점 |
| 시간 초과 | 0점 |

한 게임 최대 점수:

```text
10,000점
```

---

# P. 결과 화면

10문제 종료 후 다음 내용을 표시합니다.

```text
선택한 난이도
최종 점수
정답 수
시간 초과 수
힌트 사용 횟수
평균 정답 시간
```

`난이도 유지 후 다시 시작`을 누르면 같은 난이도로 새 게임을 시작합니다.

---

# Q. 포스터 캐시

저장 위치:

```text
C:\Users\사용자명\AppData\Local\MoviePosterChoiceQuiz\cache
```

동작:

```text
캐시 있음 → 저장 이미지 사용
캐시 없음 → HTTPS 다운로드 후 저장
```

캐시를 초기화하려면 위 폴더 안의 이미지 파일을 삭제합니다.

---

# R. CSV 처리 방식

필수 컬럼:

```text
title
poster
```

실행 중 제외:

```text
빈 제목
빈 포스터 URL
잘못된 HTTP/HTTPS 주소
중복 제목
중복 포스터 URL
```

CSV 원본은 수정하지 않습니다.

---

# S. 메인 창 크기

다음 파일:

```text
movie_quiz/ui/game_window.py
```

`init_ui()` 내부:

```python
self.setMinimumSize(980, 1000)
self.resize(1080, 1100)
```

사용자 요청에 따라 초기 창 크기를 `1080 × 1100`으로 설정했습니다.

---

# T. 팀 기능별 파일 구조

자세한 내용:

```text
TEAM_FEATURE_DIVISION.md
```

분담 예:

```text
팀원 A:
난이도 / 타이머 / 시작·결과 UI

팀원 B:
CSV / 포스터 다운로드 / 캐시 / 조각·제목 회피

공통:
게임 통합 / 점수 / EXE 빌드
```

---

# U. EXE 빌드 전 확인

먼저 개발 상태 실행이 정상이어야 합니다.

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" app.py
```

확인 항목:

```text
난이도 선택
세 난이도의 격자 변화
30초 타이머
시간 초과
힌트
오답
정답
최종 결과
```

---

# V. EXE 생성

프로젝트 폴더에서 `build_exe.bat`을 더블클릭하거나:

```powershell
.\build_exe.bat
```

생성 위치:

```text
dist\MoviePosterQuiz.exe
```

---

# W. 다른 PC 배포

전달 파일:

```text
dist\MoviePosterQuiz.exe
```

받는 PC에 필요하지 않은 것:

```text
Python
Anaconda
VS Code
PySide6
requests
poster.csv
```

필요한 조건:

```text
Windows
인터넷 연결
HTTPS 접근 허용
보안 프로그램의 실행 허용
```

---

# X. 에러별 해결방법

## 1. `can't open file ... app.py`

원인:

```text
터미널의 현재 폴더가 프로젝트 폴더가 아님
```

해결:

```powershell
cd C:\Users\kccistc\Desktop\workspace\MoviePosterQuiz_FEATURE_FINAL
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" app.py
```

## 2. `No module named PySide6`

```powershell
& "C:\ProgramData\anaconda3\Scripts\conda.exe" install -p "C:\ProgramData\anaconda3\envs\myenv" -c conda-forge pyside6 -y
```

## 3. `No module named requests`

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -m pip install requests certifi
```

## 4. `DLL load failed while importing QtCore`

먼저 확인:

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -c "from PySide6.QtCore import Qt; print('QtCore 정상')"
```

실패하면 재설치:

```powershell
& "C:\ProgramData\anaconda3\Scripts\conda.exe" install -p "C:\ProgramData\anaconda3\envs\myenv" -c conda-forge --force-reinstall pyside6 -y
```

## 5. `conda` 명령을 인식하지 못함

전체 경로 사용:

```text
C:\ProgramData\anaconda3\Scripts\conda.exe
```

## 6. `poster.csv 파일을 찾을 수 없습니다`

다음 항목이 같은 프로젝트 최상위 폴더에 있어야 합니다.

```text
app.py
poster.csv
movie_quiz 폴더
```

## 7. `No module named movie_quiz`

원인:

```text
app.py만 따로 옮겼거나 movie_quiz 폴더가 누락됨
```

해결:

```text
ZIP 전체를 압축 해제하고 폴더 구조를 그대로 유지
```

## 8. 포스터를 불러오지 못함

가능한 원인:

```text
인터넷 연결 끊김
image.tmdb.org 차단
기관 방화벽
SSL 인증서 문제
일부 포스터 URL 오류
```

확인:

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -c "import ssl, requests, certifi; print(ssl.OPENSSL_VERSION); print(certifi.where())"
```

## 9. 타이머가 포스터 로딩 중 줄어듦

최종 코드에서는 포스터 로딩과 UI 구성이 끝난 뒤 다음을 실행합니다.

```python
self.question_timer.start()
```

이전 버전의 `game_window.py`와 섞이지 않았는지 확인하세요.

## 10. 시간이 0초인데 선택이 가능함

최종 코드에서는 `handle_timeout()`이 `finish_round()`를 호출하여 선택지를 비활성화합니다.

다른 버전과 파일을 혼합하지 마세요.

## 11. 어려움에서 물음표가 겹치거나 너무 큼

최종 코드는 조각 높이에 따라 글꼴 크기를 자동 조절합니다.

```python
font_size = max(7, min(15, int(tile_height * 0.28)))
```

## 12. 힌트에서 같은 조각이 다시 나옴

`revealed_tiles`를 `set`으로 저장하고 숨겨진 조각에서만 선택합니다.

`movie_quiz/features/poster_tiles.py`가 누락되지 않았는지 확인하세요.

## 13. 첫 조각에서 제목이 보임

제목 영역 회피는 OCR이 아닌 규칙 기반 추정입니다.

제목이 포스터 상단이나 중앙에 있는 경우까지 100% 피할 수는 없습니다.

현재 기능은 하단 제목 노출 빈도를 낮추는 방식입니다.

## 14. BAT 실행 시 한글이 깨지고 `--onefile` 오류

최종 `build_exe.bat`은 영문 ASCII와 Windows CRLF 방식으로 저장했습니다.

과거의 다른 BAT 파일을 섞어 사용하지 마세요.

## 15. EXE에서 SSL 모듈 오류

오류:

```text
Can't connect to HTTPS URL because the SSL module is not available.
```

최종 `build_exe.py`는 다음 항목을 포함합니다.

```text
_ssl.pyd
_hashlib.pyd
libssl DLL
libcrypto DLL
certifi
requests
urllib3
```

기존 `build`, `dist`, `MoviePosterQuiz.spec`를 삭제한 뒤 다시 빌드하세요.

## 16. EXE가 실행되자마자 종료됨

`--windowed` EXE는 콘솔 오류가 보이지 않습니다.

먼저 개발 상태로 실행해 오류를 확인합니다.

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" app.py
```

필요하면 `build_exe.py`에서 `--windowed`를 임시로 제거해 콘솔 빌드를 만들 수 있습니다.

## 17. Windows Defender 또는 SmartScreen 경고

직접 만든 서명되지 않은 EXE에서 나타날 수 있습니다.

교육기관이나 회사 PC의 보안 정책은 우회하지 마세요.

## 18. `PermissionError` 또는 ProgramData 접근 거부

`myenv`가 `C:\ProgramData`에 있어 패키지 설치에 관리자 권한이 필요할 수 있습니다.

PowerShell 또는 Anaconda Prompt를 관리자 권한으로 실행하거나 관리자에게 요청하세요.

## 19. `PyInstaller`을 찾을 수 없음

다음 명령으로 지정된 Python 환경에 설치합니다.

```powershell
& "C:\ProgramData\anaconda3\envs\myenv\python.exe" -m pip install pyinstaller pyinstaller-hooks-contrib
```

## 20. EXE 빌드에서 OpenSSL DLL을 찾지 못함

먼저 SSL 패키지를 복구합니다.

```powershell
& "C:\ProgramData\anaconda3\Scripts\conda.exe" install -p "C:\ProgramData\anaconda3\envs\myenv" -c conda-forge openssl ca-certificates certifi -y
```

그다음 `build_exe.bat`을 다시 실행합니다.

---

# Y. 발표용 트러블 슈팅

교수님 발표에서는 단순 환경 실수보다 프로젝트 설계와 배포 과정의 문제를 중심으로 설명합니다.

## 객관식 전환

```text
직접 입력은 영어 제목과 오타 판정이 복잡함
→ 6지선다 방식으로 전환
```

## 난이도 설계

```text
한 가지 격자만 사용하면 반복 플레이 변화가 부족함
→ 4×5, 7×8, 10×12 난이도 선택 추가
```

## 같은 조각 중복 공개

```text
단순 랜덤은 이미 공개한 조각을 다시 선택할 수 있음
→ set과 숨김 조각 목록을 사용
```

## 제목 노출 완화

```text
첫 조각에서 제목이 보이면 게임이 지나치게 쉬워짐
→ 하단과 중앙 하단을 제목 위험 영역으로 추정해 회피
```

## 네트워크 지연과 타이머 공정성

```text
포스터 다운로드 시간까지 30초에 포함되면 불공정함
→ 포스터 로딩 완료 후 타이머 시작
```

## EXE SSL 누락

```text
VS Code에서는 정상 실행됐지만 EXE에서 HTTPS 다운로드 실패
→ SSL 확장 모듈과 OpenSSL DLL을 빌드에 포함
```

---

# Z. 최종 실행 순서

```text
1. ZIP 전체 압축 해제
2. VS Code에서 최상위 프로젝트 폴더 열기
3. myenv Python 선택
4. 필요한 패키지 확인
5. app.py 실행
6. 쉬움·보통·어려움 각각 테스트
7. 제한시간과 시간 초과 테스트
8. 제목 영역 회피와 힌트 테스트
9. build_exe.bat 실행
10. dist\MoviePosterQuiz.exe 실행
11. 다른 Windows PC에서 배포 테스트
```
