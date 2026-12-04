"\u901a\u7528\u5de5\u5177\uff1a\u53d7\u652f\u6301\u683c\u5f0f\u5224\u5b9a\u3001\u8def\u5f84\u538b\u7f29\u3001\u6587\u4ef6\u5927\u5c0f\u683c\u5f0f\u5316\u3001\u8fdb\u7a0b\u8f93\u51fa\u89e3\u6790\u3002"

import ctypes
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from .i18n import translate_ui
from .logger import logger

# 受 Unlock Music 支持的文件后缀集合
# 来源：um v0.2.20 `um --supported-ext`（运行时可用该命令动态核对）
SUPPORTED_SUFFIXES = {
    ".666c6163",
    ".6d3461",
    ".6d7033",
    ".6f6767",
    ".776176",
    ".aac",
    ".bkcape",
    ".bkcflac",
    ".bkcm4a",
    ".bkcmp3",
    ".bkcogg",
    ".bkcwav",
    ".bkcwma",
    ".flac",
    ".kgg",
    ".kgm",
    ".kgm.flac",
    ".kgma",
    ".kwm",
    ".m4a",
    ".mflac",
    ".mflac0",
    ".mflac1",
    ".mflac2",
    ".mflaca",
    ".mflach",
    ".mflacl",
    ".mflacm",
    ".mgg",
    ".mgg0",
    ".mgg1",
    ".mgg2",
    ".mgga",
    ".mggh",
    ".mggl",
    ".mggm",
    ".mmp4",
    ".mp3",
    ".ncm",
    ".ogg",
    ".qmc0",
    ".qmc2",
    ".qmc3",
    ".qmc4",
    ".qmc6",
    ".qmc8",
    ".qmcflac",
    ".qmcogg",
    ".tkm",
    ".tm0",
    ".tm2",
    ".tm3",
    ".tm6",
    ".vpr",
    ".vpr.flac",
    ".wav",
    ".wma",
    ".x2m",
    ".x3m",
    ".xm",
}


def is_supported_file(path) -> bool:
    lower = str(path).lower()
    return any(lower.endswith(suffix) for suffix in SUPPORTED_SUFFIXES)


# 明文音频后缀（非加密，无需解密）
PLAIN_AUDIO_SUFFIXES = {
    ".aac",
    ".flac",
    ".m4a",
    ".mp3",
    ".ogg",
    ".wav",
    ".wma",
}

# 加密格式后缀 = 受支持 - 明文（保留 .kgm.flac / .vpr.flac 等复合后缀）
ENCRYPTED_SUFFIXES = SUPPORTED_SUFFIXES - PLAIN_AUDIO_SUFFIXES


def is_encrypted_file(path) -> bool:
    "\u662f\u5426\u4e3a\u52a0\u5bc6\u97f3\u4e50\u6587\u4ef6\uff08\u9700\u8981\u89e3\u5bc6\uff09\uff1b\u660e\u6587\u97f3\u9891\u4e0e\u975e\u652f\u6301\u6587\u4ef6\u5747\u8fd4\u56de False\u3002"
    lower = str(path).lower()
    return any(lower.endswith(suffix) for suffix in ENCRYPTED_SUFFIXES)


# 常见音乐文件后缀（解密结果的输出格式，用于「已解密」页扫描显示）
MUSIC_SUFFIXES = {
    ".mp3",
    ".flac",
    ".m4a",
    ".ogg",
    ".wav",
    ".wma",
    ".aac",
    ".opus",
    ".ape",
    ".aiff",
    ".aif",
    ".wv",
    ".m4b",
}


def is_music_file(path) -> bool:
    "\u662f\u5426\u4e3a\u5e38\u89c1\u97f3\u4e50\u6587\u4ef6\uff08\u89e3\u5bc6\u8f93\u51fa\u7684\u5c55\u793a\u8303\u56f4\uff09\u3002"
    lower = str(path).lower()
    return any(lower.endswith(suffix) for suffix in MUSIC_SUFFIXES)


