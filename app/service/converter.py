"\u89e3\u5bc6\u670d\u52a1 \u2014\u2014 \u5c01\u88c5 um.exe / um-cli-rs \u8fdb\u7a0b\u8c03\u7528\u4e0e\u6279\u91cf\u4efb\u52a1\u961f\u5217\u3002\n\nview \u5c42\u901a\u8fc7 ``signalBus.request_start`` / ``request_stop`` \u9a71\u52a8\u672c\u670d\u52a1\uff0c\n\u672c\u670d\u52a1\u7ecf ``signalBus`` \u53cd\u5411\u5e7f\u64ad\u89e3\u5bc6\u4e8b\u4ef6\uff08file_started / file_finished /\nlog_emitted / conversion_started / conversion_finished\uff09\uff0c\u5b9e\u73b0 view \u4e0e\nservice \u89e3\u8026\u3002\n\n\u4ea4\u4e92\u7b97\u6cd5\u501f\u9274\u5b98\u65b9 um-conv\uff08\u4ec5\u540e\u7aef\uff0cUI \u96f6\u6539\u52a8\uff09\uff1a\n- preflight\uff1a\u5148\u89e3\u6790\u5916\u90e8\u5de5\u5177\uff0c\u518d\u51b3\u5b9a\u662f\u5426\u542f\u52a8\u4efb\u52a1\uff1b\n- plan\uff1a\u4e00\u6b21\u626b\u63cf\u5b8c\u6210 claim / \u8f93\u51fa\u57fa\u540d / lane \u6807\u8bb0\uff1b\n- worker pool\uff1a\u53d7\u63a7\u5e76\u53d1\uff0cQMC \u5bc6\u94a5\u67e5\u8be2\u4e32\u884c\u3001\u540c\u540d\u8f93\u51fa\u4e32\u884c\uff1b\n- generation\uff1a\u4e22\u5f03\u4e0a\u4e00\u8f6e\u5728\u98de\u8fdb\u7a0b\u7684\u8fdf\u5230\u56de\u8c03\uff1b\n- cancel\uff1a\u53ea\u7f6e\u4f4d\u3001\u4e0d kill \u5728\u98de\u8fdb\u7a0b\uff0c\u672a\u9886\u53d6\u7684\u4efb\u52a1\u6807\u8bb0 cancelled\u3002\n"

import ctypes
import os
from dataclasses import dataclass, field
from pathlib import Path

from PySide6.QtCore import QObject, QProcess, QProcessEnvironment, QTimer

from ..common.config import (
    CONVERSION_OPTIONS,
    PROJECT_ROOT,
    cfg,
)
from ..common.encoder_probe import (
    AAC_CANDIDATES,
    OGG_CANDIDATES,
    encoding_args,
    probe_encoders,
    resolve_encoder,
)
from ..common.i18n import translate_ui
from ..common.logger import logger
from ..common.rust_decrypt import (
    RustEngineError,
    cleanup_temp,
    decrypt_args_for,
    finalize_output,
    parse_probe,
    prepare_rust_job,
    subcommand_for,
)
from ..common.signal_bus import signalBus
from ..common.task_planner import (
    ToolResolveError,
    build_decrypt_plan,
    resolve_executable,
    resolve_parallel,
)
from ..common.utils import decode_process_output, simplify_process_line

# 三态选项 → 是否启用
_TRISTATE = {"no": False, "yes": True, "default": None}

# 单文件处理超时（毫秒）：超过即 kill 进程、标记失败并跳过，防止卡死整个队列
_FILE_TIMEOUT_MS = 120_000

# 进程逐行输出是否写 DEBUG 日志。批量解密时 um 每文件刷几十行，日志 sink
# 是同步写盘（app.log），逐行 logger.debug 会放大 I/O；成功/失败行仍照常
# 经 signalBus 回填日志页，排障时可临时把此开关置 True。
_DEBUG_PROCESS_OUTPUT = False

# Windows 空闲优先级：OpenProcess(PROCESS_SET_INFORMATION) + SetPriorityClass
_PROCESS_SET_INFORMATION = 0x0200
_IDLE_PRIORITY_CLASS = 0x00000040


