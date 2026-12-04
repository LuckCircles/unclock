"ffmpeg \u97f3\u9891\u7f16\u7801\u5668\u63a2\u6d4b\u4e0e\u53c2\u6570\u751f\u6210\uff08\u7eaf\u903b\u8f91\uff0c\u4e0d\u4f9d\u8d56 UI\uff09\u3002\n\n\u501f\u9274\u5b98\u65b9 um-conv \u7684\u7b56\u7565\uff1a\u5148\u7528 ``ffmpeg -encoders`` \u5f97\u5230\u771f\u5b9e\u53ef\u7528\u5217\u8868\uff0c\n\u518d\u6309\u300c\u7528\u6237\u663e\u5f0f\u9009\u62e9 \u2192 \u81ea\u52a8\u964d\u7ea7\u987a\u5e8f\u300d\u89e3\u6790\u5b9e\u9645\u7f16\u7801\u5668\uff0c\u6700\u540e\u624d\u62fc\u53c2\u6570\u3002\n\u63a2\u6d4b\u7ed3\u679c\u6309 ffmpeg \u8def\u5f84\u7f13\u5b58\uff0c\u907f\u514d\u6bcf\u6b21\u8f6c\u6362/\u6bcf\u6b21\u6253\u5f00\u8bbe\u7f6e\u90fd\u542f\u8fdb\u7a0b\u3002\n"

import re
import subprocess
from pathlib import Path

from .i18n import translate_ui
from .logger import logger

# 关注的编码器，顺序即官方降级顺序：FDK 优先于内置 AAC，Opus 优先于 Vorbis
AAC_CANDIDATES = ("libfdk_aac", "aac")
OGG_CANDIDATES = ("libopus", "libvorbis")
ALL_ENCODERS = AAC_CANDIDATES + OGG_CANDIDATES

_PROBE_TIMEOUT_S = 8
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
# 形如 " A....D libfdk_aac           Fraunhofer FDK AAC ..."：
# 6 位能力标志 + 编码器名（至少两个空格后才是描述），借此排除说明行 " V..... = Video"
_ENCODER_LINE = re.compile(r"^\s[VAS][.FXBD]{5}\s+(\S+)\s{2,}")

# key = ffmpeg 路径字符串，value = 可用编码器名集合（冻结）
_cache: dict[str, frozenset[str]] = {}


def probe_encoders(ffmpeg_path: str) -> frozenset[str]:
    "\u8fd4\u56de\u8be5 ffmpeg \u53ef\u7528\u7684\u7f16\u7801\u5668\u540d\u96c6\u5408\uff1b\u63a2\u6d4b\u5931\u8d25\u8fd4\u56de\u7a7a\u96c6\u5408\u3002"
    if not ffmpeg_path:
        return frozenset()
    key = str(Path(ffmpeg_path))
    if key in _cache:
        return _cache[key]

    found: set[str] = set()
    if Path(ffmpeg_path).is_file():
        try:
            res = subprocess.run(
                [ffmpeg_path, "-hide_banner", "-encoders"],
                capture_output=True,
                creationflags=_NO_WINDOW,
                timeout=_PROBE_TIMEOUT_S,
            )
            output = (
                res.stdout.decode("utf-8", "replace") + "\n" + res.stderr.decode("utf-8", "replace")
            )
            for line in output.splitlines():
                match = _ENCODER_LINE.match(line)
                if match:
                    found.add(match.group(1))
        except (OSError, subprocess.SubprocessError) as exc:
            logger.debug(
                translate_ui("Failed to probe ffmpeg encoders: %1").replace("%1", str(exc))
            )
    available = frozenset(found)
    _cache[key] = available
    return available


def supported_hint(available: frozenset[str]) -> str:
    "\u8bbe\u7f6e\u9875\u63d0\u793a\u7528\u7684\u53ef\u8bfb\u5217\u8868\uff0c\u56fa\u5b9a\u987a\u5e8f\u4e0e\u5b98\u65b9\u4e00\u81f4\u3002"
    return " ".join(name for name in ALL_ENCODERS if name in available) or translate_ui(
        "none detected"
    )


def resolve_encoder(
    configured: str, candidates: tuple[str, ...], available: frozenset[str]
) -> str | None:
    "\u6309\u7528\u6237\u9009\u62e9\u4e0e\u964d\u7ea7\u987a\u5e8f\u8fd4\u56de\u5b9e\u9645\u53ef\u7528\u7684\u7f16\u7801\u5668\u3002\n\n    - \u663e\u5f0f\u9009\u62e9\uff1a\u4e0d\u53ef\u7528\u5219\u8fd4\u56de None\uff0c\u4e0d\u505a\u9759\u9ed8\u964d\u7ea7\uff08\u7531\u8c03\u7528\u65b9\u63d0\u793a\u7528\u6237\uff09\u3002\n    - \u81ea\u52a8\u9009\u62e9\uff1a\u6309 candidates \u987a\u5e8f\u53d6\u7b2c\u4e00\u4e2a\u53ef\u7528\u9879\uff0c\u5168\u4e0d\u53ef\u7528\u8fd4\u56de None\u3002\n"
    if configured != "auto":
        # 显式值必须既属于该类候选又确实可用，防止配置串类（如 AAC 项填了 opus）
        return configured if configured in candidates and configured in available else None
    for name in candidates:
        if name in available:
            return name
    return None


def encoding_args(aac: str | None, fdk_vbr: bool, ogg: str | None) -> dict[str, list[str]]:
    "\u751f\u6210 ffmpeg \u7f16\u7801\u53c2\u6570\uff0c\u4f9b\u540e\u7eed\u8f6c\u7801\u94fe\u8def\u4f7f\u7528\u3002\n\n    \u8d28\u91cf\u6863\u4f4d\u53d6\u5b98\u65b9\u4e2d\u7b49\u6863\uff1aFDK VBR=5 / \u5185\u7f6e AAC 192k / Opus 192k / Vorbis q6\u3002\n"
    result: dict[str, list[str]] = {}
    if aac == "libfdk_aac":
        result["aac"] = (
            ["-c:a", "libfdk_aac", "-vbr", "5"]
            if fdk_vbr
            else ["-c:a", "libfdk_aac", "-b:a", "192k"]
        )
    elif aac == "aac":
        result["aac"] = ["-c:a", "aac", "-b:a", "192k"]
    if ogg == "libopus":
        result["ogg"] = ["-c:a", "libopus", "-vbr", "on", "-b:a", "192k"]
    elif ogg == "libvorbis":
        result["ogg"] = ["-c:a", "libvorbis", "-q:a", "6"]
    return result