def target_basename(file_name: str) -> str:
    "\u53bb\u540e\u7f00\u5f97\u5230\u76ee\u6807\u57fa\u540d\uff1a\u4f18\u5148\u5265\u6389\u6700\u957f\u7684\u5339\u914d\u52a0\u5bc6\u540e\u7f00\uff08\u542b .kgm.flac \u590d\u5408\u540e\u7f00\uff09\uff0c\n    \u5426\u5219\u5265\u6389\u6700\u540e\u4e00\u4e2a\u6269\u5c55\u540d\u3002\u7528\u4e8e\u8f93\u5165/\u8f93\u51fa\u76ee\u5f55\u6309\u6587\u4ef6\u540d\u6bd4\u5bf9\u3002"
    lower = file_name.lower()
    best = ""
    for suffix in ENCRYPTED_SUFFIXES:
        if lower.endswith(suffix) and len(suffix) > len(best):
            best = suffix
    if best:
        return file_name[: len(file_name) - len(best)]
    return Path(file_name).stem


def format_size(size: float) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB"


def decode_process_output(raw: bytes) -> str:
    "\u4ee5\u591a\u79cd\u7f16\u7801\u5c1d\u8bd5\u89e3\u7801\u5916\u90e8\u8fdb\u7a0b\u8f93\u51fa\u5b57\u8282\u3002"
    for encoding in ("utf-8", "gb18030", "cp936"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="ignore")


_ANSI_COLOR_RE = re.compile(r"\x1b\[[0-9;]*m")


def clean_log_text(message) -> str:
    "\u53bb\u9664 ANSI \u989c\u8272\u7801\u4e0e\u7a7a\u767d\u884c\u3002"
    text = _ANSI_COLOR_RE.sub("", str(message or ""))
    lines = [line.strip() for line in text.replace("\r", "\n").splitlines()]
    return "\n".join(line for line in lines if line)


def simplify_process_line(line: str):
    "\u628a um \u8fdb\u7a0b\u5355\u884c\u8f93\u51fa\u5f52\u7c7b\u4e3a (\u5c55\u793a\u6587\u672c, \u7ea7\u522b)\uff0c\u53ef\u8fd4\u56de (None, None)\u3002"
    text = clean_log_text(line)
    if not text:
        return None, None

    lower_text = text.lower()
    if "try decode failed" in lower_text:
        return None, None

    payload = {}
    payload_match = re.search(r"(\{.*\})$", text)
    if payload_match:
        try:
            payload = json.loads(payload_match.group(1))
        except json.JSONDecodeError:
            payload = {}

    if "successfully converted" in lower_text:
        source = Path(payload.get("source", "")).name or translate_ui("unknown file")
        destination = Path(payload.get("destination", "")).name or translate_ui("output file")
        message = (
            translate_ui("Decryption succeeded: %1 -> %2")
            .replace("%1", source)
            .replace("%2", destination)
        )
        return message, "success"

    if "conversion failed" in lower_text:
        source = Path(payload.get("source", "")).name or translate_ui("unknown file")
        reason = payload.get("error", translate_ui("unknown error"))
        message = (
            translate_ui("Decryption failed: %1 (%2)").replace("%1", source).replace("%2", reason)
        )
        return message, "error"

    if "run app failed" in lower_text:
        reason = payload.get("error", text)
        return translate_ui("Task failed: %1").replace("%1", reason), "error"

    if "warn" in lower_text:
        return text, "warning"
    if "error" in lower_text or "fatal" in lower_text:
        return text, "error"
    return text, "info"


