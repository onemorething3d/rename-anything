# rename-anything

파일·폴더 목록(txt)을 붙여넣고 폴더별 규칙으로 **일괄 이름 변경**하는 경량 웹 UI 도구입니다.
미리보기(Preview) → 실행(Apply) → 되돌리기(Undo)를 지원합니다.

## 주요 기능

- **폴더별 규칙 매칭**: 가장 구체적인 하위 폴더 규칙 자동 적용
- **다양한 이름 모드**
  - `template`: 템플릿 기반 변경
  - `random`: 무작위 hex 이름
  - `keep`: 기존 이름 유지
- **템플릿 변수**
  - `{name}`: 기존 파일명 (확장자 제외)
  - `{cho}`: 한글 초성 변환 (예: `테스트` → `ㅌㅅㅌ`)
  - `{parent}`: 상위 폴더명
  - `{n}`: 순번 카운터 (`start` 값 지정 가능)
  - `{date}`: 오늘 날짜 (`YYYYMMDD`)
  - `{rand}` / `{rand:N}`: 무작위 hex 문자열
  - `{uuid}`: UUID hex
- **충돌 처리**: 번호 붙이기(`suffix`) 또는 건너뛰기(`skip`)
- **폴더 이름 변경 지원**: 깊은 폴더부터 안전하게 변경
- **실행 로그 & 되돌리기(Undo)**: 작업 배치별 JSON 로그 저장 및 원클릭 복원

## 실행 방법 (Docker Compose)

1. `docker-compose.yml`의 볼륨 경로(`/path/to/your/files`)를 실제 작업할 상위 폴더로 수정합니다.
2. 컨테이너를 빌드하고 실행합니다.

```bash
docker compose up -d --build
```

3. 브라우저에서 `http://localhost:8090` 접속

## 환경 변수

| 변수 | 기본값 | 설명 |
| --- | --- | --- |
| `ROOT` | `/data` | 접근을 허용할 최상위 폴더 |
| `LOG_DIR` | `/logs` | 작업/되돌리기 로그 저장 폴더 |

## 라이선스

[MIT License](./LICENSE)
