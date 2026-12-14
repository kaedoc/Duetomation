# Duetomation (Duet2api) — 프로젝트 개요

[English](README.en.md) | [日本語](README.ja.md) | **한국어** | [简体中文](README.zh-CN.md)

이 문서는 프로젝트 개요이며 전체 번역이 아닙니다. 자세한 명령과 현재 동작은 연결된 주요 문서(`README.md`, `API.md`, `OPERATIONS.md`)를 확인하세요.

Duetomation(Duet2api·듓동화·듓쫀쿠·듓2api)은 macOS와 Linux에서 Claude Duet을 로컬 OpenAI 호환 HTTP API, CLI, stdio MCP 서버로 연결하는 무의존성 Python 게이트웨이입니다.

## 제공하는 기능

- **Duet2api 로컬 HTTP 게이트웨이 (`python3 duet2api.py`)**: 루프백 `http://127.0.0.1:8087/v1`에서 `/v1/models`, `/v1/chat/completions`, `/v1/responses`를 제공하며 모델 ID `duet2api`와 `duetomation`, 계정별 격리 브라우저 풀을 지원합니다.
- **커넥터·CLI·stdio MCP (`client.py`)**: 다중 작업자 커넥터 배정, 로컬 stdio MCP 연동, 작업별 승인 기반 로컬 폴더 읽기·검색·수정·명령 실행 도구([WORKSPACE.md](../../WORKSPACE.md))를 제공합니다.

## 시작하기

macOS 또는 Linux의 Python 3.10 이상(서버용 외부 Python 패키지 불필요)과 브라우저 모드용 Node.js 22 이상 및 Chrome/Chromium이 필요합니다. 저장소 루트에서 `python3 duet2api.py`를 실행하거나 자동화용 `setup --url "https://claude.ai/duet/chan_YOUR_PRIVATE_CHANNEL"`, `login`, `allow-claude-plan`(소유자 터미널 승인), `serve`를 사용하세요. 로컬 소유자 인증 키는 `~/.duetomation/owner.key`에 저장됩니다.

## 지원 범위와 제약

- macOS와 Linux만 지원합니다(Windows 미지원).
- **본인만 참여한 전용 비공개 Duet 채널**이 필요하며(공유 채널·기존 초안 존재 시 전송 차단), 공유 구독 과금 게이트는 로컬 터미널에서 `python3 -B duet2api.py allow-claude-plan`을 명시 승인하기 전까지 차단된 상태로 시작합니다.
- 브라우저 모드는 개인 브라우저 쿠키를 가져오지 않는 전용 격리 프로필을 사용하며 요청은 Claude Duet에만 전송합니다.
- 완료된 텍스트 답변을 저장한 뒤 JSON 또는 SSE로 반환합니다(실시간 토큰 스트림 아님). 도구 호출, 이미지 입력, 토큰 사용량, 서버 체이닝 `previous_response_id`는 먼저 거절합니다.

## 자주 묻는 질문

### 일반 OpenAI SDK 클라이언트에서 바로 쓸 수 있나요?

네. `base_url="http://127.0.0.1:8087/v1"`, `~/.duetomation/owner.key`의 키, 모델 `duet2api` 또는 `duetomation`으로 연결할 수 있습니다. `openai` 패키지는 클라이언트 측 선택 의존성으로만 사용합니다.

### 실행 전에 `allow-claude-plan` 승인이 왜 필요한가요?

기본 정책상 공유 구독 과금 게이트가 차단된 상태로 시작합니다. 소유자가 로컬 터미널에서 `python3 -B duet2api.py allow-claude-plan`을 직접 실행해 동의한 경우에만 공유 Claude 플랜 사용이 열리며, API 요청이나 커넥터 도구는 이 정책을 바꿀 수 없습니다.

## 관련 문서

- [README](../../README.md)
- [API contract and client examples](../../API.md)
- [Operations (install, restart, recovery)](../../OPERATIONS.md)
- [Workspace tools and permission levels](../../WORKSPACE.md)
- [Third-party notices](../../THIRD_PARTY_NOTICES.md)
- [License](../../LICENSE)
- [Musemation · Muse2api (뮺동화)](https://github.com/remorser58/Musemation) — Meta Muse 연결 프로젝트
- [Dotomation (닷동화)](https://github.com/remorser58/dotomation) — Dots 에이전트 협업 도구
- [Gemination (제미네이션)](https://github.com/remorser58/gemination) — Gemini Web 및 로컬 MCP 커넥터
