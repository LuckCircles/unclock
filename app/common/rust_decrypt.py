"um-cli-rs \u89e3\u5bc6\u6d41\u7a0b\u7684\u7eaf\u903b\u8f91\u5c42\uff08\u4e0d\u4f9d\u8d56 UI / Qt\uff09\u3002\n\n\u501f\u9274\u5b98\u65b9 um-conv \u7684\u5206\u5de5\uff0c\u4f46\u6309\u672c\u9879\u76ee\u5b9e\u9645\u6536\u655b\uff1a\n\n- \u53ea\u7528 um-cli-rs \u5b98\u65b9\u652f\u6301\u7684\u56db\u7c7b\u6e90\uff1aNCM\u3001KGM/KGG/VPR\u3001KWM\u3001QMC2\n  \uff08`.mflac*` / `.mgg*` / `.mmp4`\uff09\u3002\u5176\u4f59\u52a0\u5bc6\u540e\u7f00\u8bf7\u5207\u6362\u56de um \u5f15\u64ce\u3002\n- ``-I / --info-only`` \u5148\u63a2\u6d4b JSON\uff0c\u518d\u51b3\u5b9a\u662f\u5426\u9700\u8981\u5916\u90e8\u5bc6\u94a5\uff0c\u907f\u514d\u628a ekey\n  \u6253\u8fdb\u8fd0\u884c\u65e5\u5fd7\uff1b\u63a2\u6d4b\u4e0e\u6267\u884c\u5206\u79bb\u662f\u5b98\u65b9\u5b9e\u73b0\u7684\u6838\u5fc3\u4f18\u5316\u3002\n- QMC2 \u7684 MusicEx \u7c7b\u578b\u5728\u65e0\u5185\u5d4c ekey \u65f6\u624d\u8c03\u7528 qmpc-mmkv-cli\uff0cexit=5 \u91cd\u8bd5 5 \u6b21\uff1b\n  PCv1 \u8981\u6c42 ekey \u2265100 \u5b57\u7b26\uff1bQTag \u5fc5\u987b\u5185\u5d4c\uff1bSTag \u9700\u8981 ADB\uff08\u672c\u9879\u76ee\u672a\u63a5\u5165\uff09\u3002\n- KGM v5 \u4ece\u672c\u673a KGMusicV3.db \u53d6\u5bc6\u94a5\uff1b\u6570\u636e\u5e93\u82e5\u52a0\u5bc6\uff0c\u501f um-cli-rs \u89e3\u5230\u4e34\u65f6\n  SQLite \u540e\u7528\u6807\u51c6\u5e93 sqlite3 \u53ea\u8bfb\u67e5\u8be2\u3002KWM v2 \u9700\u8981 ADB\uff0c\u6682\u4e0d\u652f\u6301\u3002\n- \u89e3\u5bc6\u4ea7\u7269\u5148\u5199\u4e34\u65f6\u76ee\u5f55\uff0c\u518d\u7528 ffmpeg \u63a2\u6d4b\u771f\u5b9e demuxer \u51b3\u5b9a\u6269\u5c55\u540d\u5e76\u539f\u5b50\u843d\u76d8\uff0c\n  \u907f\u514d\u300c.flac \u540e\u7f00\u88c5 mp3 \u5185\u5bb9\u300d\u7684\u9519\u547d\u540d\u3002\n"

import json
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile
import threading
from pathlib import Path

from .i18n import translate_ui
from .task_planner import QMC_SUFFIXES
from .utils import decode_process_output

_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
_TIMEOUT_S = 30

_KGM_SUFFIXES = (".kgm", ".vpr", ".kgg", ".kgma", ".kgm.flac", ".kgg.flac")
_QMC2_SUFFIXES = tuple(s for s in QMC_SUFFIXES if s.startswith((".mflac", ".mgg")) or s == ".mmp4")
_QMC1_SUFFIXES = tuple(s for s in QMC_SUFFIXES if s not in _QMC2_SUFFIXES)

# ffmpeg demuxer 名 → 输出扩展名（与官方 avconv/detect.go 一致）
_DEMUXER_EXT = {
    "flac": ".flac",
    "wav": ".wav",
    "ogg": ".ogg",
    "mp4": ".m4a",
    "aac": ".aac",
    "mp3": ".mp3",
    "matroska": ".mkv",
    "webm": ".webm",
    "asf": ".wma",
}
_RE_INPUT = re.compile(r"(?m)^Input #0, ([^,\r\n]+)")

