"\u5185\u5d4c\u4e13\u8f91\u5c01\u9762\u63d0\u53d6\u4e0e\u7f13\u5b58\uff08\u7eaf\u903b\u8f91\u5c42\uff0c\u4e0d\u4f9d\u8d56 app \u7684 UI \u5c42\uff09\u3002\n\nFLAC \u7684 PICTURE \u5757\u4e0e MP3 \u7684 ID3v2 APIC \u5e27\u76f4\u63a5\u8bfb\u6807\u7b7e\u5757\u53d6\u56fe\uff08\u7eaf Python\u3001\n\u6beb\u79d2\u7ea7\uff0c\u65e0\u9700\u542f\u52a8 ffmpeg\uff09\uff0c\u8fd4\u56de**\u5bb9\u5668\u5185\u539f\u59cb\u56fe\u7247\u5b57\u8282**\uff08PNG \u6216 JPEG\uff09\u3002\nQImage \u53ef\u540c\u65f6\u89e3\u7801\u4e24\u79cd\u683c\u5f0f\uff0c\u56e0\u6b64\u5217\u8868/\u8be6\u60c5\u5c55\u793a\u96f6\u8f6c\u7801\uff1b\u53ea\u6709\u300c\u4fdd\u5b58\u5c01\u9762\u300d\u628a\n\u539f\u59cb\u56fe\u8f6c\u6210 PNG \u5199\u5230\u56fa\u5b9a\u7684 ``<\u6b4c\u540d>.png``\uff08`cover_bytes_to_png`\uff09\u3002\u65e0\u6cd5\u8bc6\u522b\n\u7684\u5bb9\u5668\u6216\u6807\u7b7e\u635f\u574f\u624d\u56de\u9000 ffmpeg\uff08\u5176\u8f93\u51fa\u4e3a PNG\uff09\u3002\u65e0\u5c01\u9762 / \u635f\u574f / \u8d85\u65f6\u5168\u90e8\n\u9759\u9ed8\u8fd4\u56de ``None``\uff0c\u7edd\u4e0d\u629b\u5f02\u5e38\u6253\u65ad\u8c03\u7528\u65b9\u3002\n\n\u7f13\u5b58\u4ee5 ``(\u8def\u5f84, mtime)`` \u4e3a\u952e\uff0cmtime \u53d8\u5316\u5373\u5931\u6548\uff08\u5237\u65b0\u540e\u6587\u4ef6\u88ab\u8986\u76d6\u4e5f\u80fd\n\u62ff\u5230\u65b0\u5c01\u9762\uff09\uff1b``None`` \u4e5f\u662f\u6709\u6548\u7f13\u5b58\u503c\uff08\u8868\u793a\u8be5\u6587\u4ef6\u786e\u8ba4\u65e0\u5c01\u9762\uff09\uff0c\u907f\u514d\u5bf9\n\u65e0\u5c01\u9762\u6587\u4ef6\u53cd\u590d\u63a2\u6d4b\u3002\u4f7f\u7528 OrderedDict \u505a LRU \u4e0a\u9650\uff0c\u9632\u6b62\u5343\u7ea7\u6587\u4ef6\u7f13\u5b58\u65e0\u9650\u589e\u957f\u3002\n"

import os
import subprocess
import threading
from collections import OrderedDict

from PySide6.QtCore import QBuffer, QByteArray, QIODevice
from PySide6.QtGui import QImage

# 缓存未命中哨兵（区分「未缓存」与「已缓存且确认无封面」的 None）
CACHE_MISS = object()

# 默认缓存容量：缩略图 PNG 通常几十 KB，512 条约几十 MB 上限，覆盖大列表可见范围
_DEFAULT_MAXSIZE = 512
# ffmpeg 兜底超时（秒）：本地进程通常几十毫秒，超时多为损坏文件，不宜久等
_EXTRACT_TIMEOUT = 3.0
_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
# 标签字段长度上限：超过即视为损坏，交给 ffmpeg 兜底，避免异常文件触发大块读取
_MAX_FIELD = 64 * 1024 * 1024


def _u32(data: bytes) -> int:
    return int.from_bytes(data, "big")


def _syncsafe(data: bytes) -> int:
    return (data[0] << 21) | (data[1] << 14) | (data[2] << 7) | data[3]


