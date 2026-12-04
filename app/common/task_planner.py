"\u89e3\u5bc6\u4efb\u52a1\u89c4\u5212\u4e0e\u5916\u90e8\u5de5\u5177\u89e3\u6790\uff08\u7eaf\u903b\u8f91\u5c42\uff0c\u4e0d\u4f9d\u8d56\u4efb\u4f55 UI\uff09\u3002\n\n\u501f\u9274\u5b98\u65b9 um-conv \u7684\u4ea4\u4e92\u7b97\u6cd5\u4f46\u6309\u672c\u9879\u76ee\u5b9e\u9645\u6536\u655b\uff1a\n\n- ``resolve_executable``\uff1a\u914d\u7f6e\u503c\u662f\u7edd\u5bf9\u8def\u5f84\u5219\u5fc5\u987b\u5b58\u5728\uff1b\u7559\u7a7a/\u4ec5\u6587\u4ef6\u540d\u65f6\u5148\u67e5\n  \u5185\u7f6e ``tools/``\uff0c\u518d\u56de\u9000 ``$PATH``\uff08Windows \u81ea\u52a8\u8865 ``.exe``\uff09\u3002\n- ``build_decrypt_plan``\uff1a\u4e00\u6b21\u626b\u63cf\u5b8c\u6210 claim\uff08\u662f\u5426\u52a0\u5bc6\uff09\u3001\u8f93\u51fa\u57fa\u540d\u8ba1\u7b97\u4e0e\n  lane \u6807\u8bb0\u3002\u9700\u8981 qmpc \u5bc6\u94a5\u7684\u6587\u4ef6\u5f52\u5165\u540c\u4e00 ``qmc`` lane \u4e32\u884c\u6267\u884c\uff0c\u5176\u4f59\u6309\n  \u53bb\u540e\u7f00\u57fa\u540d\u5206 lane \u2014\u2014 \u540c\u4e00\u8f93\u51fa\u57fa\u540d\u7684\u6587\u4ef6\u4e0d\u4f1a\u5e76\u53d1\u5199\u76d8\uff0c\u907f\u514d\u649e\u540d\u3002\n- ``resolve_parallel``\uff1a\u5b98\u65b9\u89c4\u5219\uff08\u5173\u95ed\u21921\uff1b<=0\u2192CPU \u6838\u6570\uff1b\u4e0a\u9650 256\uff09\uff0c\n  \u672c\u9879\u76ee\u518d\u6309\u5f85\u529e lane \u6570\u6536\u655b\uff0c\u907f\u514d\u5f00\u65e0\u7528 worker\u3002\n"

import os
import shutil
from dataclasses import dataclass
from pathlib import Path

from .i18n import translate_ui
from .utils import is_encrypted_file, target_basename

# QQ 音乐加密格式：需要 qmpc-mmkv-cli 取密钥，并发调用会争用同一工具，
# 借鉴官方「密钥查询串行化」的做法单独占一条 lane。
QMC_SUFFIXES = {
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
}

MAX_PARALLEL = 256
QMC_LANE = "qmc"


class ToolResolveError(RuntimeError):
    "\u914d\u7f6e\u7684\u5de5\u5177\u8def\u5f84\u65e0\u6cd5\u89e3\u6790\u4e3a\u7528\u6237\u53ef\u6267\u884c\u7684\u4e8c\u8fdb\u5236\u3002"


@dataclass(frozen=True)
class DecryptTask:
    "\u5355\u4e2a\u5f85\u89e3\u5bc6\u4efb\u52a1\u7684\u89c4\u5212\u7ed3\u679c\u3002"

    path: str
    basename: str
    lane: str

    @property
    def needs_key_lookup(self) -> bool:
        return self.lane == QMC_LANE


def is_key_lookup_file(path: str) -> bool:
    "\u662f\u5426\u5c5e\u4e8e\u9700\u8981 qmpc \u53d6\u5bc6\u94a5\u7684 QQ \u97f3\u4e50\u683c\u5f0f\u3002"
    lower = str(path).lower()
    return any(lower.endswith(suffix) for suffix in QMC_SUFFIXES)


