"\u97f3\u9891\u6587\u4ef6\u5143\u6570\u636e\u63a2\u6d4b\uff08\u7eaf\u903b\u8f91\u5c42\uff0c\u4e0d\u4f9d\u8d56\u4efb\u4f55 UI\uff09\u3002\n\n\u8c03\u7528\u5185\u7f6e ffmpeg \u7684 ``-i`` \u63a2\u6d4b\u6a21\u5f0f\u89e3\u6790\u6587\u4ef6\u5143\u6570\u636e\uff1a\u65f6\u957f\u3001\u6574\u4f53\u7801\u7387\u3001\u7f16\u7801\u3001\n\u91c7\u6837\u7387\u3001\u58f0\u9053\uff0c\u4ee5\u53ca id3/vorbis \u6807\u7b7e\u4e2d\u7684\u6807\u9898/\u827a\u672f\u5bb6/\u4e13\u8f91\u3002ffmpeg \u63a2\u6d4b\u53ea\u8bfb\u53d6\n\u6587\u4ef6\u5934\u3001\u4e0d\u89e3\u7801\u6574\u8f68\uff0c\u5355\u6587\u4ef6\u901a\u5e38\u51e0\u5341\u6beb\u79d2\uff1b\u4efb\u4f55\u5931\u8d25\uff08\u6587\u4ef6\u4e0d\u5b58\u5728\u3001\u635f\u574f\u3001\u8d85\u65f6\u3001\nffmpeg \u7f3a\u5931\uff09\u90fd\u9759\u9ed8\u8fd4\u56de\u7a7a\u5b57\u5178\uff0c\u7edd\u4e0d\u629b\u5f02\u5e38\u6253\u65ad\u8c03\u7528\u65b9\uff08\u4fe1\u606f\u67e5\u770b\u662f\u9644\u52a0\u80fd\u529b\uff0c\n\u4e0d\u5e94\u5f71\u54cd\u5217\u8868\u4e3b\u6d41\u7a0b\uff09\u3002\n\n\u5c01\u9762\u4e0d\u518d\u7531\u672c\u6a21\u5757\u63d0\u53d6\uff1a``probe_media`` \u53ea\u8d1f\u8d23\u6c47\u603b\uff0c\u5c01\u9762\u4ea4\u7ed9 ``cover_loader``\n\u7684\u6807\u7b7e\u5757\u76f4\u8bfb\uff08\u6beb\u79d2\u7ea7\uff09\uff0c\u5143\u6570\u636e\u4ecd\u8d70\u4e00\u6b21 ffmpeg\u3002Windows \u4e0b\u5fc5\u987b\u7528\nCREATE_NO_WINDOW \u6291\u5236\u63a7\u5236\u53f0\u9ed1\u6846\uff1bstderr \u9700\u6309\u591a\u7f16\u7801\u89e3\u7801\uff08\u4e2d\u6587\u6807\u7b7e\u5728 GBK\n\u7cfb\u7edf\u4e0a\u53ef\u80fd\u662f cp936\uff09\u3002\n"

import os
import re
import subprocess

from .cover_loader import extract_cover_bytes
from .i18n import translate_ui
from .utils import decode_process_output

# 单文件探测超时（秒）：本地进程通常几十毫秒，超时多为损坏文件或慢速设备
_PROBE_TIMEOUT = 3.0

# 缺失值占位：对话框统一用它显示「—」
UNKNOWN = "—"

