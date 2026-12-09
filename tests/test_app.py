from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).parents[1]


def test_app_renders_first_example_and_coin_total() -> None:
    result = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)

    assert not result.exception
    assert [metric.value for metric in result.metric] == ["760원", "5개"]
    assert [tab.label for tab in result.tabs] == ["동전 인식", "틀린 그림 찾기"]


@pytest.mark.parametrize(
    ("radio_key", "mode"),
    [
        ("coin_input_mode", "사진 업로드"),
        ("diff_input_mode", "사진 두 장 업로드"),
    ],
)
def test_upload_modes_render_without_streamlit_exception(
    radio_key: str,
    mode: str,
) -> None:
    result = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)
    radio = next(widget for widget in result.radio if widget.key == radio_key)

    radio.set_value(mode)
    result.run(timeout=30)

    assert not result.exception
