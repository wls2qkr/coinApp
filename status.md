# 진행 상태

## 현재 단계

- 구현 단계 7: GitHub/Cloud 배포 준비
- 상태: 업로드 모드 TypeError 수정본을 공개 저장소와 Cloud에 반영하고 두 업로드 화면을 확인했다. 공식 동전 규격 상세 출처 확인이 남아 있다.

## 초기 문서 작성 및 입력 자료 확인

- 동전 예제 정답 CSV를 확인했다.
- 틀린 그림 예제 정답 CSV를 확인했다.
- 예제 이미지 출처 문서를 확인했다.
- `prd.md`, `plan.md`, `AGENTS.md`, `CLAUDE.md` 초안을 작성했다.
- 동전 규격 출처 링크의 일부가 만료되어 공식 메인 출처와 보조 출처로 수정했다.
- 문서 간 `.venv`, 사진 비저장, 딥러닝 미사용, 단계별 확인, 최종 pytest 규칙을 대조했다.
- 당시에는 구현 전이었다. 이후 구현과 검증은 아래 단계 기록에 남겼다.

## 확인한 데이터

- 동전 예제: 6장
- 동전 정답 행: 6행
- 틀린 그림 예제 쌍: 2쌍
- 틀린 그림 정답 차이: 쌍당 5개
- 합성 배율: 1 mm = 9 px
- 합성 500원 지름: 약 238 px

## 남은 확인

- 한국은행과 조폐공사 공식 상세 규격 페이지를 최종 확인 필요
- `prd.md`의 동전 지름 기본값을 상세 출처와 대조 필요
- 제한 시간은 60초로 확정했다.
- 현행 10원과 옛 10원을 모두 지원한다.
- GitHub 저장소는 공개 `wls2qkr/coinApp`으로 변경되었다.
- 사용자가 합성 예제 PNG의 공개 저장소 포함을 승인했다.
- Streamlit Community Cloud 배포 완료: https://coinapp0251.streamlit.app/

## 2026-12-09 단계 7: 공개 저장소 게시 완료

- 원격 `main`의 기존 두 커밋을 보존하고 로컬 프로젝트 이력을 병합했다.
- 앱, 문서, 테스트, 승인된 합성 예제와 정답 CSV를 `wls2qkr/coinApp` 공개 저장소의 `main`에 게시했다.
- 공개 원격 커밋: `d3b6fdc1dbfe9288e27771958be8ba22abc3e04c`.
- 검증:
  - `.venv\Scripts\python.exe -m pytest -q`: `13 passed in 1.49s`
  - 원격 `main` SHA와 로컬 `HEAD` 일치, 작업 트리 깨끗함 확인
- Git HTTPS 인증은 이 저장소에만 `gh auth git-credential`을 설정해 해결했다. 사용자 전역 설정은 변경하지 않았다.
- 남은 작업:
  - 한국은행·조폐공사 공식 상세 규격 출처 확인
  - Community Cloud 계정 연결 및 배포

## 2026-12-09 단계 7: Community Cloud 배포 완료

- `wls2qkr/coinApp`의 `main` 브랜치와 `app.py`를 Streamlit Community Cloud에 연결했다.
- 공개 앱: https://coinapp0251.streamlit.app/
- Cloud 로그에서 의존성 설치와 앱 시작을 확인했다. 런타임 Python은 3.14.10이다.
- 배포 화면에서 제목과 동전 인식 탭을 확인했다. 첫 예제의 결과는 760원, 동전 5개였다.
- 틀린 그림 찾기 탭에서 예제 1의 차이 5개와 60초 제한을 확인했다.
- 남은 작업: PRD에 기재한 동전 지름을 한국은행·조폐공사의 공식 상세 규격 출처와 대조한다.

## 다음 단계

- 한국은행·조폐공사의 공식 상세 규격 출처를 확인하고 PRD에 반영한다.

## 2026-12-09 단계 1: Python 환경과 프로젝트 골격

