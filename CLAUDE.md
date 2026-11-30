# CLAUDE.md

FastAPI 프로젝트 작성 시 따르는 일반 규칙. 이 프로젝트의 백엔드는 `backend/app/` 아래에 계층 구조로 구성한다.

## 계층 구조와 책임
요청은 `router → service → repository → DB` 순서로만 흐른다. 계층을 건너뛰지 않는다.

- `routers/`: 요청 파싱, 응답 모델 지정, HTTP 상태 코드만 담당한다. 업무 규칙과 SQL은 넣지 않는다.
- `services/`: 업무 규칙과 검증을 담당한다. FastAPI(`Request`, `Response` 등)에 의존하지 않는다.
- `repositories/`: SQL만 담당한다. 규칙 판단은 하지 않는다.
- `deps.py`: 의존성 주입(현재 사용자, DB 연결 등)을 모아 둔다.
- `db.py`: 연결, 테이블 생성, 예시 데이터를 둔다.
- `config.py`: 설정과 환경변수를 한곳에서 읽는다.
- `errors.py`: 공통 예외와 예외 핸들러를 둔다.
- `main.py`: 앱 생성, 라우터 등록, 미들웨어(CORS) 설정만 한다.

## 코드 규칙
- 모든 함수에 타입 힌트를 붙인다.
- 요청과 응답은 Pydantic 모델로 정의하고, 라우터에 `response_model`을 지정한다.
- 라우터 파일마다 `APIRouter(prefix=..., tags=[...])`를 쓰고 `main.py`에서 `include_router`로 등록한다.
- URL은 복수 명사, 소문자, 하이픈으로 쓴다. 예: `/menus`, `/orders`.
- 적절한 HTTP 메서드와 상태 코드를 쓴다. 생성은 201, 삭제는 204, 인증 실패는 401, 권한 없음은 403, 없음은 404, 검증 실패는 422.
- 필요한 곳 외에는 `async def`를 억지로 쓰지 않는다. 동기 DB 드라이버(sqlite3)를 쓰면 `def`로 작성한다.
- 변경 가능한 기본값(`[]`, `{}`)을 함수 인자에 쓰지 않는다.

## 에러 처리
- 서비스에서는 도메인 예외(`errors.py`)를 던지고, 핸들러가 HTTP 응답으로 바꾼다.
- 내부 예외 메시지, 스택 트레이스, SQL을 클라이언트에 그대로 노출하지 않는다.
- 에러 응답 형식은 프로젝트 전체에서 하나로 통일한다.

## 보안
- 비밀키, API 키, DB 비밀번호는 코드에 쓰지 않고 `.env`로 관리한다. `.env`는 커밋하지 않고 `.env.example`만 둔다.
- 비밀번호는 평문으로 저장하지 않고 해시(bcrypt, argon2 등)로 저장한다.
- SQL은 항상 파라미터 바인딩(`?`)을 쓴다. 문자열 포맷으로 쿼리를 만들지 않는다.
- 인증이 필요한 엔드포인트는 `Depends`로 현재 사용자를 확인한다.
- CORS는 허용할 출처를 명시한다. 운영 환경에서 `*`를 쓰지 않는다.
- 사용자 입력은 Pydantic으로 검증하고 길이와 범위를 제한한다.

## 설정과 의존성
- 의존성은 `requirements.txt`에 기록한다. 선택 기능(AI 등)은 별도 파일(`requirements-ai.txt`)로 분리한다.
- 가상환경을 쓰고 `.venv`, `.env`, `*.db`, `__pycache__`는 `.gitignore`에 넣는다.
- 외부 서비스(Claude 등)는 키가 없어도 앱이 동작하도록 대체 응답 경로를 둔다.

## 로깅과 문서
- `print` 대신 `logging`을 쓴다. 비밀번호, 토큰 같은 민감 정보는 로그에 남기지 않는다.
- 엔드포인트에는 `summary`나 docstring을 달아 `/docs`에서 이해할 수 있게 한다.
- 구조나 실행 방법이 바뀌면 `README.md`의 파일 지도와 실행 방법을 함께 고친다.

## 실행과 확인
- 서버: `cd backend && uvicorn app.main:app --reload --port 8000`
- 화면: `cd frontend && python -m http.server 5500`
- API 문서: http://127.0.0.1:8000/docs
- 코드를 바꾼 뒤에는 서버를 띄워 `/docs`나 화면에서 실제로 동작하는지 확인한다.