# ffmpeg -i 输出解析正则（基于实测输出格式，mp3/flac/m4a/wav 均验证）
#   Duration: 00:00:03.50, start: 0.025057, bitrate: 195 kb/s
_RE_DURATION = re.compile(r"Duration:\s*(\d+):(\d+):([\d.]+)")
_RE_BITRATE = re.compile(r"bitrate:\s*(\d+)\s*kb/s")
#   Stream #0:0: Audio: mp3 (mp3float), 44100 Hz, mono, fltp, 192 kb/s
#   Stream #0:0: Audio: flac, 44100 Hz, mono, s32 (24 bit)
_RE_AUDIO_STREAM = re.compile(r"Stream #\d+:\d+[^\n]*?Audio:\s*([^\n]+)", re.IGNORECASE)
_RE_SAMPLE_RATE = re.compile(r"(\d+)\s*Hz")
_RE_STREAM_BITRATE = re.compile(r"(\d+)\s*kb/s")
# 元数据块中的 key : value（title/artist/album），key 前的空白 + 冒号对齐
#   title           : 测试标题
_RE_TAG = re.compile(r"^\s*(title|artist|album)\s*:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)

# 声道英文 → 显示文案（ffmpeg 输出 mono / stereo / 5.1 等）
_CHANNELS = {"mono": "Mono", "stereo": "Stereo", "5.1": "5.1 channels", "7.1": "7.1 channels"}


def _parse_media_text(text: str) -> dict:
    "\u4ece ffmpeg \u63a2\u6d4b\u8f93\u51fa\u6587\u672c\u89e3\u6790\u5143\u6570\u636e\u5b57\u5178\uff08\u4e0d\u542b\u5c01\u9762\uff09\u3002\n\n    ffmpeg \u63a2\u6d4b\u4fe1\u606f\u5199\u5728 stderr\uff1b\u65e0\u5c01\u9762\u65f6\u53ef\u80fd\u4ee5\u975e 0 \u9000\u51fa\u4f46\u6587\u672c\u4ecd\u5b8c\u6574\uff0c\n    \u6545\u8c03\u7528\u65b9\u53ea\u51ed\u6587\u672c\u662f\u5426\u6709\u6548\u5224\u65ad\uff0c\u4e0d\u770b returncode\u3002\n"
    info = {}
    if "Input #" not in text and "Duration:" not in text:
        return info

    # 时长：转为 mm:ss / h:mm:ss（去掉百分秒，展示层更清爽）
    m = _RE_DURATION.search(text)
    if m:
        h, minute, sec = int(m.group(1)), int(m.group(2)), float(m.group(3))
        sec_i = int(sec)
        info["duration"] = f"{h}:{minute:02d}:{sec_i:02d}" if h else f"{minute}:{sec_i:02d}"
    # 整体码率
    m = _RE_BITRATE.search(text)
    if m:
        info["bitrate"] = f"{m.group(1)} kb/s"
    # 音频流：编码 / 采样率 / 声道 / 流码率（取第一个 Audio 流）
    m = _RE_AUDIO_STREAM.search(text)
    if m:
        stream = m.group(1)
        codec = stream.split(",", 1)[0].strip()
        # 去掉括号内的实现别名，如 "mp3 (mp3float)" → "mp3"
        codec = re.sub(r"\s*\([^)]*\)", "", codec).strip()
        if codec:
            info["codec"] = codec.upper()
        mh = _RE_SAMPLE_RATE.search(stream)
        if mh:
            info["sample_rate"] = f"{mh.group(1)} Hz"
        # 声道可能是 "mono" / "stereo" / "5.1"，出现在采样率之后的逗号段
        for seg in stream.split(",")[1:]:
            key = seg.strip().lower()
            if key in _CHANNELS:
                # 映射值为英文源文，显示时按当前语言翻译
                info["channels"] = translate_ui(_CHANNELS[key])
                break
        mb = _RE_STREAM_BITRATE.search(stream)
        if mb:
            info["codec_bitrate"] = f"{mb.group(1)} kb/s"
    # id3/vorbis 标签
    for key, value in _RE_TAG.findall(text):
        field = key.lower()
        if value.strip() and field not in info:
            info[field] = value.strip()
    return info


def _run_ffmpeg(ffmpeg_path: str, cmd_suffix: list) -> "subprocess.CompletedProcess | None":
    "\u6267\u884c ffmpeg \u63a2\u6d4b\u5e76\u8fd4\u56de\u7ed3\u679c\uff1b\u8def\u5f84\u65e0\u6548 / \u8d85\u65f6 / \u7cfb\u7edf\u9519\u8bef\u8fd4\u56de None\u3002"
    if not ffmpeg_path or not os.path.isfile(ffmpeg_path):
        return None
    cmd = [ffmpeg_path, "-hide_banner", "-i", cmd_suffix[0]] + cmd_suffix[1:]
    kwargs = {
        "stdout": subprocess.PIPE,
        "stderr": subprocess.PIPE,
        "timeout": _PROBE_TIMEOUT,
    }
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        return subprocess.run(cmd, **kwargs)
    except (OSError, subprocess.SubprocessError):
        return None


def probe_audio_info(ffmpeg_path: str, audio_path: str) -> dict:
    "\u63a2\u6d4b\u5355\u4e2a\u97f3\u9891\u6587\u4ef6\u7684\u5143\u6570\u636e\uff08\u4e0d\u542b\u5c01\u9762\uff09\uff0c\u5931\u8d25\u8fd4\u56de\u7a7a dict\u3002\n\n    \u4f9b\u300c\u67e5\u770b\u4fe1\u606f\u300d\u5bf9\u8bdd\u6846\u540c\u6b65\u8c03\u7528\u3002\u8fd4\u56de\u5b57\u6bb5\u89c1 ``_parse_media_text``\u3002\n"
    if not audio_path or not os.path.isfile(audio_path):
        return {}
    result = _run_ffmpeg(ffmpeg_path, [audio_path])
    if result is None:
        return {}
    return _parse_media_text(decode_process_output(result.stderr or b""))


def probe_media(ffmpeg_path: str, audio_path: str) -> tuple:
    "\u8fd4\u56de ``(\u539f\u59cb\u5c01\u9762\u5b57\u8282 | None, info_dict)``\uff0c\u7b7e\u540d\u4fdd\u6301\u4e0d\u53d8\u3002\n\n    B \u65b9\u6848\uff1a\u5c01\u9762\u7531 ``extract_cover_bytes`` \u76f4\u8bfb FLAC/MP3 \u6807\u7b7e\u5757\uff08\u4e0d\u542f\u8fdb\u7a0b\uff09\uff0c\n    \u5143\u6570\u636e\u4ecd\u7531 ``probe_audio_info`` \u8d77\u4e00\u6b21 ffmpeg \u63a2\u6d4b\u3002\u539f\u6765\u300c\u4e00\u6b21 ffmpeg\n    \u540c\u65f6\u51fa PNG + \u5143\u6570\u636e\u300d\u7684\u8def\u5f84\u628a\u6700\u8017\u65f6\u7684 PNG \u7f16\u7801\u7ed1\u5728\u4e86\u6bcf\u5f20\u5361\u7247\u4e0a\uff1b\u62c6\u5f00\u540e\n    \u6bcf\u5f20\u5361\u7247\u53ea\u5269\u51e0\u5341\u6beb\u79d2\u7684\u5143\u6570\u636e\u63a2\u6d4b\uff0c\u5c01\u9762\u89e3\u6790\u964d\u5230\u6beb\u79d2\u7ea7\u3002\n    \u65e0\u6cd5\u8bc6\u522b\u7684\u5bb9\u5668\u7531 ``extract_cover_bytes`` \u81ea\u884c\u56de\u9000 ffmpeg\uff08\u8f93\u51fa PNG\uff09\u3002\n\n    \u4efb\u4f55\u5931\u8d25\u8fd4\u56de ``(None, {})`` \u6216\u534a\u6210\u529f\u7ed3\u679c\uff0c\u7edd\u4e0d\u629b\u5f02\u5e38\u3002\n"
    if not audio_path or not os.path.isfile(audio_path):
        return None, {}
    cover = extract_cover_bytes(ffmpeg_path, audio_path)
    info = probe_audio_info(ffmpeg_path, audio_path)
    return cover, info


# 文件名回退解析歌手：网络下载常见「歌名 - 歌手.ext」格式，无内嵌标签时
# 用它兜底，让「按歌手归类」也能覆盖这类文件。专辑名无法从文件名可靠推断，
# 只依赖内嵌标签。
_RE_FILENAME_ARTIST = re.compile(r"\s*[-–—]\s*([^-–—\[\](),，]+?)\s*$")


def guess_artist_from_name(file_name: str) -> str:
    "\u4ece\u6587\u4ef6\u540d\u63a8\u65ad\u6b4c\u624b\u540d\uff08\u300c\u6b4c\u540d - \u6b4c\u624b\u300d\u53d6\u6700\u540e\u4e00\u6bb5\uff09\uff0c\u65e0\u6cd5\u5224\u65ad\u8fd4\u56de\u7a7a\u4e32\u3002"
    stem = os.path.splitext(os.path.basename(file_name))[0]
    m = _RE_FILENAME_ARTIST.search(stem)
    return m.group(1).strip() if m else ""
