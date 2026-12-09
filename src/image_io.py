import cv2
import numpy as np


class ImageDecodeError(ValueError):
    """이미지 바이트를 처리할 수 없을 때 발생한다."""


def decode_image(image_bytes: bytes) -> np.ndarray:
    if not image_bytes:
        raise ImageDecodeError("이미지 데이터가 비어 있습니다.")

    encoded = np.frombuffer(image_bytes, dtype=np.uint8)
    image_bgr = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if image_bgr is None:
        raise ImageDecodeError("PNG 또는 JPG 이미지인지 확인해 주세요.")

    return cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
