import csv
from pathlib import Path

import pytest

from src.coins import (
    COIN_VALUES,
    SYNTHETIC_PIXELS_PER_MM,
    CoinDetectionError,
    calculate_total_won,
    count_coins,
    detect_coins,
)
from src.image_io import ImageDecodeError, decode_image


ROOT = Path(__file__).parents[1]
COIN_DIR = ROOT / "sample_images" / "coins"


def _read_answers() -> list[dict[str, str]]:
    with (COIN_DIR / "answers.csv").open(
        encoding="utf-8-sig",
        newline="",
    ) as answer_file:
        return list(csv.DictReader(answer_file))


@pytest.mark.parametrize("answer", _read_answers(), ids=lambda row: row["file"])
def test_coin_examples_match_answer_counts_and_total(
    answer: dict[str, str],
) -> None:
    image = decode_image((COIN_DIR / answer["file"]).read_bytes())

    counts = count_coins(
        detect_coins(image, pixels_per_mm=SYNTHETIC_PIXELS_PER_MM)
    )

    assert counts == {
        10: int(answer["n_10"]),
        50: int(answer["n_50"]),
        100: int(answer["n_100"]),
        500: int(answer["n_500"]),
    }
    assert calculate_total_won(counts) == int(answer["total_won"])
    assert set(counts) == set(COIN_VALUES)


def test_coin_detection_rejects_an_image_without_coins() -> None:
    import numpy as np

    blank_image = np.zeros((300, 300, 3), dtype=np.uint8)

    with pytest.raises(CoinDetectionError, match="동전을 찾지 못했습니다"):
        detect_coins(blank_image)


def test_decode_image_rejects_invalid_bytes() -> None:
    with pytest.raises(ImageDecodeError, match="PNG 또는 JPG"):
        decode_image(b"not an image")
