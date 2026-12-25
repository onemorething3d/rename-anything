# rename-anything

![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-Flask-3776AB?logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

파일·폴더 목록(txt)을 붙여넣고 폴더별 규칙으로 **한 번에 이름을 바꾸는** 경량 웹 UI 도구입니다.
변경 전 **미리보기**로 결과를 확인하고, 실행 후에는 **되돌리기(Undo)**로 언제든 원래 이름으로 복원할 수 있습니다.

[주요 기능](#주요-기능) · [변환 예시](#변환-예시) · [실행 방법](#실행-방법-docker-compose) · [사용 방법](#사용-방법) · [템플릿 변수](#템플릿-변수)

---

## 주요 기능

- **폴더별 규칙 매칭**: 여러 규칙을 등록하면 가장 구체적인 하위 폴더 규칙이 자동 우선 적용
- **3가지 이름 변경 모드**: 템플릿 조합(`template`), 무작위 문자열(`random`), 기존 유지(`keep`)
- **한글 초성 변환**: `{cho}` 변수로 한글 파일명을 초성으로 자동 변환
- **충돌 방지**: 이름이 겹치면 자동으로 `_1`, `_2` 번호를 붙이거나(`suffix`) 건너뛰기(`skip`)
- **안전한 폴더 이름 변경**: 파일 먼저, 폴더는 깊은 하위 폴더부터 처리해 경로 깨짐 방지
- **실행 로그 & 되돌리기**: 작업 배치별 JSON 로그를 저장해 원클릭으로 이전 상태 복원

## 변환 예시

| 원본 파일명 | 템플릿 규칙 | 변경 결과 |
| --- | --- | --- |
| `여행사진.jpg` | `{date}_{cho}_{n}` | `20261225_ㅇㅎㅅㅈ_1.jpg` |
| `vacation_01.png` | `{parent}_{name}` | `2026_trip_vacation_01.png` |
| `문서.pdf` | `{rand:8}` | `a3f9c210.pdf` |
| `keep_me.txt` | *(mode: `keep`)* | `keep_me.txt` |

---

## 실행 방법 (Docker Compose)

1. `docker-compose.yml`에서 `/path/to/your/files`를 실제 정리할 상위 폴더 경로로 바꿉니다.

```yaml
volumes:
  - /path/to/your/files:/data
  - ./logs:/logs
```

2. 컨테이너를 빌드하고 실행합니다.

```bash
docker compose up -d --build
```

3. 브라우저에서 `http://localhost:8090`을 엽니다.

---

## 사용 방법

1. **0. 루트 폴더 선택**: 내장 폴더 탐색기(`↑ 상위` / `이 폴더를 루트로 지정`)로 작업할 최상위 폴더를 선택합니다.
2. **1. 경로 목록 txt**: 이름을 바꿀 파일·폴더 경로 목록(줄바꿈 구분)을 붙여넣습니다.
   - 경로 앞부분이 컨테이너 경로와 다르면 **prefix 제거** 칸에 기존 앞부분을 입력하세요.
3. **2. 폴더별 규칙**: `+ 규칙 추가`로 폴더별 모드(`template` / `random` / `keep`), 템플릿, 시작 번호, 충돌 처리를 지정합니다.
4. **3. 실행**: **미리보기**로 결과를 꼼꼼히 확인한 뒤 **적용**을 누릅니다.
5. **되돌리기**: 복원이 필요하면 작업 배치 목록에서 선택해 **선택한 작업 되돌리기**를 누릅니다.

> [!TIP]
> 파일명에 사용할 수 없는 문자(`\ / : * ? " < > |`)는 자동으로 `_`로 치환되므로 OS 간 호환성 문제가 없습니다.

---

## 템플릿 변수

| 변수 | 설명 | 예시 |
| --- | --- | --- |
| `{name}` | 기존 파일명 (확장자 제외) | `vacation_photo` |
| `{cho}` | 한글 초성 변환 | `여행사진` → `ㅇㅎㅅㅈ` |
| `{parent}` | 상위 폴더 이름 | `2026_trip` |
| `{n}` | 순번 카운터 (`start` 지정 가능) | `1`, `2`, `3` |
| `{date}` | 오늘 날짜 (`YYYYMMDD`) | `20261225` |
| `{rand}` / `{rand:N}` | 무작위 hex 문자열 (기본 8자) | `a3f9c210` |
| `{uuid}` | UUID hex | `550e8400e29b...` |

## 환경 변수

| 변수 | 기본값 | 설명 |
| --- | --- | --- |
| `ROOT` | `/data` | 웹 UI에서 접근을 허용할 최상위 폴더 |
| `LOG_DIR` | `/logs` | 작업·되돌리기 로그 JSON 저장 폴더 |

## 라이선스

[MIT License](./LICENSE)
