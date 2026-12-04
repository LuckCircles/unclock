"\u4e3b\u7a97\u53e3 \u2014\u2014 \u7ee7\u627f\u91cd\u5199\u7248 FluentWindowBase\uff0c\u6301\u6709 service \u5b9e\u4f8b\u5e76\u88c5\u914d\u5404\u9875\u9762\u3002\n\n\u7a97\u53e3\u9aa8\u67b6\uff08\u901a\u680f\u6807\u9898\u680f + \u6807\u9898\u680f\u4e0b\u65b9\u5bfc\u822a\uff09\u7684\u91cd\u5199\u5b9e\u73b0\u5df2\u63d0\u53d6\u5230\n``app/view/window_rewrite.py``\uff0c\u672c\u6587\u4ef6\u53ea\u8d1f\u8d23\u4e1a\u52a1\u9875\u9762\u3001\u670d\u52a1\u4e0e\u4fe1\u53f7\u88c5\u914d\u3002\n"

import os

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from qfluentwidgets import (
    FluentIcon,
    NavigationItemPosition,
    SystemThemeListener,
    Theme,
    qconfig,
    setTheme,
)

from ..common.config import cfg
from ..common.decrypt_scanner import classify_files
from ..common.i18n import translate_ui
from ..common.logger import logger
from ..common.resource import image
from ..common.rust_decrypt import prepare_temp_cache
from ..common.signal_bus import signalBus
from ..components.tool_download_dialog import ToolDownloadDialog
from ..service.converter import UnlockMusicConverter
from ..service.tool_detector import ToolDetector
from ..service.tool_downloader import ToolDownloader
from .decrypted_interface import DecryptedInterface
from .home_interface import HomeInterface
from .log_interface import LogInterface
from .setting_interface import SettingInterface
from .task_interface import TaskInterface
from .window_rewrite import FluentWindowRewrite