# KGM v5 密钥库缓存：同一会话里 KGMusicV3.db 基本不变，但旧实现每解密一个
# v5 文件都要「探测库是否加密 → 可能解密临时库 → 全表 fetchall → 线性查找」。
# 按 (db 路径, mtime_ns) 缓存整张 audioHash→EncryptionKey 映射，文件变化即失效；
# 有上限防止用户切换多个配置目录时无限增长。锁内完成首次加载，避免并发
# 解密时多个线程同时重复起子进程。
_KGM_V5_CACHE: dict[tuple[str, int], dict[str, str]] = {}
_KGM_V5_CACHE_MAX = 4
_KGM_V5_LOCK = threading.Lock()


class RustEngineError(RuntimeError):
    "um-cli-rs \u5f15\u64ce\u65e0\u6cd5\u7ee7\u7eed\u89e3\u5bc6\u5f53\u524d\u6587\u4ef6\u3002"


def subcommand_for(path: str) -> str | None:
    "\u6309\u540e\u7f00\u9009\u62e9 um-cli-rs \u5b50\u547d\u4ee4\uff1b\u8fd4\u56de None \u8868\u793a\u8be5\u683c\u5f0f\u4e0d\u5728 Rust \u5f15\u64ce\u8303\u56f4\u3002"
    lower = str(path).lower()
    if lower.endswith(".ncm"):
        return "ncm"
    if any(lower.endswith(s) for s in _KGM_SUFFIXES):
        return "kgm"
    if lower.endswith(".kwm"):
        return "kuwo"
    if any(lower.endswith(s) for s in _QMC2_SUFFIXES):
        return "qmc2"
    if any(lower.endswith(s) for s in _QMC1_SUFFIXES):
        raise RustEngineError(
            translate_ui(
                "This QQ Music format is QMCv1, which the official um-cli-rs flow does not cover; please switch back to the um engine"
            )
        )
    return None


def supported_formats() -> tuple[str, ...]:
    "\u7528\u4e8e\u8bbe\u7f6e\u9875\u63d0\u793a / \u6587\u6863\uff0c\u5217\u51fa Rust \u5f15\u64ce\u5b9e\u9645\u53ef\u5904\u7406\u7684\u540e\u7f00\u3002"
    return (".ncm", *_KGM_SUFFIXES, ".kwm", *_QMC2_SUFFIXES)


def resolve_temp_root(temp_dir: str = "") -> str | None:
    "\u8fd4\u56de\u53ef\u7528\u7684\u4e34\u65f6\u6839\u76ee\u5f55\uff1b\u65e0\u6548\uff08\u7a7a/\u4e0d\u5b58\u5728/\u975e\u76ee\u5f55/\u65e0\u5199\u6743\u9650\uff09\u8fd4\u56de None\u3002\n\n    None \u8ba9\u8c03\u7528\u65b9\u56de\u9000 ``tempfile`` \u7684\u7cfb\u7edf\u4e34\u65f6\u76ee\u5f55\u2014\u2014\u7528\u6237\u6307\u5b9a\u7684\u76d8\u53ef\u80fd\u6389\u7ebf\uff0c\n    \u89e3\u5bc6\u94fe\u4e0d\u80fd\u56e0\u6b64\u6574\u4f53\u5931\u8d25\u3002\u501f\u9274\u5b98\u65b9 um-conv \u7684 ``tempDir`` \u8bbe\u7f6e\u8bed\u4e49\u3002\n"
    if not temp_dir:
        return None
    try:
        root = Path(temp_dir)
        if not root.is_dir():
            return None
        # 真正的可写探测放在创建子目录时（mkdtemp 失败会抛 OSError）
        return str(root)
    except OSError:
        return None


