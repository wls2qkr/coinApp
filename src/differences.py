from dataclasses import dataclass

import cv2
import numpy as np


DIFFERENCE_THRESHOLD = 24
MIN_DIFFERENCE_AREA_PX = 35
REGISTRATION_MIN_SCORE = 0.5
CLICK_TOLERANCE_PX = 8


class DifferenceDetectionError(ValueError):
    """사진 정렬 또는 차이 검출을 완료할 수 없을 때 발생한다."""


@dataclass(frozen=True)
class DifferenceBox:
    x_px: int
    y_px: int
    width_px: int
    height_px: int


def detect_differences(
    image_a_rgb: np.ndarray,
    image_b_rgb: np.ndarray,
) -> list[DifferenceBox]:
    if image_a_rgb.ndim != 3 or image_b_rgb.ndim != 3:
        raise DifferenceDetectionError("RGB 형식의 컬러 사진 두 장을 선택해 주세요.")
    if image_a_rgb.shape != image_b_rgb.shape:
        raise DifferenceDetectionError(
            "두 사진의 크기가 다릅니다. 같은 해상도의 사진을 선택해 주세요."
        )
    if np.array_equal(image_a_rgb, image_b_rgb):
        return []

    gray_a = cv2.cvtColor(image_a_rgb, cv2.COLOR_RGB2GRAY)
    gray_b = cv2.cvtColor(image_b_rgb, cv2.COLOR_RGB2GRAY)
    warp = np.eye(2, 3, dtype=np.float32)
    try:
        score, warp = cv2.findTransformECC(
            gray_a,
            gray_b,
            warp,
            cv2.MOTION_EUCLIDEAN,
            (
                cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT,
                500,
                1e-7,
            ),
            None,
            5,
        )
    except cv2.error as error:
        raise DifferenceDetectionError(
            "사진을 정렬하지 못했습니다. 비슷한 구도와 크기의 사진을 선택해 주세요."
        ) from error

    if score < REGISTRATION_MIN_SCORE:
        raise DifferenceDetectionError(
            "사진 정렬 신뢰도가 낮습니다. 두 사진의 구도와 크기를 확인해 주세요."
        )

    height, width = image_a_rgb.shape[:2]
    aligned_b = cv2.warpAffine(
        image_b_rgb,
        warp,
        (width, height),
        flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
        borderMode=cv2.BORDER_REPLICATE,
    )
    color_difference = cv2.absdiff(image_a_rgb, aligned_b)
    difference = cv2.cvtColor(color_difference, cv2.COLOR_RGB2GRAY)
    _, mask = cv2.threshold(
        difference,
        DIFFERENCE_THRESHOLD,
        255,
        cv2.THRESH_BINARY,
    )
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(
        mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE,
    )

    boxes = [
        DifferenceBox(*cv2.boundingRect(contour))
        for contour in contours
        if cv2.contourArea(contour) >= MIN_DIFFERENCE_AREA_PX
    ]
    return sorted(boxes, key=lambda box: (box.y_px, box.x_px))


def find_clicked_difference(
    boxes: list[DifferenceBox],
    x_px: int,
    y_px: int,
    tolerance_px: int = CLICK_TOLERANCE_PX,
) -> int | None:
    for index, box in enumerate(boxes):
        if (
            box.x_px - tolerance_px
            <= x_px
            <= box.x_px + box.width_px + tolerance_px
            and box.y_px - tolerance_px
            <= y_px
            <= box.y_px + box.height_px + tolerance_px
        ):
            return index
    return None


def annotate_found_differences(
    image_rgb: np.ndarray,
    boxes: list[DifferenceBox],
    found_indices: set[int],
) -> np.ndarray:
    annotated = image_rgb.copy()
    for index in found_indices:
        box = boxes[index]
        cv2.rectangle(
            annotated,
            (box.x_px, box.y_px),
            (box.x_px + box.width_px, box.y_px + box.height_px),
            (20, 150, 60),
            3,
        )
    return annotated