def _read_flac_picture(path: str) -> "tuple[bytes | None, bool]":
    "\u8bfb FLAC PICTURE \u5757\uff0c\u8fd4\u56de ``(\u539f\u59cb\u56fe\u7247\u5b57\u8282, \u662f\u5426\u8bc6\u522b\u5bb9\u5668)``\u3002\n\n    \u8bc6\u522b\u4f46\u65e0 PICTURE \u5757\u65f6\u8fd4\u56de ``(None, True)``\uff0c\u8c03\u7528\u65b9\u636e\u6b64**\u4e0d\u542f\u52a8 ffmpeg**\u3002\n"
    try:
        with open(path, "rb") as f:
            if f.read(4) != b"fLaC":
                return None, False
            while True:
                head = f.read(4)
                if len(head) < 4:
                    return None, True
                last = bool(head[0] & 0x80)
                block_type = head[0] & 0x7F
                size = _u32(head[1:4])
                block_start = f.tell()
                if block_type == 6:  # PICTURE
                    f.read(4)  # picture type
                    mime_len = _u32(f.read(4))
                    if mime_len > 4096:
                        return None, False
                    mime = f.read(mime_len)
                    desc_len = _u32(f.read(4))  # 位于 MIME 之后
                    if desc_len > 65536:
                        return None, False
                    if not mime.lower().startswith(b"image/"):
                        f.seek(block_start + size)
                    else:
                        f.seek(desc_len, 1)
                        f.read(16)  # width / height / depth / colors
                        data_len = _u32(f.read(4))
                        if data_len > _MAX_FIELD:
                            return None, False
                        return (f.read(data_len) or None), True
                else:
                    f.seek(block_start + size)
                if last:
                    return None, True
    except (OSError, ValueError, IndexError):
        return None, False


def _read_id3_picture(path: str) -> "tuple[bytes | None, bool]":
    "\u8bfb MP3 ID3v2 \u7684 APIC\uff08v2.2 \u4e3a PIC\uff09\u5e27\uff0c\u8fd4\u56de\u540c\u4e0a\u3002"
    try:
        with open(path, "rb") as f:
            if f.read(3) != b"ID3":
                return None, False
            version = f.read(2)[0]
            flags = f.read(1)[0]
            total = _syncsafe(f.read(4))
            pos = 0
            if flags & 0x40:  # extended header
                ext = _syncsafe(f.read(4)) if version >= 4 else _u32(f.read(4))
                f.seek(ext, 1)
                pos += 4 + ext
            while pos + 10 <= total:
                head = f.read(10)
                if len(head) < 10:
                    break
                frame_id = head[:4]
                if not any(frame_id):
                    break
                frame_size = _syncsafe(head[4:8]) if version >= 4 else _u32(head[4:8])
                if frame_size <= 0 or frame_size > _MAX_FIELD:
                    return None, False
                body = f.read(frame_size)
                pos += 10 + frame_size
                if frame_id not in (b"APIC", b"PIC"):
                    continue
                encoding = body[0]
                if frame_id == b"PIC":  # ID3v2.2：3 字节图片格式 + 1 字节类型
                    fmt = body[1:4].upper()
                    mime = b"image/jpeg" if fmt == b"JPG" else b"image/" + fmt.lower()
                    offset = 5
                else:
                    end = body.find(b"\x00", 1)
                    if end < 0:
                        continue
                    mime = body[1:end]
                    offset = end + 2  # MIME 终止符 + picture type
                if not mime.lower().startswith(b"image/"):
                    continue
                terminator = b"\x00\x00" if encoding in (1, 2) else b"\x00"
                desc_end = body.find(terminator, offset)
                if desc_end < 0:
                    continue
                data = body[desc_end + len(terminator) :]
                return (data or None), True
            return None, True
    except (OSError, ValueError, IndexError):
        return None, False


def read_embedded_cover(audio_path: str) -> "tuple[bytes | None, bool]":
    "\u4ece\u5df2\u77e5\u5bb9\u5668\u76f4\u63a5\u8bfb\u5185\u5d4c\u56fe\u7247\uff0c\u8fd4\u56de ``(\u539f\u59cb\u56fe\u7247\u5b57\u8282, \u5bb9\u5668\u662f\u5426\u53ef\u8bc6\u522b)``\u3002\n\n    \u5f53\u524d\u5b9e\u73b0\u8986\u76d6 FLAC \u4e0e MP3\uff08\u5b9e\u6d4b\u97f3\u4e50\u5e93\u7684\u5168\u90e8\u683c\u5f0f\uff09\uff1b\u5176\u5b83\u540e\u7f00\u8fd4\u56de\n    ``(None, False)``\uff0c\u7531\u8c03\u7528\u65b9\u56de\u9000 ffmpeg\uff0c\u4fdd\u8bc1\u683c\u5f0f\u517c\u5bb9\u4e0d\u56de\u9000\u3002\n"
    if not audio_path or not os.path.isfile(audio_path):
        return None, False
    lower = audio_path.lower()
    if lower.endswith(".flac"):
        return _read_flac_picture(audio_path)
    if lower.endswith(".mp3"):
        return _read_id3_picture(audio_path)
    return None, False


