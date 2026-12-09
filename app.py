import csv
import hashlib
import math
from pathlib import Path
import time
from typing import Protocol

import numpy as np
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates

from src.coins import (
    COIN_DIAMETERS_MM,
    COIN_VALUES,
    SYNTHETIC_PIXELS_PER_MM,
    CoinDetectionError,
    annotate_coins,
    calculate_total_won,
    count_coins,
    detect_coins,
)
from src.differences import (
    DifferenceBox,
    DifferenceDetectionError,
    annotate_found_differences,
    detect_differences,
    find_clicked_difference,
)
from src.image_io import ImageDecodeError, decode_image


ROOT = Path(__file__).parent
COIN_EXAMPLES_DIR = ROOT / "sample_images" / "coins"
DIFF_EXAMPLES_DIR = ROOT / "sample_images" / "diff"
GAME_DURATION_SECONDS = 60
MAX_UPLOAD_SIZE_MB = 20

st.set_page_config(page_title="동전 인식과 틀린 그림 찾기", page_icon="🪙")


class UploadedFileLike(Protocol):
    def getvalue(self) -> bytes: ...


def _read_coin_examples() -> list[dict[str, str]]:
    with (COIN_EXAMPLES_DIR / "answers.csv").open(
        encoding="utf-8-sig",
        newline="",
    ) as answer_file:
        return list(csv.DictReader(answer_file))


def _read_diff_examples() -> list[dict[str, str]]:
    with (DIFF_EXAMPLES_DIR / "answers.csv").open(
        encoding="utf-8-sig",
        newline="",
    ) as answer_file:
        return list(csv.DictReader(answer_file))


def _image_bytes_from_upload(
    uploaded_file: UploadedFileLike | None,
) -> bytes | None:
    if uploaded_file is None:
        return None
    return uploaded_file.getvalue()


def _reference_coin_scale(key_prefix: str) -> float | None:
    denomination = st.selectbox(
        "사진 속 기준 동전",
        COIN_VALUES,
        index=3,
        format_func=lambda value: f"{value}원",
        key=f"{key_prefix}_reference_coin",
    )
    default_diameter_px = round(
        COIN_DIAMETERS_MM[denomination] * SYNTHETIC_PIXELS_PER_MM
    )
    measured_diameter_px = st.number_input(
        "기준 동전의 바깥 지름 (픽셀)",
        min_value=20,
        max_value=2000,
        value=default_diameter_px,
        step=1,
        key=f"{key_prefix}_reference_diameter_{denomination}",
        help="사진에서 선택한 동전의 바깥 테두리부터 반대쪽 테두리까지의 픽셀 수를 입력하세요.",
    )
    pixels_per_mm = measured_diameter_px / COIN_DIAMETERS_MM[denomination]
    if not 2.0 <= pixels_per_mm <= 30.0:
        st.error("계산된 픽셀/mm 값이 지원 범위(2~30)를 벗어났습니다.")
        return None
    return pixels_per_mm