@dataclass
class _Job:
    "\u5355\u4e2a\u5728\u89c4\u5212\u4e2d\u7684\u89e3\u5bc6\u4efb\u52a1\u53ca\u5176\u8fd0\u884c\u65f6\u72b6\u6001\u3002"

    task: object  # common.task_planner.DecryptTask
    process: QProcess | None = None
    timer: QTimer | None = None
    handled: bool = False
    timed_out: bool = False
    saw_failure: bool = False
    # um-cli-rs 引擎的阶段状态：probe（-I 探测）→ decrypt（带 ekey 解密）
    program: str = ""
    args: list[str] = field(default_factory=list)
    stage: str = ""
    subcommand: str = ""
    dest: str = ""
    sidecars: tuple[str, ...] = ()
    tmp_dir: str = ""
    output_chunks: list[bytes] = field(default_factory=list)


def _set_idle_priority(pid: int) -> None:
    "Windows \u4e0b\u628a\u521a\u542f\u52a8\u7684\u5b50\u8fdb\u7a0b\u8bbe\u4e3a\u7a7a\u95f2\u4f18\u5148\u7ea7\uff0c\u907f\u514d\u62a2\u5360\u524d\u53f0\u4ea4\u4e92\u3002"
    if os.name != "nt" or not pid:
        return
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(_PROCESS_SET_INFORMATION, False, int(pid))
        if not handle:
            return
        try:
            kernel32.SetPriorityClass(handle, _IDLE_PRIORITY_CLASS)
        finally:
            kernel32.CloseHandle(handle)
    except (AttributeError, OSError, ValueError) as exc:
        logger.debug(
            translate_ui("Failed to set idle priority for child process: %1").replace(
                "%1", str(exc)
            )
        )


