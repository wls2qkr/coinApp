import csv
from pathlib import Path

import pytest

from src.differences import (
    DifferenceBox,
    DifferenceDetectionError,
    detect_differences,
    find_clicked_difference,
)
from src.image_io import decode_image


ROOT = Path(__file__).parents[1]
DIFF_DIR = ROOT / "sample_images" / "diff"


def _read_answers() -> list[dict[str, str]]:
    with (DIFF_DIR / "answers.csv").open(
        encoding="utf-8-sig",
        newline="",
    ) as answer_file:
        return list(csv.DictReader(answer_file))


def _answer_boxes(serialized: str) -> list[DifferenceBox]:
    boxes = []
    for coordinates in serialized.split(";"):
        x_px, y_px, width_px, height_px = map(int, coordinates.split(","))
        boxes.append(DifferenceBox(x_px, y_px, width_px, height_px))
    return boxes


def _intersection_over_union(
    first: DifferenceBox,
    second: DifferenceBox,
) -> float:
    left = max(first.x_px, second.x_px)
    top = max(first.y_px, second.y_px)
    right = min(
        first.x_px + first.width_px,
        second.x_px + second.width_px,
    )
    bottom = min(
        first.y_px + first.height_px,
        second.y_px + second.height_px,
    )
    intersection = max(0, right - left) * max(0, bottom - top)
    union = (
        first.width_px * first.height_px
        + second.width_px * second.height_px
        - intersection
    )
    return intersection / union


@pytest.mark.parametrize("answer", _read_answers(), ids=lambda row: row["pair"])
def test_difference_examples_match_answer_count_and_positions(
    answer: dict[str, str],
) -> None:
    image_a = decode_image((DIFF_DIR / f"{answer['pair']}_a.png").read_bytes())
    image_b = decode_image((DIFF_DIR / f"{answer['pair']}_b.png").read_bytes())
    expected_boxes = _answer_boxes(answer["boxes"])

    actual_boxes = detect_differences(image_a, image_b)

    assert len(actual_boxes) == int(answer["n_diff"])
    assert len(expected_boxes) == len(actual_boxes)
    for expected in expected_boxes:
        assert max(
            _intersection_over_union(expected, actual)
            for actual in actual_boxes
        ) >= 0.45


def test_difference_detection_rejects_mismatched_image_sizes() -> None:
    import numpy as np

    image_a = np.zeros((100, 100, 3), dtype=np.uint8)
    image_b = np.zeros((120, 100, 3), dtype=np.uint8)

    with pytest.raises(DifferenceDetectionError, match="크기가 다릅니다"):
        detect_differences(image_a, image_b)


def test_click_detection_accepts_tolerance_and_ignores_outside_clicks() -> None:
    box = DifferenceBox(100, 200, 30, 40)

    assert find_clicked_difference([box], 94, 220) == 0
    assert find_clicked_difference([box], 150, 220) is None
