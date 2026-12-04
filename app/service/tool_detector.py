"\u5de5\u5177\u68c0\u6d4b\u670d\u52a1 \u2014\u2014 \u68c0\u6d4b um / ffmpeg / qmpc / um_cli_rs \u7248\u672c\u4e0e\u53ef\u7528\u6027\uff0c\u7ed3\u679c\u7ecf\u4fe1\u53f7\u603b\u7ebf\u5e7f\u64ad\u3002\n\n\u7248\u672c\u83b7\u53d6\u987a\u5e8f\uff1a\u5148\u8bfb exe \u6587\u4ef6\u5c5e\u6027\uff08Windows \u7248\u672c\u8d44\u6e90\uff09\uff0c\u62ff\u4e0d\u5230\u518d\u6267\u884c\u547d\u4ee4\u884c\n\u7248\u672c\u53c2\u6570\u3002\u6587\u4ef6\u5c5e\u6027\u662f\u7eaf\u6587\u4ef6\u8bfb\u53d6\uff0c\u6bd4\u542f\u52a8\u5916\u90e8\u8fdb\u7a0b\u66f4\u5feb\u4e14\u65e0\u526f\u4f5c\u7528\u3002\n"

import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool

from ..common.config import cfg
from ..common.i18n import translate_ui
from ..common.logger import logger
from ..common.signal_bus import signalBus
from ..common.utils import decode_process_output
from ..common.version_info import read_file_version

# 单个工具版本探测超时（秒）：外部 exe 卡住时后台线程不再被永久占用，
# 首页四张版本卡也不会永远停在「检测中...」
_VERSION_TIMEOUT_S = 8
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


@dataclass(frozen=True)
class ToolInfo:
    "\u5355\u4e2a\u5916\u90e8\u5de5\u5177\u7684\u68c0\u6d4b\u7ed3\u679c\u3002"

    version: str
    ready: bool
    # 版本来源："文件属性" / "命令行 -v" 等，仅用于运行日志留痕
    source: str = ""


@dataclass(frozen=True)
class ToolsReport:
    "\u4e00\u6b21\u5de5\u5177\u94fe\u68c0\u6d4b\u7684\u6c47\u603b\u62a5\u544a\uff08``tools_detected`` \u4fe1\u53f7\u8f7d\u8377\uff09\u3002"

    um: ToolInfo
    ffmpeg: ToolInfo
    qmpc: ToolInfo
    um_cli_rs: ToolInfo


class _DetectTask(QRunnable):
    "\u7ebf\u7a0b\u6c60\u4efb\u52a1\uff1a\u5728\u540e\u53f0\u7ebf\u7a0b\u6267\u884c\u4e00\u6b21 ``ToolDetector.detect``\u3002\n\n    ``detect`` \u5185\u53ea\u505a\u5b50\u8fdb\u7a0b\u8c03\u7528\u4e0e\u4fe1\u53f7\u5e7f\u64ad\u2014\u2014signalBus \u63a5\u6536\u65b9\u5747\u5728 UI \u7ebf\u7a0b\uff0c\n    \u8de8\u7ebf\u7a0b\u53d1\u9001\u81ea\u52a8\u8f6c\u4e3a\u961f\u5217\u8fde\u63a5\uff0c\u5b89\u5168\u65e0\u9501\u3002\n"

    def __init__(self, detector: "ToolDetector"):
        super().__init__()
        self._detector = detector

    def run(self):
        try:
            self._detector.detect()
        except RuntimeError as exc:
            # 启动后极短窗口内退出时，解释器拆解可能与信号广播竞态
            # （Signal source has been deleted）——此时结果已无人接收，安全忽略
            logger.debug(
                translate_ui(
                    "Tool detection task exited abnormally (possible exit race): %1"
                ).replace("%1", str(exc))
            )
        except Exception as exc:  # noqa: BLE001
            # 兜底：任何未预期异常都不能让首页四张卡永远停在「检测中...」
            logger.warning(
                translate_ui("Tool detection task exception: %1").replace("%1", str(exc))
            )
            try:
                unknown = ToolInfo(translate_ui("Detection error"), False)
                signalBus.tools_detected.emit(ToolsReport(unknown, unknown, unknown, unknown))
            except RuntimeError:
                logger.debug(
                    translate_ui(
                        "Object destroyed during fallback tool-detection broadcast; ignoring"
                    )
                )