def cover_bytes_to_png(data: bytes) -> bytes | None:
    "\u539f\u59cb\u5c01\u9762\u5b57\u8282\uff08JPEG/PNG\uff09\u2192 PNG \u5b57\u8282\uff1b\u672c\u8eab\u662f PNG \u5219\u539f\u6837\u8fd4\u56de\u3002\n\n    \u53ea\u5728\u7528\u6237\u70b9\u51fb\u300c\u4fdd\u5b58\u5c01\u9762\u300d\u65f6\u8c03\u7528\uff1a800\u00d7800 JPEG \u8f6c PNG \u5b9e\u6d4b\u7ea6 226ms\uff0c\n    \u4e0d\u80fd\u653e\u5230\u6bcf\u5f20\u5361\u7247\u7684\u540e\u53f0\u63a2\u6d4b\u8def\u5f84\u91cc\u3002\n"
    if not data:
        return None
    if data.startswith(_PNG_SIGNATURE):
        return data
    img = QImage.fromData(QByteArray(data))
    if img.isNull():
        return None
    # QBuffer 不拷贝传入的 QByteArray：必须持有 byte_array 到写入结束，
    # 否则底层缓冲被回收会导致 save() 崩溃（实测段错误）
    byte_array = QByteArray()
    buffer = QBuffer(byte_array)
    buffer.open(QIODevice.WriteOnly)
    try:
        if not img.save(buffer, "PNG"):
            return None
        png = bytes(buffer.data())
    finally:
        buffer.close()
    return png if png.startswith(_PNG_SIGNATURE) else None


def _ffmpeg_cover_bytes(ffmpeg_path: str, audio_path: str) -> bytes | None:
    "\u539f ffmpeg \u8def\u5f84\uff1a\u628a\u9996\u5f20\u5185\u5d4c\u56fe\u7f16\u7801\u4e3a PNG \u8f93\u51fa\uff0c\u4f5c\u4e3a\u4e0d\u53ef\u8bc6\u522b\u683c\u5f0f\u7684\u515c\u5e95\u3002"
    if not ffmpeg_path or not os.path.isfile(ffmpeg_path):
        return None
    cmd = [
        ffmpeg_path,
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        audio_path,
        "-map",
        "0:v:0?",
        "-frames:v",
        "1",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "pipe:1",
    ]
    kwargs = {
        "stdout": subprocess.PIPE,
        "stderr": subprocess.DEVNULL,
        "timeout": _EXTRACT_TIMEOUT,
    }
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        result = subprocess.run(cmd, **kwargs)
    except (OSError, subprocess.SubprocessError):
        return None
    data = result.stdout or b""
    if result.returncode != 0 or not data:
        return None
    return data if data.startswith(_PNG_SIGNATURE) else None


def extract_cover_bytes(ffmpeg_path: str, audio_path: str) -> bytes | None:
    "\u63d0\u53d6\u5185\u5d4c\u5c01\u9762\uff0c\u8fd4\u56de**\u539f\u59cb\u56fe\u7247\u5b57\u8282**\uff08PNG \u6216 JPEG\uff09\uff0c\u5931\u8d25\u8fd4\u56de ``None``\u3002\n\n    \u7b7e\u540d\u4e0e\u65e2\u6709\u8c03\u7528\u65b9\u4fdd\u6301\u4e00\u81f4\u3002FLAC / MP3 \u8d70\u6807\u7b7e\u5757\u76f4\u8bfb\uff08\u4e0d\u542f\u8fdb\u7a0b\uff09\uff0c\u5176\u4f59\n    \u683c\u5f0f\u6216\u5f02\u5e38\u624d\u56de\u9000 ffmpeg\uff08\u8f93\u51fa\u4e3a PNG\uff09\u3002\u663e\u793a\u5c42\u7528 QImage \u76f4\u63a5\u89e3\u7801\uff0c\u65e0\u9700\n    \u5728\u6279\u91cf\u63a2\u6d4b\u8def\u5f84\u4e0a\u505a\u6602\u8d35\u7684 JPEG\u2192PNG \u8f6c\u7801\u3002\n"
    if not audio_path or not os.path.isfile(audio_path):
        return None
    raw, recognized = read_embedded_cover(audio_path)
    if raw is not None:
        return raw
    if recognized:
        # 容器可识别且确认无内嵌图：不启动任何进程
        return None
    return _ffmpeg_cover_bytes(ffmpeg_path, audio_path)


class CoverCache:
    "\u7ebf\u7a0b\u5b89\u5168\u7684\u5c01\u9762\u5b57\u8282 LRU \u7f13\u5b58\uff08\u952e = (\u8def\u5f84, mtime)\uff09\u3002"

    # 未命中哨兵的类级别名（与模块级 CACHE_MISS 同一对象），供调用方引用
    MISS = CACHE_MISS

    def __init__(self, maxsize: int = _DEFAULT_MAXSIZE):
        self._maxsize = maxsize
        self._data: OrderedDict[tuple, bytes | None] = OrderedDict()
        self._lock = threading.Lock()

    def get(self, path: str, mtime: float):
        "\u547d\u4e2d\u8fd4\u56de\u5b57\u8282\u6216 None\uff08\u786e\u8ba4\u65e0\u5c01\u9762\uff09\uff1b\u672a\u547d\u4e2d\u8fd4\u56de ``CACHE_MISS``\u3002"
        key = (path, mtime)
        with self._lock:
            if key not in self._data:
                return CACHE_MISS
            self._data.move_to_end(key)
            return self._data[key]

    def put(self, path: str, mtime: float, data: bytes | None):
        key = (path, mtime)
        with self._lock:
            self._data[key] = data
            self._data.move_to_end(key)
            while len(self._data) > self._maxsize:
                self._data.popitem(last=False)

    def clear(self):
        with self._lock:
            self._data.clear()