- 완료한 내용:
  - 프로젝트 루트에 `.venv`를 생성했다.
  - `.venv\Scripts\python.exe -m pip --version`으로 가상환경의 pip를 확인했다.
  - `requirements.txt`에 Streamlit을 최소 의존성으로 추가했다.
  - 기본 실행 파일 `app.py`를 추가했다.
  - 기본 소스 패키지 `src\`와 `src\__init__.py`를 추가했다.
  - `.gitignore`에 가상환경과 Python 캐시를 제외했다.
- 실행한 명령과 결과:
  - 가상환경 생성과 패키지 설치 성공
  - `.venv\Scripts\python.exe -m pip --version`: pip 26.2.1 확인
  - Streamlit 서버 시작 성공
  - `http://127.0.0.1:8501`: HTTP 200 확인
- 확인이 필요한 사항:
  - 브라우저에서 제목 `coin-diff-vision`과 빈 페이지가 표시되는지 확인
- 다음 단계:
  - 사용자가 `"확인했어"`라고 답하면 단계 2로 진행

## 2026-12-09 단계 1 문제 확인: 브라우저 화면이 나타나지 않음

- 사용자가 보고한 문제:
  - Streamlit 실행 후 아무 화면도 표시되지 않았다고 보고했다.
- 원인 설명:
  - 이 단계의 검증 서버는 확인 후 종료되었다.
  - Streamlit은 별도 서버 프로세스가 실행 중이어야 브라우저 페이지를 제공한다.
  - 터미널 명령이 종료되거나 브라우저 주소를 열지 않은 경우 빈 화면이 아니라 접속 화면이 나타나지 않는다.
- 수정 또는 재발방지 조치:
  - `.venv\Scripts\python.exe -m streamlit run app.py --server.headless true --server.address 127.0.0.1 --server.port 8501`로 서버를 다시 실행했다.
  - `http://127.0.0.1:8501` 접속을 확인했으며 HTTP 200을 받았다.
- 남은 확인 사항:
  - 사용자가 브라우저에서 `http://127.0.0.1:8501`을 열고 제목 `coin-diff-vision`을 확인한다.

## 2026-12-09 구현 진행: 단계 2~6, 8

- 변경 사항:
  - 예제·파일 업로드·카메라 입력을 구현했다. 업로드 이미지는 디스크에 쓰지 않는다.
  - OpenCV 원 검출, 기준 동전 지름 보정, 구리색/지름 분류와 합계 계산을 구현했다.
  - 틀린 그림 쌍 정렬, 색상 차이 마스크, 차이 박스, 60초 클릭 게임을 구현했다.
  - 테스트와 실행·개인정보 안내, Streamlit 설정을 추가했다.
- 검증:
  - `.venv\Scripts\python.exe -m pytest -q`: `13 passed`
  - AppTest 초기 화면: 예제 1 합계 `760원`, 동전 `5개`, 오류 없음
  - Streamlit 로컬 서버: HTTP 200 응답 후 종료
  - Pylance 구문 검사: app, source, tests 파일에서 구문 오류 없음
  - Pylance 진단: `streamlit_image_coordinates`를 찾지 못한다는 `reportMissingImports`가 남았다. 프로젝트 `.venv`에서는 패키지 설치와 import가 확인되어, 편집기 Python 환경을 `.venv`로 맞춰야 한다.
  - 동전 예제 정답: 760원, 1,370원, 670원, 660원, 270원, 710원 모두 일치
  - 틀린 그림 두 쌍: 각각 5개 검출, 정답 박스와 위치 비교 통과
- 제한:
  - 실물 카메라 장치 테스트는 실행 환경에서 수행하지 않았다.
  - Cloud 업로드는 사진을 원격 서버에서 일시 처리하므로 사용자 승인을 받기 전에는 보류했으며, 이후 명시적 승인을 받았다.

## 2026-12-09 단계 7: GitHub/Cloud 게시 보류