def prepare_rust_job(path: str, basename: str, temp_dir: str = "") -> dict:
    "\u4e3a\u4e00\u4e2a\u4efb\u52a1\u51c6\u5907\u4e34\u65f6\u76ee\u5f55\u3001\u8f93\u51fa\u8def\u5f84\u4e0e\u9996\u9636\u6bb5\u547d\u4ee4\u3002\n\n    \u8fd4\u56de\u7684 ``stage`` \u4e3a ``decrypt``\uff08NCM \u53ef\u76f4\u63a5\u89e3\u5bc6\uff09\u6216 ``probe``\uff08\u5148 ``-I``\uff09\u3002\n    ``temp_dir`` \u662f\u7528\u6237\u6307\u5b9a\u7684\u4e34\u65f6\u6839\u76ee\u5f55\uff1b\u65e0\u6548\u65f6\u56de\u9000\u7cfb\u7edf\u4e34\u65f6\u76ee\u5f55\u3002\n"
    subcmd = subcommand_for(path)
    if subcmd is None:
        raise RustEngineError(
            translate_ui("um-cli-rs does not support this file format: %1").replace(
                "%1", str(Path(path).name)
            )
        )

    root = resolve_temp_root(temp_dir)
    try:
        tmp_dir = Path(tempfile.mkdtemp(prefix="umrs-", dir=root))
    except OSError:
        # 指定目录不可写 / 中途掉线：回退系统临时目录，不让整批解密失败
        tmp_dir = Path(tempfile.mkdtemp(prefix="umrs-"))
    dest = tmp_dir / f"{basename}.decrypted"
    sidecars: tuple[str, ...] = ()
    if subcmd == "ncm":
        # 官方参数：同时导出封面与原始 JSON 元信息，随后由本模块清理旁路文件。
        cover = tmp_dir / f"{basename}.cover"
        meta = tmp_dir / f"{basename}.metadata.json"
        args = [
            "ncm",
            "--output",
            str(dest),
            "-c",
            str(cover),
            "-m",
            str(meta),
            "--",
            path,
        ]
        sidecars = (str(cover), str(meta))
        stage = "decrypt"
    else:
        args = [subcmd, "-I", "--", path]
        stage = "probe"
    return {
        "subcommand": subcmd,
        "args": args,
        "stage": stage,
        "dest": str(dest),
        "sidecars": sidecars,
        "tmp_dir": str(tmp_dir),
    }


def parse_probe(subcommand: str, text: str) -> dict:
    "\u89e3\u6790 ``-I`` \u7684 JSON \u8f93\u51fa\uff1b\u5931\u8d25\u65f6\u629b RustEngineError\u3002"
    try:
        info = json.loads(text.strip())
    except (ValueError, TypeError) as exc:
        raise RustEngineError(
            translate_ui("Failed to parse probe output from %1 (not valid JSON): %2")
            .replace("%1", str(subcommand))
            .replace("%2", str(exc))
        ) from exc
    if not isinstance(info, dict):
        raise RustEngineError(
            translate_ui("%1 probe result is not a JSON object").replace("%1", str(subcommand))
        )
    return info


def decrypt_args_for(
    subcommand: str,
    path: str,
    dest: str,
    info: dict,
    qmpc_path: str,
    rust_path: str,
    temp_dir: str = "",
) -> list[str]:
    "\u6839\u636e\u63a2\u6d4b\u7ed3\u679c\u6784\u9020\u7b2c\u4e8c\u9636\u6bb5\u89e3\u5bc6\u547d\u4ee4\uff08\u5b98\u65b9 -I \u2192 --ekey \u2192 --output\uff09\u3002"
    if subcommand == "qmc2":
        ekey = _qmc2_ekey(info, path, qmpc_path)
        return ["qmc2", "--ekey", ekey, "--output", dest, "--", path]

    if subcommand == "kgm":
        try:
            version = int(info.get("cryptoVersion", 0))
        except (TypeError, ValueError) as exc:
            raise RustEngineError(
                translate_ui("Kugou audio info is missing cryptoVersion")
            ) from exc
        key = ""
        if version in (2, 3):
            pass
        elif version == 5:
            audio_hash = str(info.get("audioHash") or "")
            if not audio_hash:
                raise RustEngineError(translate_ui("Kugou v5 audio info is missing audioHash"))
            key = _kgm_v5_key(audio_hash, rust_path, temp_dir)
        else:
            raise RustEngineError(
                translate_ui("Unsupported Kugou encryption version %1").replace("%1", str(version))
            )
        args = ["kgm", "--output", dest]
        if key:
            args.extend(["--ekey", key])
        return args + ["--", path]

    if subcommand == "kuwo":
        try:
            version = int(info.get("version", 0))
        except (TypeError, ValueError) as exc:
            raise RustEngineError(translate_ui("Kuwo audio info is missing version")) from exc
        if version == 1:
            key = ""
        elif version == 2:
            raise RustEngineError(
                translate_ui(
                    "Kuwo v2 requires ADB to read the key from the device; ADB is not integrated in this project. Please switch back to the um engine"
                )
            )
        else:
            raise RustEngineError(
                translate_ui("Unsupported Kuwo encryption version %1").replace("%1", str(version))
            )
        args = ["kuwo", "--output", dest]
        if key:
            args.extend(["--ekey", key])
        return args + ["--", path]

    raise RustEngineError(translate_ui("Unknown subcommand: %1").replace("%1", str(subcommand)))