def _select_in_explorer(path: str) -> bool:
    "Shell API \u5b9a\u4f4d\uff1a\u6253\u5f00\u76ee\u5f55\u7a97\u53e3\u5e76\u9009\u4e2d\u6307\u5b9a\u6587\u4ef6\uff0c\u6210\u529f\u8fd4\u56de True\u3002\n\n    64 \u4f4d Python \u4e0b\u5fc5\u987b\u58f0\u660e argtypes/restype\u2014\u2014\u5426\u5219 PIDL \u6307\u9488\u88ab\u9ed8\u8ba4\n    \u622a\u65ad\u6210 32 \u4f4d int\uff0c``SHOpenFolderAndSelectItems`` \u4f1a\u8bbf\u95ee\u8fdd\u4f8b\u3002\n    \u672c\u7ebf\u7a0b\u672a\u521d\u59cb\u5316 COM \u65f6\u8865 ``CoInitialize``\uff08\u5df2\u521d\u59cb\u5316\u8fd4\u56de S_FALSE\uff0c\u65e0\u5bb3\uff09\u3002\n"
    from ctypes import wintypes

    try:
        ctypes.oledll.ole32.CoInitialize(None)
        shell32 = ctypes.windll.shell32
        shell32.ILCreateFromPathW.argtypes = [wintypes.LPCWSTR]
        shell32.ILCreateFromPathW.restype = ctypes.c_void_p
        shell32.SHOpenFolderAndSelectItems.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint,
            ctypes.c_void_p,
            ctypes.c_uint,
        ]
        shell32.SHOpenFolderAndSelectItems.restype = ctypes.HRESULT
        shell32.ILFree.argtypes = [ctypes.c_void_p]
    except Exception as exc:  # noqa: BLE001 原型声明失败（非 Windows 等）
        logger.warning(
            translate_ui(
                "Failed to declare Shell API prototypes, falling back to explorer /select: %1"
            ).replace("%1", str(exc))
        )
        return False

    pidl = shell32.ILCreateFromPathW(path)
    if not pidl:
        return False
    try:
        return shell32.SHOpenFolderAndSelectItems(pidl, 0, None, 0) == 0
    except Exception as exc:  # noqa: BLE001 API 不可用时回退 explorer
        logger.warning(
            translate_ui(
                "SHOpenFolderAndSelectItems failed, falling back to explorer /select: %1"
            ).replace("%1", str(exc))
        )
        return False
    finally:
        shell32.ILFree(pidl)


def open_file_location(path: str) -> bool:
    '\u5728\u6587\u4ef6\u7ba1\u7406\u5668\u4e2d\u6253\u5f00\u6587\u4ef6\u6240\u5728\u76ee\u5f55\u5e76\u9009\u4e2d\u8be5\u6587\u4ef6\uff08\u8de8\u5e73\u53f0\uff09\u3002\n\n    Windows \u4f18\u5148\u8d70 Shell API ``SHOpenFolderAndSelectItems``\uff1a\u6253\u5f00\u76ee\u6807\u76ee\u5f55\u5e76\n    **\u771f\u6b63\u9ad8\u4eae\u8be5\u6587\u4ef6**\u3002``Popen(["explorer", "/select,\u2026"])`` \u5217\u8868\u5f62\u5f0f\u5728\u8def\u5f84\u542b\n    \u7a7a\u683c\u65f6\u4f1a\u88ab subprocess \u6574\u4f53\u52a0\u5f15\u53f7\uff0cexplorer \u89e3\u6790\u5931\u8d25\u9000\u5316\u6210\u53ea\u5f00\u300c\u6587\u6863\u300d\uff0c\n    \u6545 explorer \u4ec5\u4f5c API \u5931\u8d25\u515c\u5e95\uff08\u5b57\u7b26\u4e32\u5f62\u5f0f\uff0c\u8def\u5f84\u72ec\u7acb\u52a0\u5f15\u53f7\uff09\u3002\n    macOS\uff1a``open -R``\uff1bLinux \u9000\u5316\u4e3a\u6253\u5f00\u6240\u5728\u76ee\u5f55\uff08``xdg-open``\uff09\u3002\n    \u8def\u5f84\u4e0d\u5b58\u5728\u65f6\u8fd4\u56de False\uff0c\u8c03\u7528\u65b9\u636e\u6b64\u7ed9\u51fa\u63d0\u793a\u3002\u4ec5\u4f7f\u7528\u6807\u51c6\u5e93\uff0c\u4e0d\u4f9d\u8d56 UI \u5c42\u3002\n'
    if not path or not os.path.exists(path):
        return False
    full = os.path.normpath(os.path.abspath(path))
    folder = os.path.dirname(full)
    try:
        if sys.platform.startswith("win"):
            if _select_in_explorer(full):
                return True
            # 兜底：字符串形式不经 Popen 重新加引号，路径部分自带引号
            subprocess.Popen(f'explorer /select,"{full}"')
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-R", path])
        else:
            subprocess.Popen(["xdg-open", folder])
        return True
    except OSError:
        return False
