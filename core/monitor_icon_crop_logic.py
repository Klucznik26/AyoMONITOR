from PySide6.QtCore import QRect
from PySide6.QtGui import QPixmap


_CROP_CACHE = {}
_ALPHA_THRESHOLD = 1


def crop_alpha_pixmap(pixmap: QPixmap) -> QPixmap:
    if pixmap.isNull():
        return pixmap

    cache_key = int(pixmap.cacheKey())
    cached = _CROP_CACHE.get(cache_key)
    if cached is not None:
        return cached

    image = pixmap.toImage().convertToFormat(QPixmap().toImage().Format.Format_RGBA8888)
    width = image.width()
    height = image.height()
    stride = image.bytesPerLine()
    bits = image.bits()
    data = bits.tobytes()

    def row_has_alpha(y: int) -> bool:
        offset = y * stride
        row = data[offset:offset + width * 4]
        return any(row[i] >= _ALPHA_THRESHOLD for i in range(3, len(row), 4))

    def col_has_alpha(x: int, top: int, bottom: int) -> bool:
        base = x * 4 + 3
        for y in range(top, bottom + 1):
            if data[y * stride + base] >= _ALPHA_THRESHOLD:
                return True
        return False

    top = 0
    while top < height and not row_has_alpha(top):
        top += 1
    if top == height:
        _CROP_CACHE[cache_key] = pixmap
        return pixmap

    bottom = height - 1
    while bottom >= top and not row_has_alpha(bottom):
        bottom -= 1

    left = 0
    while left < width and not col_has_alpha(left, top, bottom):
        left += 1

    right = width - 1
    while right >= left and not col_has_alpha(right, top, bottom):
        right -= 1

    cropped = pixmap.copy(QRect(left, top, right - left + 1, bottom - top + 1))
    _CROP_CACHE[cache_key] = cropped
    return cropped