class ToolDetector(QObject):
    "\u68c0\u6d4b um.exe / ffmpeg.exe / qmpc-mmkv-cli.exe \u662f\u5426\u5b58\u5728\u5e76\u89e3\u6790\u5176\u7248\u672c\u53f7\u3002"

    def __init__(self, parent=None):
        super().__init__(parent)

    def detect(self):
        logger.info(translate_ui("Starting toolchain auto-check"))
        checks = (
            ("um", "um.exe", cfg.um_path.value, self._check_um),
            ("ffmpeg", "ffmpeg.exe", cfg.ffmpeg_path.value, self._check_ffmpeg),
            ("qmpc", "qmpc-mmkv-cli.exe", cfg.qmpc_path.value, self._check_qmpc),
            ("um_cli_rs", "um_cli_rs.exe", cfg.um_cli_rs_path.value, self._check_um_cli_rs),
        )
        infos = {}

        # 阶段一：只查 exe 是否存在，不启动任何子进程。
        # 缺失项直接落 MISS 卡片并记录日志，不进入后续版本探测。
        for key, display, path_value, _checker in checks:
            if Path(path_value).is_file():
                signalBus.log_emitted.emit(
                    f"{translate_ui('Tool file check')} {display}: {translate_ui('Present')}",
                    "info",
                )
                continue
            info = ToolInfo(self.tr("Not found"), False)
            infos[key] = info
            signalBus.log_emitted.emit(
                f"{translate_ui('Tool file check')} {display}: {translate_ui('Missing')}",
                "warning",
            )
            signalBus.tool_status.emit(key, info.version, info.ready, info.source)

        # 阶段二：仅为存在的 exe 探测版本号，逐个结果立即回填对应卡片。
        signalBus.log_emitted.emit(
            translate_ui("Tool file check finished; detecting versions"), "info"
        )
        for key, _display, _path_value, checker in checks:
            if key in infos:
                continue
            info = checker()
            infos[key] = info
            signalBus.tool_status.emit(key, info.version, info.ready, info.source)

        report = ToolsReport(**infos)
        logger.info(
            f"{translate_ui('Toolchain check finished:')} "
            f"um={translate_ui(report.um.version)}"
            f"({translate_ui('Ready' if report.um.ready else 'Missing')}) "
            f"ffmpeg={translate_ui(report.ffmpeg.version)}"
            f"({translate_ui('Ready' if report.ffmpeg.ready else 'Missing')}) "
            f"qmpc={translate_ui(report.qmpc.version)}"
            f"({translate_ui('Ready' if report.qmpc.ready else 'Missing')}) "
            f"um_cli_rs={translate_ui(report.um_cli_rs.version)}"
            f"({translate_ui('Ready' if report.um_cli_rs.ready else 'Missing')})"
        )
        # 工具监测情况同步到运行日志页（每个 exe 一行，附版本来源）
        for name, info in (
            ("um.exe", report.um),
            ("ffmpeg.exe", report.ffmpeg),
            ("qmpc-mmkv-cli.exe", report.qmpc),
            ("um_cli_rs.exe", report.um_cli_rs),
        ):
            source = f" / {self._source_text(info.source)}" if info.source else ""
            signalBus.log_emitted.emit(
                f"{translate_ui('Tool check')} {name}: {translate_ui(info.version)} "
                f"({translate_ui('Ready' if info.ready else 'Missing')}{source})",
                "info",
            )
        signalBus.tools_detected.emit(report)

        # 缺失项交给MainWindow决定是否弹下载提示；只在检测完成时广播一次。
        missing = [
            key
            for key, info in (
                ("um", report.um),
                ("ffmpeg", report.ffmpeg),
                ("qmpc", report.qmpc),
                ("um_cli_rs", report.um_cli_rs),
            )
            if not info.ready
        ]
        if missing:
            signalBus.tools_missing.emit(missing)

    @staticmethod
    def _source_text(source: str) -> str:
        "\u7ffb\u8bd1\u7248\u672c\u6765\u6e90\uff1b\u300c\u547d\u4ee4\u884c -v\u300d\u7b49\u5e26\u540e\u7f00\u7684\u53d8\u4f53\u53ea\u7ffb\u8bd1\u524d\u7f00\u3002"
        if source.startswith("cli"):
            return f"{translate_ui('CLI')}{source[len('cli') :]}"
        if source == "file_properties":
            return translate_ui("file properties")
        return translate_ui(source)

    def detect_async(self):
        "\u540e\u53f0\u7ebf\u7a0b\u6c60\u6267\u884c\u68c0\u6d4b\uff1a\u4e0d\u5360\u7528\u542f\u52a8\u5173\u952e\u8def\u5f84\uff0c\u7ed3\u679c\u7ecf\u4fe1\u53f7\u603b\u7ebf\u5f02\u6b65\u66f4\u65b0\u754c\u9762\u3002"
        QThreadPool.globalInstance().start(_DetectTask(self))

    # ------------------------------------------------------------ 通用探测
    @staticmethod
    def _probe(
        path: Path,
        commands: tuple[tuple[str, ...], ...],
        parser: Callable[[str], str | None],
    ) -> ToolInfo:
        "\u5148\u8bfb\u6587\u4ef6\u5c5e\u6027\u7248\u672c\uff1b\u5931\u8d25\u5219\u4f9d\u6b21\u5c1d\u8bd5\u547d\u4ee4\u884c\u7248\u672c\u53c2\u6570\u3002"
        if not path.is_file():
            return ToolInfo(translate_ui("Not found"), False)

        file_version = read_file_version(path)
        if file_version:
            return ToolInfo(file_version, True, "file_properties")

        for args in commands:
            try:
                res = subprocess.run(
                    [str(path), *args],
                    capture_output=True,
                    creationflags=_NO_WINDOW,
                    timeout=_VERSION_TIMEOUT_S,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                logger.debug(
                    translate_ui("Failed to get %1 version (%2): %3")
                    .replace("%1", str(path.name))
                    .replace("%2", str(" ".join(args)))
                    .replace("%3", str(exc))
                )
                continue
            output = "\n".join(
                filter(None, (decode_process_output(res.stdout), decode_process_output(res.stderr)))
            )
            version = parser(output)
            if version:
                return ToolInfo(version, True, f"cli {' '.join(args)}")

        # 文件存在但版本拿不到：仍视为就绪（不阻断转换），与既有行为一致
        return ToolInfo(translate_ui("unknown version"), True, "cli")

    # ------------------------------------------------------------ 各工具
    @staticmethod
    def _parse_um(output: str) -> str | None:
        match = re.search(r"v\d+(?:\.\d+)+", output)
        return match.group(0) if match else None

    @staticmethod
    def _parse_ffmpeg(output: str) -> str | None:
        line = output.splitlines()[0] if output else ""
        match = re.search(r"version\s+(\d+(?:\.\d+)*)", line, re.IGNORECASE)
        return match.group(1) if match else None

    @staticmethod
    def _parse_qmpc(output: str) -> str | None:
        # -V 输出 "1.0.4 0061a32"；-h 输出 "v1.0.4 [0061a32]"，两者都兼容
        match = re.search(r"v?(\d+(?:\.\d+){1,2})\b", output)
        return match.group(1) if match else None

    @staticmethod
    def _parse_um_cli_rs(output: str) -> str | None:
        # -V / --version 输出 "um_cli_rs 0.1.13"
        match = re.search(r"um[_-]cli[_-]rs\s+v?(\d+(?:\.\d+){1,3})\b", output, re.IGNORECASE)
        return match.group(1) if match else None

    def _check_um(self) -> ToolInfo:
        return self._probe(
            Path(cfg.um_path.value),
            (("-v",), ("--version",)),
            self._parse_um,
        )

    def _check_ffmpeg(self) -> ToolInfo:
        # ffmpeg 的 -v 是日志级别参数（会打印版本后报缺参），-version 才是版本参数
        return self._probe(
            Path(cfg.ffmpeg_path.value),
            (("-version",), ("-v",)),
            self._parse_ffmpeg,
        )

    def _check_qmpc(self) -> ToolInfo:
        # qmpc 的 -v 是 verbose（会真实执行密钥提取并写文件），版本参数是 -V
        return self._probe(
            Path(cfg.qmpc_path.value),
            (("-V",), ("-h",)),
            self._parse_qmpc,
        )

    def _check_um_cli_rs(self) -> ToolInfo:
        # clap CLI：-V / --version 都只打印版本，无副作用；-v 是 verbose
        return self._probe(
            Path(cfg.um_cli_rs_path.value),
            (("-V",), ("--version",)),
            self._parse_um_cli_rs,
        )