def _qmc2_ekey(info: dict, path: str, qmpc_path: str) -> str:
    "QMC2 ekey \u5206\u6d41\uff1aPCv1/QTag \u7528\u5185\u5d4c\u503c\uff0cMusicEx \u7f3a\u503c\u65f6\u67e5 qmpc\u3002"
    metadata_type = str(info.get("metadataType") or "")
    ekey = str(info.get("ekey") or "")
    if metadata_type == "STag":
        raise RustEngineError(
            translate_ui(
                "QMC2 STag requires ADB to read the key from the device; ADB is not integrated in this project. Please switch back to the um engine"
            )
        )
    if metadata_type == "PCv1" and len(ekey) < 100:
        raise RustEngineError(
            translate_ui("PCv1 ekey missing or too short (len=%1, need ≥100)").replace(
                "%1", str(len(ekey))
            )
        )
    if metadata_type == "MusicEx" and not ekey:
        if not qmpc_path or not os.path.isfile(qmpc_path):
            raise RustEngineError(
                translate_ui("No embedded ekey in MusicEx file, and qmpc-mmkv-cli is unavailable")
            )
        media_name = str(info.get("musicexMediaFilename") or Path(path).name)
        return _fetch_musicex_ekey(qmpc_path, media_name, retries=5)
    if not ekey:
        raise RustEngineError(
            translate_ui("No ekey in QMC2 probe result (metadataType=%1)").replace(
                "%1", str(metadata_type or translate_ui("unknown"))
            )
        )
    return ekey