- 로컬 Git 저장소를 `main` 브랜치로 초기화했다. 아직 커밋하거나 원격 저장소에 올리지 않았다.
- `gh auth status`: GitHub에 로그인되어 있지 않다.
- 사용자는 합성 예제 PNG를 비공개 저장소에 포함하는 것을 승인했다. 개인 사진과 업로드 사진은 추가하지 않는다.
- 사용자는 Cloud 서버에서 업로드·카메라 사진을 메모리로 일시 처리하는 것을 승인했다. 디스크 저장 및 외부 API 전송은 금지한다.
- 사용자는 `gh auth login`을 직접 실행할 예정이라고 답했다.
- 다음 작업은 GitHub CLI 인증 이후 비공개 저장소 게시 및 Cloud 배포다.

## 2026-12-09 최종 확인

- `.venv\Scripts\python.exe -m pytest -q`: `13 passed in 1.52s`
- `.venv\Scripts\python.exe -m pip check`: `No broken requirements found.`
- 로컬 Git 저장소는 초기화했지만 원격 저장소가 없고 아직 커밋하지 않았다.
- 이후 GitHub 인증을 완료했으며, 저장소 `wls2qkr/coinApp`은 공개 상태로 확인했다.
- 다음 작업: 원격 저장소 내용을 확인하고 충돌 없이 필요한 앱 파일만 게시한 뒤 Cloud 배포를 진행한다.

## 2026-12-09 GitHub 인증 및 공개 저장소 승인

- `gh auth login --hostname github.com --git-protocol https --web`: 인증 성공, GitHub 계정 `wls2qkr`.
- `gh repo view wls2qkr/coinApp`: 기존 저장소는 `PUBLIC`, 기본 브랜치는 `main`.
- 사용자가 이 공개 저장소에 앱과 합성 예제 이미지를 포함하는 것을 명시적으로 승인했다.
- 아직 원격 저장소에 파일을 추가하거나 덮어쓰지 않았다.
- Cloud 업로드 사진의 메모리 내 일시 처리는 별도로 승인받았다. 파일 저장과 외부 API 전송은 금지한다.

## 2026-12-09 Community Cloud URL 변경

- 사용자의 요청에 따라 앱의 커스텀 URL을 `coinApp0251`로 변경했다.
- 변경 후 https://coinapp0251.streamlit.app/ 에서 앱 제목과 첫 예제 결과 760원, 동전 5개를 확인했다.
- `README.md`와 이 상태 기록의 공개 앱 링크를 새 주소로 갱신했다.

## 2026-12-09 사진 업로드 오류 수정

- 재현: Streamlit 1.52.2에서 동전 업로드 또는 틀린 그림 사진 업로드 모드를 선택하면 `st.file_uploader` 호출이 `TypeError`를 발생시켰다.
- 원인: `st.file_uploader`는 `max_upload_size` 인자를 지원하지 않는다. 동전 업로드와 게임의 파일 업로드 두 곳 모두 이 인자를 전달했다.
- 수정: 세 `st.file_uploader` 호출에서 잘못된 인자를 제거했다. 20MB 제한은 `.streamlit/config.toml`의 `server.maxUploadSize = 20` 설정으로 유지했다.
- 검증: `.venv\Scripts\python.exe -m pytest -q`: `15 passed in 2.59s`.
- 다음 단계: 변경 사항을 GitHub에 게시한 뒤 Cloud에서 업로드 모드가 오류 없이 열리는지 확인한다.

## 2026-12-09 Cloud 업로드 오류 수정 배포 확인

- 수정 커밋 `27c9094`를 공개 저장소의 `main`에 게시했고 Community Cloud 자동 업데이트를 확인했다.
- `coinApp0251`에서 동전 사진 업로드 모드를 선택하자 파일 선택창과 기준 동전 입력이 정상 표시됐다.
- 틀린 그림 찾기의 사진 두 장 업로드 모드에서도 두 파일 선택창이 정상 표시되고 파일당 20MB 제한이 표시됐다.
- 이 확인에서는 실제 사용자 사진을 업로드하지 않았다. 파일 선택 후 실제 이미지 처리 확인은 별도다.
- 다음 단계: PRD의 동전 지름을 한국은행·조폐공사의 공식 상세 규격 출처와 대조한다.
