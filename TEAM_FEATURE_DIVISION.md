# 팀 기능별 작업 구성

이 프로젝트는 하나의 `app.py`에 모든 코드를 몰아넣지 않고, 팀원이 기능별로 독립 작업한 뒤 통합할 수 있도록 모듈을 나누었습니다.

실제 Git 커밋 이력을 임의로 만들지는 않았으며, 아래 내용은 발표와 협업 설명에 사용할 수 있는 기능 분담 기준입니다.

## 팀원 A — 난이도·제한시간·UI

담당 파일:

```text
movie_quiz/features/difficulty.py
movie_quiz/features/question_timer.py
movie_quiz/ui/difficulty_dialog.py
movie_quiz/ui/result_dialog.py
```

담당 기능:

- 시작 화면 난이도 선택
- 쉬움 4×5, 보통 7×8, 어려움 10×12
- 문항별 30초 제한시간
- 타이머 숫자와 진행 막대
- 시간 초과 처리
- 결과 통계 화면

추천 브랜치:

```text
feature/difficulty-timer-ui
```

## 팀원 B — 데이터·포스터·조각 공개

담당 파일:

```text
movie_quiz/data/movie_repository.py
movie_quiz/services/poster_service.py
movie_quiz/features/poster_tiles.py
```

담당 기능:

- CSV 전체 데이터 읽기
- 결측값과 중복값 제외
- 포스터 HTTPS 다운로드
- 포스터 로컬 캐시
- 난이도별 격자 계산
- 중복 없는 랜덤 조각 공개
- 제목 예상 영역 회피

추천 브랜치:

```text
feature/poster-data-mask
```

## 공통 통합 작업

담당 파일:

```text
app.py
movie_quiz/ui/game_window.py
movie_quiz/core/config.py
movie_quiz/core/paths.py
build_exe.py
build_exe.bat
```

담당 기능:

- 각 기능 모듈 연결
- 정답·오답·힌트 점수 연결
- 난이도와 포스터 렌더링 연결
- 타이머와 문제 진행 연결
- EXE 패키징
- SSL 의존성 포함

추천 브랜치:

```text
feature/game-integration
feature/exe-build
```

## Git 작업 예시

```powershell
git checkout -b feature/difficulty-timer-ui
git add .
git commit -m "feat: 난이도 선택과 문항 타이머 구현"

git checkout main
git merge feature/difficulty-timer-ui
```

다른 기능도 같은 방식으로 브랜치를 분리한 뒤 마지막에 `main`에 병합할 수 있습니다.
