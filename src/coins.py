from dataclasses import dataclass
import math

import cv2
import numpy as np


COIN_DIAMETERS_MM = {
    10: 18.0,
    50: 21.6,
    100: 24.0,
    500: 26.5,
}
COIN_VALUES = (10, 50, 100, 500)
SYNTHETIC_PIXELS_PER_MM = 9.0
COPPER_SATURATION_THRESHOLD = 50
RADIUS_EDGE_RATIO = 0.65
CLASSIFICATION_RELATIVE_TOLERANCE = 0.18


class CoinDetectionError(ValueError):
    """동전 검출 또는 분류를 완료할 수 없을 때 발생한다."""


@dataclass(frozen=True)
class DetectedCoin:
    center_x_px: int
    center_y_px: int
    radius_px: int
    value_won: int


def detect_coins(
    image_rgb: np.ndarray,
    pixels_per_mm: float = SYNTHETIC_PIXELS_PER_MM,
) -> list[DetectedCoin]:
    if image_rgb.ndim != 3 or image_rgb.shape[2] != 3:
        raise CoinDetectionError("RGB 형식의 컬러 이미지를 선택해 주세요.")
    if image_rgb.shape[0] < 64 or image_rgb.shape[1] < 64:
        raise CoinDetectionError("이미지 해상도가 너무 낮습니다.")
    if not math.isfinite(pixels_per_mm) or pixels_per_mm <= 0:
        raise CoinDetectionError("픽셀/mm 값은 0보다 큰 숫자여야 합니다.")

    gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
    blurred = cv2.medianBlur(gray, 7)
    min_radius = max(8, round(7.5 * pixels_per_mm))
    max_radius = round(15.0 * pixels_per_mm)
    circles = cv2.HoughCircles(
        blurred,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=max(20, round(9.0 * pixels_per_mm)),
        param1=100,
        param2=34,
        minRadius=min_radius,
        maxRadius=max_radius,
    )
    if circles is None:
        raise CoinDetectionError(
            "동전을 찾지 못했습니다. 조명을 밝게 하고 동전이 잘리지 않도록 촬영해 주세요."
        )

    gradient = _gradient_magnitude(gray)
    hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
    detected: list[DetectedCoin] = []
    for circle_x, circle_y, hough_radius in circles[0]:
        center_x = int(round(circle_x))
        center_y = int(round(circle_y))
        radius_px = _refine_radius_px(
            gradient,
            circle_x,
            circle_y,
            hough_radius,
            search_radius_px=max(3, round(3.0 * pixels_per_mm)),
        )
        if _is_copper_coin(hsv, center_x, center_y, hough_radius):
            value = 10
        else:
            value = _classify_silver_coin(radius_px, pixels_per_mm)

        detected.append(
            DetectedCoin(center_x, center_y, radius_px, value)
        )

    return sorted(detected, key=lambda coin: (coin.center_y_px, coin.center_x_px))


def count_coins(coins: list[DetectedCoin]) -> dict[int, int]:
    counts = {value: 0 for value in COIN_VALUES}
    for coin in coins:
        counts[coin.value_won] += 1
    return counts


def calculate_total_won(counts: dict[int, int]) -> int:
    return sum(value * counts[value] for value in COIN_VALUES)


def annotate_coins(image_rgb: np.ndarray, coins: list[DetectedCoin]) -> np.ndarray:
    annotated = image_rgb.copy()
    for coin in coins:
        cv2.circle(
            annotated,
            (coin.center_x_px, coin.center_y_px),
            coin.radius_px,
            (20, 150, 60),
            3,
        )
        cv2.putText(
            annotated,
            f"{coin.value_won}",
            (coin.center_x_px - 24, coin.center_y_px + 6),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (10, 80, 30),
            2,
            cv2.LINE_AA,
        )
    return annotated


def _gradient_magnitude(gray: np.ndarray) -> np.ndarray:
    gradient_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gradient_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    return cv2.magnitude(gradient_x, gradient_y)


def _refine_radius_px(
    gradient: np.ndarray,
    center_x: float,
    center_y: float,
    hough_radius: float,
    search_radius_px: int,
) -> int:
    lower_radius = max(1, round(hough_radius) - 4)
    upper_radius = min(
        min(gradient.shape) // 2,
        round(hough_radius) + search_radius_px,
    )
    radii = np.arange(lower_radius, upper_radius + 1)
    angles = np.arange(360, dtype=np.float32) * (np.pi / 180)
    ring_scores: list[float] = []

    for radius in radii:
        x = center_x + radius * np.cos(angles)
        y = center_y + radius * np.sin(angles)
        offset_scores = []
        for offset in (-1, 0, 1):
            samples = cv2.remap(
                gradient,
                (x + offset).astype(np.float32)[None, :],
                y.astype(np.float32)[None, :],
                cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_REPLICATE,
            )
            offset_scores.append(float(samples.mean()))
        ring_scores.append(max(offset_scores))

    strongest_score = max(ring_scores)
    accepted_radii = [
        int(radius)
        for radius, score in zip(radii, ring_scores)
        if score >= strongest_score * RADIUS_EDGE_RATIO
    ]
    return accepted_radii[-1] if accepted_radii else int(round(hough_radius))


def _is_copper_coin(
    hsv_image: np.ndarray,
    center_x: int,
    center_y: int,
    hough_radius: float,
) -> bool:
    radius = max(2, round(hough_radius * 0.24))
    y_min = max(0, center_y - radius)
    y_max = min(hsv_image.shape[0], center_y + radius + 1)
    x_min = max(0, center_x - radius)
    x_max = min(hsv_image.shape[1], center_x + radius + 1)
    region = hsv_image[y_min:y_max, x_min:x_max]
    yy, xx = np.ogrid[y_min:y_max, x_min:x_max]
    mask = (xx - center_x) ** 2 + (yy - center_y) ** 2 <= radius**2
    median_saturation = float(np.median(region[:, :, 1][mask]))
    return median_saturation > COPPER_SATURATION_THRESHOLD


def _classify_silver_coin(radius_px: int, pixels_per_mm: float) -> int:
    diameter_mm = (radius_px * 2) / pixels_per_mm
    value = min(
        (50, 100, 500),
        key=lambda denomination: abs(
            diameter_mm - COIN_DIAMETERS_MM[denomination]
        ),
    )
    expected_diameter_mm = COIN_DIAMETERS_MM[value]
    relative_error = abs(diameter_mm - expected_diameter_mm) / expected_diameter_mm
    if relative_error > CLASSIFICATION_RELATIVE_TOLERANCE:
        raise CoinDetectionError(
            "동전 크기를 구분하기 어렵습니다. 사진의 픽셀/mm 기준을 조정해 주세요."
        )
    return value