def resolve_executable(
    configured: str, default_name: str, search_dir: str | os.PathLike | None = None
) -> str:
    "\u628a\u914d\u7f6e\u503c\u89e3\u6790\u4e3a\u771f\u5b9e\u53ef\u6267\u884c\u6587\u4ef6\u7edd\u5bf9\u8def\u5f84\u3002\n\n    - \u542b\u8def\u5f84\u5206\u9694\u7b26/\u76d8\u7b26\uff1a\u6309\u7edd\u5bf9\u8def\u5f84\u5904\u7406\uff0c\u5fc5\u987b\u5b58\u5728\uff0c\u5426\u5219\u629b ``ToolResolveError``\uff1b\n    - \u7559\u7a7a\u6216\u4ec5\u6587\u4ef6\u540d\uff1a\u5148\u67e5 ``search_dir``\uff08\u5185\u7f6e\u76ee\u5f55\uff09\uff0c\u518d\u67e5 ``$PATH``\u3002\n"
    value = (configured or "").strip()
    looks_like_path = (
        os.path.isabs(value) or bool(os.path.splitdrive(value)[0]) or "/" in value or "\\" in value
    )
    if looks_like_path:
        if os.path.isfile(value):
            return str(Path(value).resolve())
        raise ToolResolveError(
            translate_ui("Configured executable does not exist: %1").replace("%1", str(value))
        )

    name = value or default_name
    if os.name == "nt" and not name.lower().endswith(".exe"):
        name += ".exe"
    if search_dir:
        candidate = Path(search_dir) / name
        if candidate.is_file():
            return str(candidate.resolve())
    found = shutil.which(name)
    if found:
        return str(Path(found).resolve())
    raise ToolResolveError(
        translate_ui("Executable not found in built-in directories or PATH: %1").replace(
            "%1", str(name)
        )
    )


def resolve_parallel(enabled: bool, count: int) -> int:
    "\u5b98\u65b9\u5e76\u884c\u6570\u89c4\u5219\uff1a\u5173\u95ed\u21921\uff0c<=0\u2192CPU \u6838\u6570\uff0c1..256 \u539f\u6837\uff0c>256 \u622a\u65ad\u3002"
    if not enabled:
        return 1
    if count <= 0:
        count = os.cpu_count() or 1
    return max(1, min(count, MAX_PARALLEL))


def build_decrypt_plan(files) -> list[DecryptTask]:
    "\u8fc7\u6ee4\u975e\u52a0\u5bc6\u6587\u4ef6\u5e76\u751f\u6210\u4efb\u52a1\u5217\u8868\uff0c\u4fdd\u6301\u8f93\u5165\u987a\u5e8f\u3002\n\n    \u53ea\u505a\u4e00\u6b21\u540e\u7f00\u5224\u5b9a\u4e0e\u57fa\u540d\u8ba1\u7b97\uff0c\u7ed3\u679c\u4f9b\u8c03\u5ea6\u5668\u4e0e\u53c2\u6570\u6784\u9020\u590d\u7528\uff0c\u907f\u514d\n    \u300c\u89c4\u5212\u65f6\u5224\u5b9a\u4e00\u6b21\u3001\u771f\u6b63\u542f\u52a8\u65f6\u518d\u5224\u5b9a\u4e00\u6b21\u300d\u4ea7\u751f\u6f02\u79fb\u3002\n"
    tasks: list[DecryptTask] = []
    for path in files or []:
        if not is_encrypted_file(path):
            continue
        # 文件缺失仍保留任务：调度时按「跳过」收尾并推进进度信号。
        basename = target_basename(Path(path).name)
        lane = QMC_LANE if is_key_lookup_file(path) else basename.casefold()
        tasks.append(DecryptTask(str(path), basename, lane))
    return tasks
