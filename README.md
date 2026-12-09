# coinApp: 동전 인식과 틀린 그림 찾기

Streamlit과 OpenCV를 사용해 한국 동전 사진의 합계를 계산하고, 두 사진의 차이를 찾는 연습용 앱입니다. 딥러닝을 사용하지 않습니다.

공개 앱: [coinApp Community Cloud](https://coinapp-6jozr887bu75hfes36hybj.streamlit.app/)

## 실행

Windows PowerShell에서 프로젝트 루트로 이동한 뒤:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

브라우저에서 `http://localhost:8501`을 엽니다. 서버를 종료하려면 실행 중인 터미널에서 `Ctrl+C`를 누릅니다.

## 사용

### 동전 인식

- 예제 6장, PNG/JPG 업로드, 카메라 촬영 중 하나를 선택합니다.
- 예제는 합성 배율 9픽셀/mm를 사용합니다.
- 실물 사진은 사진 속 기준 동전 종류와 바깥 지름(픽셀)을 입력해 보정합니다.
- 앱은 동전 원을 검출하고, 구리색과 지름을 이용해 종류와 합계를 추정합니다.

### 틀린 그림 찾기

- 예제 사진 쌍 또는 동일한 해상도의 PNG/JPG 두 장을 선택합니다.
- `게임 시작`을 누르고 사진 A에서 차이를 클릭합니다.
- 제한 시간은 60초이며, 이미 찾은 차이는 녹색 상자로 표시됩니다.

## 데이터와 개인정보

- `sample_images`의 PNG는 실제 화폐 도안이 없는 합성 예제입니다. `answers.csv`는 인식·검출 테스트용 정답입니다.
- 로컬 실행에서는 사용자가 올리거나 촬영한 사진을 로컬 Streamlit 프로세스 메모리에서 처리하고 디스크에 저장하지 않습니다.
- 사용자는 Community Cloud에서 업로드·카메라 사진을 원격 서버 메모리에서 일시 처리하는 것을 승인했습니다. 사진은 디스크에 저장하지 않고 외부 API로 보내지 않습니다.
- `wls2qkr/coinApp` 공개 저장소에 사용자가 승인한 합성 예제를 포함합니다. 업로드 사진·개인 사진은 저장소에 추가하지 않습니다.
- Streamlit 업로드 크기는 최대 20 MB입니다.

## 테스트

```powershell
.venv\Scripts\python.exe -m pytest -q
```

테스트는 `sample_images/coins/answers.csv`의 6개 동전 예제와 `sample_images/diff/answers.csv`의 2개 차이 예제를 검증합니다.

## 게시 준비

`wls2qkr/coinApp` 공개 저장소를 사용합니다. Streamlit Community Cloud에서 저장소를 연결하고 `app.py`를 진입점으로 지정합니다. 업로드·카메라 사진은 Cloud 서버 메모리에서만 일시 처리하고 외부 API로 전송하지 않습니다.