class MainWindow(FluentWindowRewrite):
    "\u5e94\u7528\u4e3b\u7a97\u53e3\u3002"

    def __init__(self):
        # 基类构造内完成窗口骨架装配（原 _init_window_frame 已提取到 window_rewrite）
        super().__init__()
        self.config = cfg

        # 业务服务（持有实例以保证生命周期，并桥接信号总线）
        self.converter = UnlockMusicConverter(self)
        self.detector = ToolDetector(self)
        self.downloader = ToolDownloader(self)
        # 本次会话只弹一次下载提示，避免再次检测反复打断用户
        self._download_prompt_shown = False
        # 持有弹窗实例：下载期间需要持续回填进度与最终状态
        self._download_dialog = None

        # 页面
        self.homeInterface = HomeInterface(self)
        self.taskInterface = TaskInterface(self)
        self.decryptedInterface = DecryptedInterface(self)
        self.logInterface = LogInterface(self)
        self.settingInterface = SettingInterface(self)

        self.init_navigation()
        self.init_window()
        self.init_signals()
        self.init_theme_listener()

        # 启动时清理临时缓存：只删本工具创建的 umrs-* 残留
        removed = prepare_temp_cache(str(cfg.temp_dir.value or ""))
        if removed:
            signalBus.log_emitted.emit(
                self.tr("Cleaned %1 stale cache item(s).").replace("%1", str(removed)), "info"
            )

        # 首次刷新
        self.homeInterface.refresh_paths()
        # 任务页/已解密页的首次建卡由各自界面延后执行（启动关键路径只留窗口骨架）：
        # 任务页 __init__ 内 singleShot 分批渐进扫描；已解密页首次切入时才建卡。
        # 工具检测不在构造阶段启动：等窗口首次显示后再查 exe / 测版本，
        # 保证「先进界面，再检测」的顺序，且检测本身仍在后台线程池完成。
        self._tools_check_started = False

    def showEvent(self, event):
        super().showEvent(event)
        if self._tools_check_started:
            return
        self._tools_check_started = True
        # 让首帧先完成绘制，再启动两阶段检查（存在性 → 版本号）
        QTimer.singleShot(0, self.detector.detect_async)

    # ------------------------------------------------------------ 工具下载
    def _on_tools_missing(self, keys):
        "\u5de5\u5177\u68c0\u6d4b\u53d1\u73b0\u7f3a\u5931\uff1a\u5f39\u51fa MessageBoxBase\uff0c\u4e00\u6b21\u4f1a\u8bdd\u53ea\u63d0\u793a\u4e00\u6b21\u3002"
        if self._download_prompt_shown or not keys:
            return
        self._download_prompt_shown = True

        dialog = ToolDownloadDialog(keys, self)
        self._download_dialog = dialog
        # 「自动下载」由弹窗内部切到进度界面并发信号；弹窗保持打开直到用户关闭
        dialog.autoDownloadRequested.connect(self.downloader.download_async)
        dialog.cancelRequested.connect(self.downloader.cancel_async)

        def manual_select():
            self.switchTo(self.settingInterface)

        dialog.cancelButton.clicked.connect(manual_select)
        dialog.exec()

    def _on_download_progress(self, key: str, message: str, percent: int, speed: float, eta: int):
        "\u4e0b\u8f7d\u8fdb\u5ea6\uff08\u542b\u901f\u5ea6/\u5269\u4f59\u65f6\u95f4\uff09\u53ea\u56de\u586b\u5f39\u7a97\uff0c\u4e0d\u5199\u5165\u8fd0\u884c\u65e5\u5fd7\u3002"
        if self._download_dialog is not None:
            self._download_dialog.update_progress(key, message, percent, speed, eta)

    def _on_tool_download_done(self, results: dict):
        "\u4e0b\u8f7d\u5b8c\u6210\uff1a\u5f39\u7a97\u6807\u6ce8\u7ed3\u679c\uff0c\u6210\u529f\u9879\u5199\u56de\u914d\u7f6e\u5e76\u91cd\u65b0\u63a2\u6d4b\u7248\u672c\u3002"
        from ..common.config import TOOL_LABELS

        if self._download_dialog is not None:
            self._download_dialog.show_results(results)

        config_items = {
            "um": cfg.um_path,
            "ffmpeg": cfg.ffmpeg_path,
            "qmpc": cfg.qmpc_path,
            "um_cli_rs": cfg.um_cli_rs_path,
        }
        installed = []
        for key, (success, path, _message) in results.items():
            if success and key in config_items and path:
                qconfig.set(config_items[key], path, save=True)
                installed.append(TOOL_LABELS.get(key, key))

        if installed:
            names = self.tr(", ").join(installed)
            message = self.tr("Installed tool: %1").replace("%1", names)
            signalBus.log_emitted.emit(message, "success")
            self.settingInterface.refresh_tool_paths()
            # 重新走两阶段检测：首页卡片先回检测中，逐卡更新版本号
            self._on_tool_paths_changed()

    # 窗口骨架装配 / addSubInterface / removeInterface 已提取到
    # window_rewrite.FluentWindowRewrite，本类只做业务页面与信号装配。

    def init_navigation(self):
        self.addSubInterface(self.homeInterface, FluentIcon.HOME, self.tr("Home"))
        self.addSubInterface(self.taskInterface, FluentIcon.MUSIC, self.tr("Tasks"))
        self.addSubInterface(self.decryptedInterface, FluentIcon.COMPLETED, self.tr("Decrypted"))
        self.addSubInterface(self.logInterface, FluentIcon.DOCUMENT, self.tr("Run log"))
        self.addSubInterface(
            self.settingInterface,
            FluentIcon.SETTING,
            self.tr("Settings"),
            position=NavigationItemPosition.BOTTOM,
        )

    def init_window(self):
        self.resize(1080, 780)
        self.setWindowTitle(self.tr("Music Unlock Tool"))
        self.setWindowIcon(QIcon(image("icon.svg")))
        desktop = QApplication.primaryScreen().availableGeometry()
        w, h = desktop.width(), desktop.height()
        self.move(w // 2 - self.width() // 2, h // 2 - self.height() // 2)

    def init_signals(self):
        # 首页"开始" → 取任务页文件交给转换服务
        signalBus.request_start.connect(self._dispatch_start)
        # 工具检测缺失 → 弹下载提示；下载结果 → 写回配置并重新探测版本
        signalBus.tools_missing.connect(self._on_tools_missing)
        signalBus.tool_download_done.connect(self._on_tool_download_done)
        signalBus.tool_download_progress.connect(self._on_download_progress)
        # 设置页手动指定工具路径：先让首页卡片回到检测中，再按新配置重检测
        signalBus.tool_paths_changed.connect(self._on_tool_paths_changed)

    def _on_tool_paths_changed(self):
        "\u8bbe\u7f6e\u9875\u8def\u5f84\u53d8\u66f4 \u2192 \u9996\u9875\u5de5\u5177\u5361\u4e0e\u8bbe\u7f6e\u9875\u6307\u5411\u540c\u4e00\u4efd cfg\uff0c\u7acb\u5373\u91cd\u68c0\u6d4b\u3002"
        self.homeInterface.reset_tool_cards()
        self.detector.detect_async()

    def init_theme_listener(self):
        "\u76d1\u542c\u7cfb\u7edf\u6df1\u6d45\u8272\u53d8\u5316\uff0c\u5b9e\u73b0\u300c\u8ddf\u968f\u7cfb\u7edf\u300d\u6a21\u5f0f\u7684\u5b9e\u65f6\u6362\u80a4\u3002\n\n        \u5b98\u65b9 SystemThemeListener \u5728\u7cfb\u7edf\u4e3b\u9898\u53d8\u5316\u65f6\u53ea\u66f4\u65b0 qconfig.theme \u5e76\u53d1\n        themeChanged / systemThemeChanged\uff0c\u4e0d\u4f1a\u5237\u65b0\u5168\u5c40\u63a7\u4ef6\u6837\u5f0f\u8868\uff08QSS\uff09\u3002\n        \u56e0\u6b64\u628a systemThemeChanged \u63a5\u5230 setTheme\uff0c\u7531\u5b83\u8c03\u7528 updateStyleSheet\n        \u5b8c\u6210\u5168\u4f53\u63a7\u4ef6\u6362\u80a4\uff1blistener \u5185\u90e8\u5df2\u4fdd\u8bc1\u4ec5 themeMode==AUTO \u65f6\u624d\u89e6\u53d1\u3002\n"
        self.themeListener = SystemThemeListener(self)
        self.themeListener.systemThemeChanged.connect(self._on_system_theme_changed)
        self._theme_listener_stopped = False
        self.themeListener.start()

    def _on_system_theme_changed(self):
        "\u7cfb\u7edf\u4e3b\u9898\u53d8\u5316 \u2192 \u5237\u65b0\u5168\u5c40\u6837\u5f0f\u8868\uff08listener \u4fdd\u8bc1\u6b64\u65f6 themeMode==AUTO\uff09\u3002"
        setTheme(Theme.AUTO)

    def _stop_theme_listener(self):
        "\u505c\u6b62\u7cfb\u7edf\u4e3b\u9898\u76d1\u542c\u7ebf\u7a0b\uff08\u5e42\u7b49\uff1acloseEvent \u4e0e on_exit \u90fd\u4f1a\u8c03\u7528\uff09\u3002\n\n        Windows \u4e0a darkdetect.listener \u662f\u65e0\u9650\u963b\u585e\u5faa\u73af\uff0c\u65e0\u6cd5\u7528\u4e2d\u65ad\u6807\u5fd7\u9000\u51fa\uff0c\n        \u53ea\u80fd terminate()\uff1b\u968f\u540e deleteLater() \u4ea4\u56de\u4e8b\u4ef6\u5faa\u73af\u6e05\u7406 QThread \u5bf9\u8c61\u3002\n"
        if self._theme_listener_stopped:
            return
        self._theme_listener_stopped = True
        listener = getattr(self, "themeListener", None)
        if listener is not None:
            listener.terminate()
            listener.deleteLater()

    def closeEvent(self, event):
        "\u5173\u95ed\u7a97\u53e3\u65f6\u505c\u6b62\u76d1\u542c\u7ebf\u7a0b\uff0c\u907f\u514d QThread \u4ecd\u5728\u8fd0\u884c\u65f6\u88ab\u9500\u6bc1\u3002"
        self._stop_theme_listener()
        super().closeEvent(event)

    def _dispatch_start(self):
        files = self.taskInterface.get_file_paths()
        if not files:
            input_dir = cfg.input_dir.value
            if input_dir and os.path.isdir(input_dir):
                signalBus.log_emitted.emit(
                    self.tr("The list is empty; scanning the input folder: %1").replace(
                        "%1", input_dir
                    ),
                    "info",
                )
                # 任务页渐进建卡（不阻塞 UI）；本轮待处理路径取页面实际
                # 纳入的扫描结果（已应用用户移出 / 手工添加规则），
                # 不再依赖卡片是否已同步建完
                files = self.taskInterface.scan_directory(input_dir, progressive=True)

        # 输入/输出目录对比：扫描输出目录建「已解密基名集合」，遍历文件分类汇总
        decrypted, pending, skipped = classify_files(files, cfg.output_dir.value)
        total_enc = len(decrypted) + len(pending)
        if skipped:
            signalBus.log_emitted.emit(
                self.tr("Skipped %1 non-encrypted file(s).").replace("%1", str(len(skipped))),
                "info",
            )
        signalBus.log_emitted.emit(
            self.tr("Found %1 encrypted file(s): %2 decrypted, %3 pending.")
            .replace("%1", str(total_enc))
            .replace("%2", str(len(decrypted)))
            .replace("%3", str(len(pending))),
            "info",
        )

        # 覆盖已转换：开启 → 解密全部加密文件；关闭 → 仅解密未解密文件
        if cfg.reconvert_done.value:
            to_convert = decrypted + pending
        else:
            to_convert = pending
            if decrypted:
                signalBus.log_emitted.emit(
                    self.tr(
                        'Skipped %1 decrypted file(s) (turn on "Overwrite output" to decrypt them again).'
                    ).replace("%1", str(len(decrypted))),
                    "info",
                )

        if not to_convert:
            signalBus.toast_requested.emit(self.tr("No files to decrypt."), "warning")
            return

        # 真正启动解密
        self.converter.start(to_convert)

    def on_exit(self):
        "\u5e94\u7528\u9000\u51fa\u524d\u7684\u6e05\u7406\u94a9\u5b50\u3002"
        self._stop_theme_listener()
        try:
            self.converter.stop()
        except Exception as exc:  # noqa: BLE001
            logger.debug(translate_ui("Exception during exit cleanup: %1").replace("%1", str(exc)))
        try:
            # 下载线程晚于信号总线析构会抛 RuntimeError，先取消并等它收尾
            self.downloader.shutdown()
        except Exception as exc:  # noqa: BLE001
            logger.debug(
                translate_ui("Exception while cleaning up download service on exit: %1").replace(
                    "%1", str(exc)
                )
            )