def _render_coin_tab() -> None:
    st.subheader("사진 속 동전 합계")
    input_mode = st.radio(
        "사진 가져오기",
        ("예제 이미지", "사진 업로드", "카메라 촬영"),
        horizontal=True,
        key="coin_input_mode",
    )
    image_bytes: bytes | None = None
    pixels_per_mm = SYNTHETIC_PIXELS_PER_MM

    if input_mode == "예제 이미지":
        examples = _read_coin_examples()
        selected_file = st.selectbox(
            "예제 선택",
            [row["file"] for row in examples],
            format_func=lambda name: f"{name} — "
            f"{next(row['note'] for row in examples if row['file'] == name)}",
        )
        image_bytes = (COIN_EXAMPLES_DIR / selected_file).read_bytes()
        st.caption("합성 예제의 픽셀/mm 기준은 9입니다.")
    elif input_mode == "사진 업로드":
        uploaded_file = st.file_uploader(
            "PNG 또는 JPG 사진",
            type=("png", "jpg", "jpeg"),
            max_upload_size=MAX_UPLOAD_SIZE_MB,
            key="coin_upload",
        )
        image_bytes = _image_bytes_from_upload(uploaded_file)
        reference_scale = _reference_coin_scale("upload")
        if reference_scale is None:
            return
        pixels_per_mm = reference_scale
        st.caption(
            f"사진은 앱 메모리에서만 처리합니다. 최대 파일 크기: {MAX_UPLOAD_SIZE_MB} MB."
        )
    else:
        camera_file = st.camera_input("동전 사진 촬영", key="coin_camera")
        image_bytes = _image_bytes_from_upload(camera_file)
        reference_scale = _reference_coin_scale("camera")
        if reference_scale is None:
            return
        pixels_per_mm = reference_scale
        st.caption("촬영 사진은 앱 메모리에서만 처리하며 파일로 저장하지 않습니다.")

    if image_bytes is None:
        st.info("예제를 선택하거나 사진을 업로드·촬영해 주세요.")
        return

    try:
        image_rgb = decode_image(image_bytes)
        coins = detect_coins(image_rgb, pixels_per_mm=pixels_per_mm)
    except ImageDecodeError as error:
        st.error(str(error))
        return
    except CoinDetectionError as error:
        st.warning(str(error))
        return

    counts = count_coins(coins)
    total_won = calculate_total_won(counts)
    image_column, result_column = st.columns((3, 2))
    with image_column:
        st.image(annotate_coins(image_rgb, coins), caption="감지한 동전")
    with result_column:
        st.metric("총 합계", f"{total_won:,}원")
        st.metric("감지한 동전", f"{len(coins)}개")
        st.markdown("#### 종류별 개수")
        for value in COIN_VALUES:
            st.write(f"{value}원: **{counts[value]}개**")


def _decode_diff_pair(
    input_mode: str,
    selected_pair: str | None,
) -> tuple[np.ndarray, np.ndarray, str] | None:
    if input_mode == "예제 사진 쌍":
        if selected_pair is None:
            return None
        image_a = decode_image(
            (DIFF_EXAMPLES_DIR / f"{selected_pair}_a.png").read_bytes()
        )
        image_b = decode_image(
            (DIFF_EXAMPLES_DIR / f"{selected_pair}_b.png").read_bytes()
        )
        return image_a, image_b, selected_pair

    upload_a = st.file_uploader(
        "사진 A (차이 위치를 클릭)",
        type=("png", "jpg", "jpeg"),
        max_upload_size=MAX_UPLOAD_SIZE_MB,
        key="diff_upload_a",
    )
    upload_b = st.file_uploader(
        "사진 B",
        type=("png", "jpg", "jpeg"),
        max_upload_size=MAX_UPLOAD_SIZE_MB,
        key="diff_upload_b",
    )
    bytes_a = _image_bytes_from_upload(upload_a)
    bytes_b = _image_bytes_from_upload(upload_b)
    if bytes_a is None or bytes_b is None:
        return None

    pair_hash = hashlib.sha256(bytes_a + bytes_b).hexdigest()[:12]
    return decode_image(bytes_a), decode_image(bytes_b), f"upload-{pair_hash}"


@st.fragment(run_every="1s")
def _render_active_game(
    image_a_rgb: np.ndarray,
    boxes: list[DifferenceBox],
    state_key: str,
) -> None:
    deadline_key = f"{state_key}:deadline"
    found_key = f"{state_key}:found"
    event_key = f"{state_key}:last_event"
    feedback_key = f"{state_key}:feedback"
    deadline = st.session_state[deadline_key]
    remaining = max(0, math.ceil(deadline - time.time()))
    found_indices = set(st.session_state[found_key])

    if remaining == 0:
        st.warning(f"시간 종료! {len(found_indices)}/{len(boxes)}개를 찾았습니다.")
        st.rerun()
        return
    if len(found_indices) == len(boxes):
        st.success(f"모두 찾았습니다! {len(boxes)}개를 찾았습니다.")
        return

    st.progress(
        min(1.0, max(0.0, (GAME_DURATION_SECONDS - remaining) / GAME_DURATION_SECONDS)),
        text=f"남은 시간: {remaining}초 · 찾은 차이: {len(found_indices)}/{len(boxes)}",
    )
    if st.session_state.get(feedback_key):
        st.info(st.session_state[feedback_key])

    annotated = annotate_found_differences(
        image_a_rgb,
        boxes,
        found_indices,
    )
    click = streamlit_image_coordinates(
        annotated,
        width=700,
        key=f"{state_key}:clickable-image",
        cursor="crosshair",
    )
    if not isinstance(click, dict) or click.get("unix_time") is None:
        return
    if click["unix_time"] == st.session_state.get(event_key):
        return

    display_width = click.get("width")
    if not display_width:
        st.session_state[event_key] = click["unix_time"]
        st.session_state[feedback_key] = "클릭 좌표를 읽지 못했습니다. 다시 클릭해 주세요."
        st.rerun()
        return

    image_scale = image_a_rgb.shape[1] / float(display_width)
    x_px = round(float(click["x"]) * image_scale)
    y_px = round(float(click["y"]) * image_scale)
    difference_index = find_clicked_difference(boxes, x_px, y_px)
    st.session_state[event_key] = click["unix_time"]

    if difference_index is None:
        st.session_state[feedback_key] = "아직 차이를 찾지 못했어요. 다른 곳을 눌러 보세요."
    elif difference_index in found_indices:
        st.session_state[feedback_key] = "이 차이는 이미 찾았습니다."
    else:
        found_indices.add(difference_index)
        st.session_state[found_key] = sorted(found_indices)
        st.session_state[feedback_key] = "정답입니다!"
    st.rerun()


