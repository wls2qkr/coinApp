from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).parents[1]


def test_app_renders_first_example_and_coin_total() -> None:
    result = AppTest.from_file(str(ROOT / "app.py")).run(timeout=30)

    assert not result.exception
    assert [metric.value for metric in result.metric] == ["760원", "5개"]
    assert [tab.label for tab in result.tabs] == ["동전 인식", "틀린 그림 찾기"]
