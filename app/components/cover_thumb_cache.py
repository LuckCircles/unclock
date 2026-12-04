"\u5df2\u663e\u793a\u5c01\u9762\u7684 44\u00d744 \u5706\u89d2\u7f29\u7565\u56fe LRU \u7f13\u5b58\uff08components \u5c42\uff0c\u4e3b\u7ebf\u7a0b\u4e13\u7528\uff09\u3002\n\n``common/cover_loader.CoverCache`` \u7f13\u5b58\u7684\u662f\u6807\u7b7e\u76f4\u8bfb / ffmpeg \u8f93\u51fa\u7684**\u539f\u59cb\u5c01\u9762\u5b57\u8282**\n\uff08JPEG \u6216 PNG\uff0c\u5b9e\u6d4b\u771f\u5b9e\u4e13\u8f91\u56fe\u7ea6 1MB / 800\u00d7800\uff09\u3002\u4ec5\u7f13\u5b58\u5b57\u8282\u65f6\uff0c\u5361\u7247\u6bcf\u6b21\u91cd\u65b0\u8fdb\u5165\u89c6\u53e3\n\u90fd\u8981\u91cd\u8dd1 ``QImage.fromData`` \u2192 \u7f29\u653e \u2192 \u5706\u89d2\u88c1\u526a\uff0c\u5b9e\u6d4b 16.3ms/\u5f20\uff0c40 \u5f20\u53ef\u89c1\n\u5361\u7247\u7ea6 651ms\u2014\u2014\u6eda\u52a8\u3001\u5168\u5c4f\u91cd\u6392\u3001\u5207\u9875\u65f6\u5c31\u662f\u8089\u773c\u53ef\u89c1\u7684\u5361\u987f\u3002\n\n\u672c\u7f13\u5b58\u76f4\u63a5\u4fdd\u5b58**\u5df2\u7ecf\u88c1\u526a\u5b8c\u7684 QPixmap**\uff1a\u547d\u4e2d\u5373 ``QLabel.setPixmap``\uff0c\n\u5b9e\u6d4b 40 \u5f20\u4ec5 0.17ms\uff0c\u89c6\u89c9\u4e0a\u300c\u79d2\u52a0\u8f7d\u300d\u3002\u7f13\u5b58\u952e\u4e0e\u5b57\u8282\u7f13\u5b58\u540c\u4e3a\n``(path, mtime)``\uff0c\u6587\u4ef6\u88ab\u8986\u76d6\u540e\u81ea\u52a8\u5931\u6548\u3002``None`` \u662f\u6709\u6548\u503c\uff0c\u8868\u793a\u8be5\u6587\u4ef6\n\u786e\u8ba4\u65e0\u5c01\u9762\uff0c\u907f\u514d\u53cd\u590d\u753b\u5360\u4f4d\u56fe / \u53cd\u590d\u8d77 ffmpeg\u3002\n\n\u6ce8\u610f\uff1aQPixmap \u662f GUI \u8d44\u6e90\uff0c\u53ea\u80fd\u5728\u4e3b\u7ebf\u7a0b\u521b\u5efa\u4e0e\u4f7f\u7528\uff1b\u672c\u7c7b\u7684\u6240\u6709\u8c03\u7528\u90fd\u53d1\u751f\n\u5728 ``DecryptedInterface`` \u7684\u4e3b\u7ebf\u7a0b\u56de\u586b / \u7269\u5316\u8def\u5f84\uff0c\u540e\u53f0\u7ebf\u7a0b\u53ea\u56de\u4f20\u5b57\u8282\u3002\n"

import threading
from collections import OrderedDict

from PySide6.QtGui import QPixmap

# 缓存未命中哨兵（区分「未缓存」与「已缓存且确认无封面」的 None）
CACHE_MISS = object()

# 44×44 ARGB32 单张约 7.7KB，2048 条约 16MB，足以覆盖千级音乐库的全部封面；
# 远大于 CoverCache 的 512 字节缓存，让「显示过一次」的缩略图不会被挤掉。
_DEFAULT_MAXSIZE = 2048


class CoverThumbCache:
    "(\u8def\u5f84, mtime) \u2192 44\u00d744 \u5706\u89d2 QPixmap | None \u7684\u7ebf\u7a0b\u5b89\u5168 LRU\u3002"

    MISS = CACHE_MISS

    def __init__(self, maxsize: int = _DEFAULT_MAXSIZE):
        self._maxsize = maxsize
        self._data: OrderedDict[tuple, QPixmap | None] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, path: str, mtime: float):
        "\u547d\u4e2d\u8fd4\u56de QPixmap \u6216 None\uff08\u786e\u8ba4\u65e0\u5c01\u9762\uff09\uff1b\u672a\u547d\u4e2d\u8fd4\u56de ``MISS``\u3002"
        key = (path, mtime)
        with self._lock:
            if key not in self._data:
                return CACHE_MISS
            self._data.move_to_end(key)
            return self._data[key]

    def put(self, path: str, mtime: float, pixmap: QPixmap | None):
        key = (path, mtime)
        with self._lock:
            self._data[key] = pixmap
            self._data.move_to_end(key)
            while len(self._data) > self._maxsize:
                self._data.popitem(last=False)

    def clear(self):
        with self._lock:
            self._data.clear()

    def __len__(self):
        with self._lock:
            return len(self._data)