def _render_diff_tab() -> None:
    st.subheader("틀린 그림 찾기")
    input_mode = st.radio(
        "사진 쌍 선택",
        ("예제 사진 쌍", "사진 두 장 업로드"),
        horizontal=True,
        key="diff_input_mode",
    )
    selected_pair: str | None = None
    if input_mode == "예제 사진 쌍":
        answer_rows = _read_diff_examples()
        selected_pair = st.selectbox(
            "예제",
            [row["pair"] for row in answer_rows],
            format_func=lambda name: f"{name} — {next(row['note'] for row in answer_rows if row['pair'] == name)}",
        )

    try:
        pair = _decode_diff_pair(input_mode, selected_pair)
        if pair is None:
            st.info("예제 쌍을 선택하거나 사진 두 장을 업로드해 주세요.")
            return
        image_a_rgb, image_b_rgb, pair_id = pair
        boxes = detect_differences(image_a_rgb, image_b_rgb)
    except ImageDecodeError as error:
        st.error(str(error))
        return
    except DifferenceDetectionError as error:
        st.warning(str(error))
        return

    if not boxes:
        st.warning("차이 영역을 찾지 못했습니다. 두 사진의 구도와 내용이 다른지 확인해 주세요.")
        return

    st.caption(f"검출한 차이: {len(boxes)}개 · 제한 시간: {GAME_DURATION_SECONDS}초")
    state_key = f"diff-game-{pair_id}"
    deadline_key = f"{state_key}:deadline"
    found_key = f"{state_key}:found"
    game_finished = (
        deadline_key in st.session_state
        and (
            time.time() >= st.session_state[deadline_key]
            or len(st.session_state.get(found_key, [])) == len(boxes)
        )
    )

    if game_finished:
        found_count = len(st.session_state.get(found_key, []))
        if found_count == len(boxes):
            st.success(f"모두 찾았습니다! {len(boxes)}개를 찾았습니다.")
        else:
            st.warning(f"시간 종료! {found_count}/{len(boxes)}개를 찾았습니다.")
        if st.button("다시 시작", key=f"{state_key}:restart"):
            st.session_state[deadline_key] = time.time() + GAME_DURATION_SECONDS
            st.session_state[found_key] = []
            st.session_state[f"{state_key}:last_event"] = None
            st.session_state[f"{state_key}:feedback"] = ""
            st.rerun()
        return

    if deadline_key not in st.session_state:
        st.image(image_a_rgb, caption="사진 A — 이 그림에서 차이를 찾아 누르세요.")
        if st.button("게임 시작", key=f"{state_key}:start"):
            st.session_state[deadline_key] = time.time() + GAME_DURATION_SECONDS
            st.session_state[found_key] = []
            st.session_state[f"{state_key}:last_event"] = None
            st.session_state[f"{state_key}:feedback"] = ""
            st.rerun()
        return

    _render_active_game(image_a_rgb, boxes, state_key)


st.title("한국 동전 영상 처리 도구")
st.caption("동전 합계 인식과 틀린 그림 찾기 — 딥러닝 없이 OpenCV 사용")
coin_tab, diff_tab = st.tabs(("동전 인식", "틀린 그림 찾기"))

with coin_tab:
    _render_coin_tab()

with diff_tab:
    _render_diff_tab()