def _fetch_musicex_ekey(qmpc_path: str, media_filename: str, retries: int = 5) -> str:
    "\u8c03\u7528 qmpc \u53d6 MusicEx ekey\uff1bstdout \u4e3a key/value \u4ea4\u66ff\u884c\uff0cexit=5 \u91cd\u8bd5\u3002"
    for attempt in range(retries + 1):
        try:
            result = subprocess.run(
                [qmpc_path, "-o", "-", "-f", "plaintext", "-F", media_filename],
                capture_output=True,
                creationflags=_NO_WINDOW,
                timeout=_TIMEOUT_S,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise RustEngineError(
                translate_ui("Failed to call qmpc-mmkv-cli: %1").replace("%1", str(exc))
            ) from exc
        lines = [
            line.strip()
            for line in decode_process_output(result.stdout).splitlines()
            if line.strip()
        ]
        pairs = dict(zip(lines[0::2], lines[1::2], strict=False))
        value = pairs.get(media_filename, "")
        if result.returncode == 0 and value:
            return value
        if result.returncode == 5 and attempt < retries:
            continue  # CRC read error / read-on-write，官方同样重试
        detail = decode_process_output(result.stderr).strip()
        raise RustEngineError(
            translate_ui("qmpc failed to extract ekey for %1 (exit=%2)%3")
            .replace("%1", str(media_filename))
            .replace("%2", str(result.returncode))
            .replace("%3", (translate_ui(": ") + str(detail)) if detail else "")
        )
    raise RustEngineError(translate_ui("qmpc still did not obtain ekey after retries"))


def _load_kgm_v5_keys(db_path: Path, rust_path: str, temp_dir: str) -> dict[str, str]:
    "\u63a2\u6d4b/\u5fc5\u8981\u65f6\u89e3\u5bc6\u9177\u72d7\u5bc6\u94a5\u5e93\uff0c\u4e00\u6b21\u6027\u8fd4\u56de\u6574\u5f20 audioHash\u2192\u5bc6\u94a5\u6620\u5c04\u3002"
    read_path = db_path
    temp_db: Path | None = None
    try:
        probe = subprocess.run(
            [rust_path, "kgm", "-I", "--file-mode", "db", "--", str(db_path)],
            capture_output=True,
            creationflags=_NO_WINDOW,
            timeout=_TIMEOUT_S,
        )
        if probe.returncode == 0:
            try:
                db_info = json.loads(decode_process_output(probe.stdout).strip())
            except ValueError:
                db_info = {}
            if db_info.get("encrypted"):
                fd, name = tempfile.mkstemp(
                    prefix="umrs-kgm-", suffix=".db", dir=resolve_temp_root(temp_dir)
                )
                os.close(fd)
                temp_db = Path(name)
                decoded = subprocess.run(
                    [
                        rust_path,
                        "kgm",
                        "--file-mode",
                        "db",
                        "--output",
                        str(temp_db),
                        "--",
                        str(db_path),
                    ],
                    capture_output=True,
                    creationflags=_NO_WINDOW,
                    timeout=_TIMEOUT_S,
                )
                if decoded.returncode != 0:
                    raise RustEngineError(
                        translate_ui("um-cli-rs failed to decrypt the Kugou key database")
                    )
                read_path = temp_db

        conn = sqlite3.connect(f"file:{read_path.as_posix()}?mode=ro", uri=True)
        try:
            rows = conn.execute(
                "SELECT EncryptionKeyId, EncryptionKey FROM ShareFileItems "
                "WHERE EncryptionKey IS NOT NULL AND EncryptionKey != ''"
            ).fetchall()
        finally:
            conn.close()
    except RustEngineError:
        raise
    except (OSError, sqlite3.Error, subprocess.SubprocessError, ValueError) as exc:
        raise RustEngineError(
            translate_ui("Failed to read Kugou key database: %1").replace("%1", str(exc))
        ) from exc
    finally:
        if temp_db is not None:
            temp_db.unlink(missing_ok=True)

    return {str(key_id): str(value) for key_id, value in rows if value}


def _kgm_v5_key(audio_hash: str, rust_path: str, temp_dir: str = "") -> str:
    "\u4ece\u9177\u72d7\u672c\u5730 KGMusicV3.db \u8bfb\u53d6 audioHash \u2192 EncryptionKey\uff08\u5e26\u8fdb\u7a0b\u7ea7\u7f13\u5b58\uff09\u3002"
    appdata = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    db_path = Path(appdata) / "Kugou8" / "KGMusicV3.db"
    if not db_path.is_file():
        raise RustEngineError(
            translate_ui("Local Kugou key database not found: %1").replace("%1", str(db_path))
        )

    cache_key = (str(db_path), db_path.stat().st_mtime_ns)
    with _KGM_V5_LOCK:
        keys = _KGM_V5_CACHE.get(cache_key)
        if keys is None:
            keys = _load_kgm_v5_keys(db_path, rust_path, temp_dir)
            _KGM_V5_CACHE[cache_key] = keys
            if len(_KGM_V5_CACHE) > _KGM_V5_CACHE_MAX:
                oldest = next(iter(_KGM_V5_CACHE))
                if oldest != cache_key:
                    del _KGM_V5_CACHE[oldest]

    value = keys.get(str(audio_hash))
    if value:
        return value
    raise RustEngineError(
        translate_ui("No key for audioHash=%1 found in Kugou key database").replace(
            "%1", str(audio_hash)
        )
    )


def detect_output_extension(ffmpeg_path: str, decrypted: str, path: str) -> str:
    "\u7528 ffmpeg \u63a2\u6d4b\u89e3\u5bc6\u4ea7\u7269\u7684\u771f\u5b9e demuxer\uff1b\u5931\u8d25\u65f6\u6309\u6e90\u540e\u7f00\u515c\u5e95\u3002"
    if ffmpeg_path and os.path.isfile(ffmpeg_path):
        try:
            result = subprocess.run(
                [ffmpeg_path, "-hide_banner", "-nostdin", "-i", "file:" + decrypted],
                capture_output=True,
                creationflags=_NO_WINDOW,
                timeout=_TIMEOUT_S,
            )
        except (OSError, subprocess.SubprocessError):
            result = None
        if result is not None:
            text = "\n".join(
                filter(
                    None,
                    (
                        decode_process_output(result.stderr),
                        decode_process_output(result.stdout),
                    ),
                )
            )
            match = _RE_INPUT.search(text)
            if match:
                demuxers = match.group(1)
                is_webm = "webm" in demuxers.lower() and str(path).lower().endswith(".webm")
                for demuxer in demuxers.split(","):
                    key = demuxer.strip().lower()
                    if is_webm and key == "matroska":
                        continue
                    if key in _DEMUXER_EXT:
                        return _DEMUXER_EXT[key]
    lower = str(path).lower()
    if lower.endswith(".ogg") or lower.endswith(".qmcogg"):
        return ".ogg"
    if lower.endswith(".m4a") or lower.endswith(".mgg"):
        return ".m4a"
    if any(lower.endswith(s) for s in (".qmc0", ".qmc3", ".tkm", ".tm0", ".tm2", ".tm3", ".tm6")):
        return ".mp3"
    return ".flac"


def finalize_output(
    decrypted: str,
    basename: str,
    output_dir: str,
    fallback_dir: str,
    ffmpeg_path: str,
    reconvert: bool,
    source_path: str,
) -> tuple[str | None, bool]:
    "\u628a\u4e34\u65f6\u4ea7\u7269\u843d\u5230\u76ee\u6807\u76ee\u5f55\uff0c\u8fd4\u56de ``(\u6700\u7ec8\u8def\u5f84, \u662f\u5426\u8df3\u8fc7)``\u3002"
    src = Path(decrypted)
    if not src.is_file() or src.stat().st_size == 0:
        return None, False
    ext = detect_output_extension(ffmpeg_path, decrypted, source_path)
    target_dir = Path(output_dir or fallback_dir)
    target = target_dir / f"{basename}{ext}"
    if target.exists() and not reconvert:
        src.unlink(missing_ok=True)
        return None, True
    target_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(target))
    return str(target), False


