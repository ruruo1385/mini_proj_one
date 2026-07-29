# 영화 포스터 조각 맞추기 게임

첨부된 `poster.csv`를 수정하지 않고 그대로 읽어 사용하는 PySide6 객관식 게임입니다.

## 최종 게임 규칙

1. `poster.csv`의 현재 행 순서를 인기순위로 간주합니다.
2. 제목과 포스터 주소가 유효한 고유 영화 500개를 메모리로 읽습니다.
3. 한 게임에서 10개 영화를 무작위로 출제합니다.
4. 포스터는 6행 × 5열, 총 30조각으로 가립니다.
5. 문제 시작 시 무작위 조각 1개만 공개합니다.
6. 정답 1개와 CSV 내부의 무작위 오답 3개로 객관식 보기 4개를 만듭니다.
7. 오답을 선택하면 해당 버튼이 비활성화되고 포스터 조각 1개가 추가 공개됩니다.
8. 세 번째 선택까지 정답을 맞히지 못하면 0점 처리하고 정답과 전체 포스터를 공개합니다.
9. 힌트 버튼을 누르면 무작위 조각 1개를 추가 공개하고 100점을 차감합니다.

## 점수 규칙

- 문제 시작: 1,000점
- 오답 1회: 300점 차감
- 힌트 1회: 100점 차감
- 세 번째 오답: 해당 문제 0점
- 한 게임: 10문제, 최대 10,000점

## 폴더 구조

```text
movie_poster_choice_quiz
├─ app.py
├─ poster.csv
├─ requirements.txt
├─ README.md
├─ .gitignore
└─ cache
   └─ .gitkeep
```

`poster.csv`는 원본 그대로 유지합니다. 프로그램은 CSV를 읽기만 하며 저장하거나 수정하지 않습니다.

## 현재 사용자 경로 기준 설치

프로젝트 폴더를 다음 위치에 둡니다.

```text
C:\Users\kccistc\Desktop\workspace\movie_poster_choice_quiz
```

VS Code에서 `movie_poster_choice_quiz` 폴더 자체를 엽니다.

VS Code 메뉴:

```text
파일 → 폴더 열기
```

VS Code 터미널을 열고 현재 위치가 다음인지 확인합니다.

```text
PS C:\Users\kccistc\Desktop\workspace\movie_poster_choice_quiz>
```

### 처음 한 번만 실행

다음 명령을 한 줄씩 입력합니다. `powershell`이나 `bash`라는 글자는 입력하지 않습니다.

```powershell
python -m venv .venv
```

PowerShell 가상환경 실행:

```powershell
.venv\Scripts\Activate.ps1
```

실행 정책 오류가 발생할 때만:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

필요한 패키지 설치:

```powershell
python -m pip install -r requirements.txt
```

게임 실행:

```powershell
python app.py
```

### 다음 날 다시 실행

가상환경을 다시 만드는 것이 아닙니다. 아래 두 줄만 입력합니다.

```powershell
.venv\Scripts\Activate.ps1
python app.py
```

## 인터넷과 cache 폴더

포스터 주소가 인터넷 URL이므로 첫 실행에는 인터넷 연결이 필요합니다.

게임에서 사용한 포스터는 자동으로 `cache` 폴더에 저장됩니다. 같은 포스터가 다시 출제되면 인터넷에서 다시 받지 않고 캐시 파일을 사용합니다.

`cache` 폴더를 지워도 게임에는 문제가 없습니다. 다음 출제 시 포스터를 다시 다운로드합니다.

## 설정 변경

`app.py` 위쪽에서 값을 바꿀 수 있습니다.

```python
POPULAR_MOVIE_COUNT = 500
QUESTIONS_PER_GAME = 10

GRID_ROWS = 6
GRID_COLS = 5

START_SCORE = 1000
WRONG_PENALTY = 300
HINT_PENALTY = 100
MAX_WRONG_ATTEMPTS = 3
```

예를 들어 한 게임을 20문제로 만들려면:

```python
QUESTIONS_PER_GAME = 20
```

포스터 조각을 더 작게 만들어 어렵게 하려면:

```python
GRID_ROWS = 8
GRID_COLS = 6
```

## 주의사항

- CSV의 영화 제목은 대부분 영어이므로 선택지도 영어로 표시됩니다.
- 네트워크가 느리면 새로운 포스터를 처음 내려받을 때 잠시 멈출 수 있습니다.
- CSV 상위 500개는 파일의 현재 행 순서를 기준으로 정합니다.
- 동명 영화가 객관식에 동시에 나오지 않도록 제목 중복은 메모리에서 제외합니다.
- CSV 파일을 엑셀에서 열어 저장하면 인코딩이나 내용이 바뀔 수 있으므로 원본을 유지하세요.