class UnlockMusicConverter(QObject):
    "\u5e26\u9884\u68c0\u4e0e\u53d7\u63a7\u5e76\u53d1\u7684\u6279\u91cf\u89e3\u5bc6\u670d\u52a1\u3002"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pending: list[_Job] = []
        self._active: dict[str, _Job] = {}
        self._active_lanes: set[str] = set()
        self._generation = 0
        self._running = False
        self._stop_requested = False
        self._ok_count = 0
        self._fail_count = 0
        self._skipped_count = 0
        self._cancelled_count = 0
        self._um_path = ""
        self._ffmpeg_path = ""
        self._qmpc_path = ""
        self._rust_path = ""
        self._encoding_args: dict[str, list[str]] = {}
        self._engine = "um"
        self._worker_limit = 1
        self._wire_signals()

    # ------------------------------------------------------------------ 信号
    def _wire_signals(self):
        # request_start 不直连本服务：由 MainWindow._dispatch_start 统一取文件列表后调用
        # start(files)，否则 files=None 的空队列路径会先弹"没有可转换文件"假警告
        signalBus.request_stop.connect(self.stop)
        # 任务页移除/删除排队中的文件时，同步从待处理队列剔除
        signalBus.queue_remove.connect(self._remove_from_queue)

    # ------------------------------------------------------------- 公共 API
    @property
    def pending_files(self) -> list[str]:
        "\u517c\u5bb9\u65e7\u5c5e\u6027\uff1a\u5f53\u524d\u6392\u961f\uff08\u5c1a\u672a\u542f\u52a8\uff09\u7684\u8def\u5f84\u5217\u8868\u3002"
        return [job.task.path for job in self._pending]

    @property
    def current_file(self) -> str | None:
        "\u517c\u5bb9\u65e7\u5c5e\u6027\uff1a\u7b2c\u4e00\u4e2a\u5728\u98de\u6587\u4ef6\u8def\u5f84\uff08\u5e76\u53d1\u4e0b\u4ec5\u4ee3\u8868\u5176\u4e2d\u4e4b\u4e00\uff09\u3002"
        return next(iter(self._active), None)

    def start(self, files=None):
        "\u542f\u52a8\u8f6c\u6362\u3002``files`` \u4e3a None \u65f6\u4fdd\u7559\u5df2\u6709\u5f85\u5904\u7406\u961f\u5217\u3002"
        if self._running:
            signalBus.log_emitted.emit(self.tr("A task is already running."), "warning")
            return

        if files is not None:
            self._pending = [_Job(task) for task in build_decrypt_plan(files)]

        if not self._pending:
            signalBus.log_emitted.emit(self.tr("No decryptable encrypted file found."), "warning")
            signalBus.toast_requested.emit(
                self.tr("No decryptable encrypted file found."), "warning"
            )
            signalBus.conversion_finished.emit(-1)
            logger.warning(
                translate_ui("Failed to start decryption: no encrypted files to decrypt")
            )
            return

        # preflight：先解析所选引擎及其辅助工具，失败即时反馈，不让任务跑一半才报错
        self._engine = str(cfg.decrypt_engine.value or "um")
        um, ffmpeg, qmpc, rust = self._preflight()
        if not (rust if self._engine == "um-cli-rs" else um):
            return
        self._um_path, self._ffmpeg_path, self._qmpc_path, self._rust_path = (
            um,
            ffmpeg,
            qmpc,
            rust,
        )
        self._apply_encoding_policy()

        self._ok_count = 0
        self._fail_count = 0
        self._skipped_count = 0
        self._cancelled_count = 0
        self._stop_requested = False
        self._active.clear()
        self._active_lanes.clear()
        self._generation += 1

        wanted = resolve_parallel(bool(cfg.parallel_enabled.value), int(cfg.parallel_count.value))
        # 同名输出/QMC 密钥 lane 互斥，实际并发不必超过待办 lane 数
        lanes = {job.task.lane for job in self._pending}
        self._worker_limit = max(1, min(wanted, len(lanes)))
        signalBus.log_emitted.emit(
            self.tr(
                "Decryption schedule (%1): %1 task(s) / %1 exclusive channel(s) / %1 concurrent worker(s)."
            )
            .replace("%1", self._engine, 1)
            .replace("%1", str(len(self._pending)), 1)
            .replace("%1", str(len(lanes)), 1)
            .replace("%1", str(self._worker_limit), 1),
            "info",
        )
        if self._engine == "um-cli-rs":
            signalBus.log_emitted.emit(
                self.tr(
                    "The um-cli-rs engine does not use um's six tri-state options; they were ignored. Only NCM / KGM / KWM / QMC2 formats officially supported are processed."
                ),
                "info",
            )
        else:
            self._warn_unsupported_negative_options()
        self._running = True
        signalBus.conversion_started.emit(len(self._pending))
        logger.info(
            translate_ui("Starting decryption of %1 file(s)").replace("%1", str(len(self._pending)))
        )
        signalBus.log_emitted.emit(
            self.tr("Preparing to decrypt %1 file(s).").replace("%1", str(len(self._pending)), 1),
            "info",
        )
        self._pump()

    def _apply_encoding_policy(self):
        "\u89e3\u6790 AAC/OGG \u7f16\u7801\u5668\u7b56\u7565\u5e76\u7559\u75d5\u3002\n\n        \u4e24\u6761\u89e3\u5bc6\u94fe\u8def\u76ee\u524d\u53ea\u505a\u5c01\u88c5\u63a2\u6d4b\u4e0e\u5143\u6570\u636e\u5199\u5165\u3001\u4e0d\u8f6c\u7801\uff0c\u6240\u4ee5\u751f\u6210\u7684\u53c2\u6570\n        \u6682\u4e0d\u53c2\u4e0e\u8f93\u51fa\uff1b\u914d\u7f6e\u4e0e\u63a2\u6d4b\u7ed3\u679c\u5148\u843d\u5730\uff0c\u540e\u7eed\u63a5\u5165\u8f6c\u7801\u65f6\u76f4\u63a5\u53d6\u7528\u3002\n"
        available = probe_encoders(self._ffmpeg_path)
        aac = resolve_encoder(str(cfg.aac_encoder.value), AAC_CANDIDATES, available)
        ogg = resolve_encoder(str(cfg.ogg_encoder.value), OGG_CANDIDATES, available)
        self._encoding_args = encoding_args(aac, bool(cfg.fdk_vbr.value), ogg)
        unavailable = self.tr("Unavailable")
        detail = f"AAC={aac or unavailable} / OGG={ogg or unavailable}"
        if aac is None or ogg is None:
            signalBus.log_emitted.emit(
                self.tr(
                    "Some encoders are unavailable (%1); check the ffmpeg path or the selection in Settings."
                ).replace("%1", detail, 1),
                "warning",
            )
        signalBus.log_emitted.emit(
            self.tr(
                "Encoder policy: %1 (the current pipeline only decrypts; parameters are stored for later)."
            ).replace("%1", detail, 1),
            "info",
        )
        logger.info(translate_ui("Encoding strategy: %1").replace("%1", str(detail)))

    def _preflight(self) -> tuple[str, str, str, str]:
        "\u89e3\u6790\u6240\u9009\u5f15\u64ce + \u8f85\u52a9\u5de5\u5177\u8def\u5f84\uff1b\u6240\u9009\u5f15\u64ce\u7f3a\u5931\u5373\u7ec8\u6b62\uff0c\u5176\u4f59\u4ec5\u544a\u8b66\u3002"
        tools_dir = PROJECT_ROOT / "tools"
        primary_name = "um_cli_rs" if self._engine == "um-cli-rs" else "um"
        primary_cfg = cfg.um_cli_rs_path.value if self._engine == "um-cli-rs" else cfg.um_path.value
        try:
            primary = resolve_executable(primary_cfg, primary_name, tools_dir)
        except ToolResolveError as exc:
            msg = (
                self.tr("Cannot find the %1 executable; set its path in Settings. (%1)")
                .replace("%1", self._engine, 1)
                .replace("%1", str(exc), 1)
            )
            signalBus.log_emitted.emit(msg, "error")
            # InfoBar 宽度有限：弹窗只给短提示，完整路径仍保留在日志中
            toast = translate_ui("Cannot find %1. Set its path in Settings.").replace(
                "%1", self._engine
            )
            signalBus.toast_requested.emit(toast, "error")
            signalBus.conversion_finished.emit(-1)
            logger.error(translate_ui("Failed to start decryption: %1").replace("%1", str(exc)))
            return "", "", "", ""

        optional = {}
        for label, configured, name in (
            ("ffmpeg", cfg.ffmpeg_path.value, "ffmpeg"),
            ("qmpc-mmkv-cli", cfg.qmpc_path.value, "qmpc-mmkv-cli"),
            ("um", cfg.um_path.value, "um"),
            ("um_cli_rs", cfg.um_cli_rs_path.value, "um_cli_rs"),
        ):
            try:
                optional[label] = resolve_executable(configured, name, tools_dir)
            except ToolResolveError as exc:
                optional[label] = ""
                signalBus.log_emitted.emit(
                    self.tr("Cannot find %1; related features may be unavailable: %1")
                    .replace("%1", label, 1)
                    .replace("%1", str(exc), 1),
                    "warning",
                )
        um = primary if self._engine != "um-cli-rs" else optional["um"]
        rust = primary if self._engine == "um-cli-rs" else optional["um_cli_rs"]
        return um, optional["ffmpeg"], optional["qmpc-mmkv-cli"], rust

    def stop(self):
        "\u4f18\u96c5\u505c\u6b62\uff1a\u672a\u9886\u53d6\u7684\u4efb\u52a1\u7acb\u5373\u53d6\u6d88\uff1b\u5728\u98de\u4efb\u52a1\u8dd1\u5b8c\u540e\u7edf\u4e00\u6536\u5c3e\u3002\n\n        \u501f\u9274\u5b98\u65b9\u8bed\u4e49\u2014\u2014\u53d6\u6d88\u53ea\u7f6e\u4f4d\uff0c\u4e0d\u6253\u65ad\u5728\u98de\u8fdb\u7a0b\uff0c\u907f\u514d\u628a\u5199\u4e86\u4e00\u534a\u7684\u8f93\u51fa\n        \u7559\u5728\u78c1\u76d8\u4e0a\u3002generation \u4e0d\u53d8\uff0c\u4fdd\u8bc1\u5728\u98de\u56de\u8c03\u4ecd\u80fd\u6b63\u5e38\u6536\u5c3e\u3002\n"
        if not self._running:
            return
        if not self._stop_requested:
            self._stop_requested = True
            for job in self._pending:
                self._cancelled_count += 1
                signalBus.file_cancelled.emit(job.task.path)
            self._pending.clear()
            signalBus.log_emitted.emit(
                self.tr("Stopping the task (in-flight files will finish before exit)..."), "warning"
            )
            signalBus.toast_requested.emit(
                self.tr("Decryption stopped; files not yet started were cancelled."), "warning"
            )
            logger.warning(translate_ui("User requested to stop the decryption task"))

        if not self._active:
            self._finish_run()

    def _remove_from_queue(self, path: str):
        "\u628a\u6307\u5b9a\u6587\u4ef6\u4ece\u5f85\u5904\u7406\u961f\u5217\u5254\u9664\uff08\u4efb\u52a1\u9875\u79fb\u51fa\u5217\u8868/\u5220\u9664\u65f6\u8c03\u7528\uff09\u3002"
        for job in self._pending:
            if job.task.path == path:
                self._pending.remove(job)
                logger.info(
                    translate_ui("Removed from pending queue: %1").replace(
                        "%1", str(Path(path).name)
                    )
                )
                return

    def _warn_unsupported_negative_options(self):
        "\u300c\u5426\u300d+ um \u9ed8\u8ba4\u5f00\u542f\u7684\u9009\u9879\uff1aum \u672a\u63d0\u4f9b\u5173\u95ed\u53c2\u6570\uff0c\u660e\u786e\u63d0\u793a\u800c\u975e\u9759\u9ed8\u7b49\u4ef7\u300c\u9ed8\u8ba4\u300d\u3002"
        for item, label, _arg, um_default_on in CONVERSION_OPTIONS:
            if item.value == "no" and um_default_on:
                signalBus.log_emitted.emit(
                    self.tr(
                        '"%1" is on by default in um and has no disable argument; choosing "No" follows the default.'
                    ).replace("%1", translate_ui(label), 1),
                    "warning",
                )

    # --------------------------------------------------------------- 调度器
    def _pump(self):
        "\u6309 worker \u6570\u4e0e lane \u4e92\u65a5\u89c4\u5219\u9886\u53d6\u5f85\u529e\u4efb\u52a1\u3002"
        if not self._running or self._stop_requested:
            if not self._active:
                self._finish_run()
            return
        while len(self._active) < self._worker_limit:
            candidate = next(
                (job for job in self._pending if job.task.lane not in self._active_lanes),
                None,
            )
            if candidate is None:
                break
            self._pending.remove(candidate)
            self._start_job(candidate, self._generation)
        if not self._active and not self._pending:
            self._finish_run()

    def _start_job(self, job: _Job, generation: int):
        path = job.task.path
        name = Path(path).name
        if not os.path.isfile(path):
            signalBus.log_emitted.emit(
                self.tr("Skipped (file not found): %1").replace("%1", name, 1), "warning"
            )
            logger.info(translate_ui("Skipped missing file: %1").replace("%1", str(path)))
            self._finalize_job(job, False, 0, generation, skipped=True)
            return

        self._active[path] = job
        self._active_lanes.add(job.task.lane)
        signalBus.file_started.emit(path)
        if not self._prepare_job(job, generation):
            return
        signalBus.log_emitted.emit(self.tr("Processing: %1").replace("%1", name, 1), "info")
        self._launch_process(job, generation)

    def _prepare_job(self, job: _Job, generation: int) -> bool:
        "\u6309\u6240\u9009\u5f15\u64ce\u51c6\u5907\u9996\u9636\u6bb5\u547d\u4ee4\uff1b\u5931\u8d25\u65f6\u6536\u5c3e\u5e76\u8fd4\u56de False\u3002"
        if self._engine != "um-cli-rs":
            job.program = self._um_path
            job.args = self._build_file_args(job.task)
            job.stage = ""
            return True

        try:
            plan = prepare_rust_job(
                job.task.path,
                job.task.basename,
                str(cfg.temp_dir.value or ""),
            )
        except RustEngineError as exc:
            self._rust_failure(job, generation, str(exc))
            return False
        job.program = self._rust_path
        job.args = plan["args"]
        job.stage = plan["stage"]
        job.subcommand = plan["subcommand"]
        job.dest = plan["dest"]
        job.sidecars = plan["sidecars"]
        job.tmp_dir = plan["tmp_dir"]
        job.output_chunks = []
        return True

    def _launch_process(self, job: _Job, generation: int):
        "\u542f\u52a8\uff08\u6216\u7eed\u542f\uff09\u4e00\u4e2a QProcess\uff1b\u4fe1\u53f7\u63a5\u7ebf\u5bf9 probe / decrypt \u4e24\u9636\u6bb5\u901a\u7528\u3002"
        if job.process is not None:
            job.process.deleteLater()  # 上一阶段（-I）的进程，不能在 finished 回调里同步析构
            job.process = None
        if job.timer is not None:
            job.timer.stop()
            job.timer.deleteLater()
            job.timer = None
        process = QProcess(self)
        process.setProcessEnvironment(self._process_environment())
        job.process = process
        job.timer = QTimer(self)
        job.timer.setSingleShot(True)
        job.timer.timeout.connect(lambda j=job, g=generation: self._on_timeout(j, g))
        process.readyReadStandardOutput.connect(
            lambda j=job, g=generation: self._on_output(j, g, process.readAllStandardOutput)
        )
        process.readyReadStandardError.connect(
            lambda j=job, g=generation: self._on_output(j, g, process.readAllStandardError)
        )
        process.finished.connect(
            lambda code, status, j=job, g=generation: self._on_finished(code, j, g)
        )
        process.errorOccurred.connect(
            lambda error, j=job, g=generation: self._on_process_error(error, j, g)
        )

        args = job.args
        logger.debug(
            translate_ui("Launch command: %1 %2")
            .replace("%1", str(job.program))
            .replace("%2", str(" ".join(args)))
        )
        process.start(job.program, args)
        if not process.waitForStarted(3000):
            signalBus.log_emitted.emit(
                self.tr("Failed to start: %1").replace("%1", Path(job.task.path).name, 1), "error"
            )
            self._finalize_job(job, False, -1, generation)
            return
        _set_idle_priority(process.processId())
        job.timed_out = False
        job.timer.start(_FILE_TIMEOUT_MS)

    def _process_environment(self) -> QProcessEnvironment:
        "\u628a ffmpeg \u76ee\u5f55\u524d\u7f6e\u6ce8\u5165\u5b50\u8fdb\u7a0b PATH\uff08um \u67e5\u627e ffmpeg \u53ea\u8ba4 PATH\uff09\u3002"
        env = QProcessEnvironment.systemEnvironment()
        if self._ffmpeg_path:
            ffmpeg_dir = str(Path(self._ffmpeg_path).parent)
            current = env.value("PATH", "")
            env.insert("PATH", f"{ffmpeg_dir}{os.pathsep}{current}" if current else ffmpeg_dir)
        return env

    def _build_file_args(self, task) -> list[str]:
        args = ["-i", task.path]
        if cfg.output_dir.value:
            args.extend(["-o", cfg.output_dir.value])
        if task.needs_key_lookup and self._qmpc_path:
            args.extend(["--qmpc-mmkv-cli-exe", self._qmpc_path])
        for item, _label, arg, _um_default_on in CONVERSION_OPTIONS:
            if _TRISTATE.get(item.value) is True:
                args.append(arg)
        return args

    # ------------------------------------------------------------- 进程回调
    def _on_output(self, job: _Job, generation: int, reader):
        if generation != self._generation or job.handled:
            return
        raw = reader().data()
        if job.stage == "probe":
            # -I 输出含 ekey（敏感），只缓存给解析器，绝不写进运行日志
            job.output_chunks.append(raw)
            return
        self._log_process_output(job, raw)

    def _log_process_output(self, job: _Job, raw: bytes):
        text = decode_process_output(raw)
        for line in text.replace("\r", "\n").splitlines():
            if not line.strip():
                continue
            if _DEBUG_PROCESS_OUTPUT:
                logger.debug(
                    translate_ui("%1 output: %2")
                    .replace("%1", str(self._engine))
                    .replace("%2", str(line))
                )
            lower = line.lower()
            if "conversion failed" in lower or "run app failed" in lower:
                job.saw_failure = True
            simplified, level = simplify_process_line(line)
            if simplified and level in ("success", "error"):
                signalBus.log_emitted.emit(simplified, level)

    def _on_finished(self, exit_code: int, job: _Job, generation: int):
        if generation != self._generation or job.handled:
            return
        if job.stage == "probe":
            self._continue_rust_job(job, generation, exit_code)
            return
        success = exit_code == 0 and not job.saw_failure
        if self._engine == "um-cli-rs" and success:
            target, skipped = self._finalize_rust_output(job)
            if target and not skipped:
                signalBus.log_emitted.emit(
                    self.tr("%1 written to: %1")
                    .replace("%1", Path(job.task.path).name, 1)
                    .replace("%1", target, 1),
                    "success",
                )
            self._finalize_job(
                job,
                target is not None and not skipped,
                exit_code,
                generation,
                skipped=skipped,
            )
            return
        self._finalize_job(job, success, exit_code, generation)

    def _continue_rust_job(self, job: _Job, generation: int, exit_code: int):
        "``-I`` \u63a2\u6d4b\u5b8c\u6210\uff1a\u89e3\u6790 JSON\u3001\u8865\u9f50 ekey \u53c2\u6570\uff0c\u7eed\u542f\u7b2c\u4e8c\u9636\u6bb5\u89e3\u5bc6\u3002"
        name = Path(job.task.path).name
        if exit_code != 0 or job.timed_out:
            self._rust_failure(
                job,
                generation,
                self.tr("Probe for %1 failed (exit code %1)")
                .replace("%1", name, 1)
                .replace("%1", str(exit_code), 1),
            )
            return
        try:
            subcmd = subcommand_for(job.task.path) or job.subcommand
            info = parse_probe(subcmd, decode_process_output(b"".join(job.output_chunks)))
            args = decrypt_args_for(
                subcmd,
                job.task.path,
                job.dest,
                info,
                self._qmpc_path,
                self._rust_path,
                str(cfg.temp_dir.value or ""),
            )
        except RustEngineError as exc:
            self._rust_failure(job, generation, str(exc))
            return

        job.args = args
        job.stage = "decrypt"
        job.subcommand = subcmd
        job.output_chunks = []
        logger.debug(
            translate_ui("um-cli-rs %1 probe complete, entering decryption stage: %2")
            .replace("%1", str(subcmd))
            .replace("%2", str(name))
        )
        self._launch_process(job, generation)

    def _finalize_rust_output(self, job: _Job) -> tuple[str | None, bool]:
        "\u628a\u4e34\u65f6\u4ea7\u7269\u6309\u771f\u5b9e\u683c\u5f0f\u843d\u5230\u76ee\u6807\u76ee\u5f55\uff0c\u5e76\u6e05\u7406\u4e34\u65f6\u65c1\u8def\u6587\u4ef6\u3002"
        try:
            return finalize_output(
                job.dest,
                job.task.basename,
                cfg.output_dir.value,
                str(Path(job.task.path).parent),
                self._ffmpeg_path,
                bool(cfg.reconvert_done.value),
                job.task.path,
            )
        except (OSError, ValueError) as exc:
            signalBus.log_emitted.emit(
                self.tr("Failed to write the decryption result: %1").replace("%1", str(exc), 1),
                "error",
            )
            logger.warning(
                translate_ui("Failed to write decryption result: %1").replace("%1", str(exc))
            )
            return None, False
        finally:
            cleanup_temp(job.tmp_dir)

    def _rust_failure(self, job: _Job, generation: int, reason: str):
        "Rust \u5f15\u64ce\u9519\u8bef\uff1a\u5199\u65e5\u5fd7\u3001\u6e05\u7406\u4e34\u65f6\u76ee\u5f55\u5e76\u6309\u5931\u8d25\u6536\u5c3e\u3002"
        name = Path(job.task.path).name
        signalBus.log_emitted.emit(
            self.tr("%1: %1").replace("%1", name, 1).replace("%1", reason, 1), "error"
        )
        signalBus.toast_requested.emit(
            self.tr("%1 decryption failed: %1").replace("%1", name, 1).replace("%1", reason, 1),
            "error",
        )
        logger.warning(
            translate_ui("um-cli-rs engine failed: %1 - %2")
            .replace("%1", str(name))
            .replace("%2", str(reason))
        )
        cleanup_temp(job.tmp_dir)
        self._finalize_job(job, False, -1, generation)

    def _on_process_error(self, error, job: _Job, generation: int):
        if generation != self._generation or job.handled:
            return
        if error == QProcess.Crashed:
            self._finalize_job(job, False, -1, generation)
        elif error == QProcess.FailedToStart:
            signalBus.log_emitted.emit(
                self.tr(
                    "Failed to start the process; check the path and permissions of %1."
                ).replace("%1", self._engine, 1),
                "error",
            )
        else:
            signalBus.log_emitted.emit(
                self.tr("Process error: %1").replace("%1", str(error), 1), "warning"
            )

    def _on_timeout(self, job: _Job, generation: int):
        "\u5355\u6587\u4ef6\u8d85\u65f6\uff1akill \u8be5\u8fdb\u7a0b\u5e76\u7531 finished \u56de\u8c03\u7edf\u4e00\u6536\u5c3e\u3002"
        if generation != self._generation or job.handled or job.process is None:
            return
        if job.process.state() != QProcess.Running:
            return
        job.timed_out = True
        name = Path(job.task.path).name
        signalBus.log_emitted.emit(
            self.tr("Timed out (%1 s); terminating %1 and skipping.")
            .replace("%1", str(_FILE_TIMEOUT_MS // 1000), 1)
            .replace("%1", name, 1),
            "warning",
        )
        logger.warning(
            translate_ui("File processing timed out and was terminated: %1").replace(
                "%1", str(name)
            )
        )
        job.process.kill()

    def _finalize_job(
        self, job: _Job, success: bool, exit_code: int, generation: int, skipped: bool = False
    ):
        "\u6536\u5c3e\u5355\u4e2a\u4efb\u52a1\uff1a\u53d1\u4fe1\u53f7\u3001\u8ba1\u6570\u3001\u91ca\u653e lane\uff0c\u518d\u63a8\u8fdb\u961f\u5217\u3002"
        if generation != self._generation or job.handled:
            return
        job.handled = True
        if job.timer is not None:
            job.timer.stop()
        self._active.pop(job.task.path, None)
        self._active_lanes.discard(job.task.lane)
        if job.process is not None:
            job.process.deleteLater()
        if self._engine == "um-cli-rs" and job.tmp_dir:
            cleanup_temp(job.tmp_dir)  # 幂等：失败/超时路径也要清理临时目录

        signalBus.file_finished.emit(job.task.path, success)
        name = Path(job.task.path).name
        if skipped:
            self._skipped_count += 1
        elif success:
            self._ok_count += 1
            if self._engine == "um-cli-rs" and _TRISTATE.get(cfg.remove_source.value) is True:
                try:
                    os.remove(job.task.path)
                    logger.info(
                        translate_ui("Source file deleted per settings: %1").replace(
                            "%1", str(job.task.path)
                        )
                    )
                except OSError as exc:
                    signalBus.log_emitted.emit(
                        self.tr("Failed to delete the source file: %1 (%1)")
                        .replace("%1", name, 1)
                        .replace("%1", str(exc), 1),
                        "warning",
                    )
            signalBus.log_emitted.emit(
                self.tr("%1 finished, exit code: %1")
                .replace("%1", name, 1)
                .replace("%1", str(exit_code), 1),
                "success",
            )
            logger.info(
                translate_ui("File processing finished: %1 exit code=%2")
                .replace("%1", str(name))
                .replace("%2", str(exit_code))
            )
        else:
            self._fail_count += 1
            if job.timed_out:
                reason = (
                    self.tr(
                        "%1 timed out (%1 s); terminated and skipped, continuing with the next file."
                    )
                    .replace("%1", name, 1)
                    .replace("%1", str(_FILE_TIMEOUT_MS // 1000), 1)
                )
            else:
                reason = (
                    self.tr(
                        "%1 decryption failed (exit code %1); logged and skipped, continuing with the next file."
                    )
                    .replace("%1", name, 1)
                    .replace("%1", str(exit_code), 1)
                )
            signalBus.log_emitted.emit(reason, "error")
            signalBus.toast_requested.emit(
                f"{name} {translate_ui('failed to decrypt; skipped and continuing.')}", "error"
            )
            logger.warning(
                translate_ui("File decryption failed (skipped): %1 exit code=%2")
                .replace("%1", str(name))
                .replace("%2", str(exit_code))
            )

        QTimer.singleShot(0, self._pump)

    def _finish_run(self):
        "\u6574\u6279\u7ed3\u675f\uff1a\u6309\u5b98\u65b9\u6c47\u603b\u683c\u5f0f\u5199\u65e5\u5fd7\u4e0e\u63d0\u793a\uff0cUI \u4fe1\u53f7\u4fdd\u6301\u539f\u6837\u3002"
        if not self._running:
            return
        self._running = False
        self._stop_requested = False
        done = self._ok_count + self._skipped_count + self._fail_count
        total = done + self._cancelled_count
        summary = (
            self.tr("Processed %1/%1 files: %1 succeeded, %1 skipped, %1 failed, %1 cancelled.")
            .replace("%1", str(done), 1)
            .replace("%1", str(total), 1)
            .replace("%1", str(self._ok_count), 1)
            .replace("%1", str(self._skipped_count), 1)
            .replace("%1", str(self._fail_count), 1)
            .replace("%1", str(self._cancelled_count), 1)
        )
        signalBus.log_emitted.emit(summary, "warning" if self._fail_count else "success")
        logger.info(summary)
        if self._fail_count:
            signalBus.toast_requested.emit(summary, "warning")
        elif self._cancelled_count:
            signalBus.toast_requested.emit(summary, "info")
        else:
            signalBus.toast_requested.emit(
                self.tr("Decryption finished: %1 file(s) succeeded.").replace(
                    "%1", str(self._ok_count), 1
                ),
                "success",
            )
        signalBus.conversion_finished.emit(0)