def prepare_temp_cache(temp_dir: str) -> int:
    "\u786e\u4fdd\u4e34\u65f6\u7f13\u5b58\u6839\u76ee\u5f55\u5b58\u5728\uff0c\u5e76\u6e05\u7406\u672c\u5de5\u5177\u6b8b\u7559\uff1b\u8fd4\u56de\u6e05\u7406\u9879\u6570\u3002\n\n    \u53ea\u5904\u7406\u540d\u5b57\u4ee5 ``umrs-`` \u5f00\u5934\u7684\u6761\u76ee\uff08\u89e3\u5bc6\u4efb\u52a1\u76ee\u5f55\u3001KGM \u4e34\u65f6\u6570\u636e\u5e93\uff09\uff0c\n    \u4e0d\u78b0\u7528\u6237\u653e\u5728\u540c\u4e00\u76ee\u5f55\u4e0b\u7684\u5176\u4ed6\u6587\u4ef6\uff1b\u91cd\u590d\u8c03\u7528\u5b89\u5168\u3002\n"
    if not temp_dir:
        return 0

    root = Path(temp_dir).expanduser()
    try:
        root.mkdir(parents=True, exist_ok=True)
        entries = list(root.iterdir())
    except OSError:
        return 0

    removed = 0
    for entry in entries:
        if not entry.name.startswith("umrs-"):
            continue
        try:
            if entry.is_symlink() or not entry.is_dir():
                entry.unlink(missing_ok=True)
            else:
                shutil.rmtree(entry)
        except OSError:
            continue
        removed += 1
    return removed


def cleanup_temp(tmp_dir: str) -> None:
    "\u6e05\u7406\u4e34\u65f6\u76ee\u5f55\uff08\u542b\u65c1\u8def\u5c01\u9762 / \u5143\u4fe1\u606f\uff09\uff0c\u652f\u6301\u91cd\u590d\u8c03\u7528\u3002"
    if not tmp_dir:
        return
    shutil.rmtree(tmp_dir, ignore_errors=True)
