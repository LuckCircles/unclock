# coding: utf-8
"""主窗口 —— 继承重写版 FluentWindowBase，持有 service 实例并装配各页面。

窗口骨架（通栏标题栏 + 标题栏下方导航）的重写实现已提取到
``app/view/window_rewrite.py``，本文件只负责业务页面、服务与信号装配。
"""

import os

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from qfluentwidgets import (
    FluentIcon,
    qconfig,
    NavigationItemPosition,
    SystemThemeListener,
    Theme,
    setTheme,
)

from ..common.config import cfg
from ..common.decrypt_scanner import classify_files
from ..common.logger import logger
from ..common.resource import image
from ..common.rust_decrypt import prepare_temp_cache
from ..common.i18n import translate_ui
from ..common.signal_bus import signalBus
from ..service.converter import UnlockMusicConverter
from ..service.tool_detector import ToolDetector
from ..service.tool_downloader import ToolDownloader
from ..components.tool_download_dialog import ToolDownloadDialog
from .decrypted_interface import DecryptedInterface
from .home_interface import HomeInterface
from .log_interface import LogInterface
from .setting_interface import SettingInterface
from .task_interface import TaskInterface
from .window_rewrite import FluentWindowRewrite


class MainWindow(FluentWindowRewrite):
    """应用主窗口。"""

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
            signalBus.log_emitted.emit(f"已清理临时缓存 {removed} 项。", "info")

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
        """工具检测发现缺失：弹出 MessageBoxBase，一次会话只提示一次。"""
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

    def _on_download_progress(
        self, key: str, message: str, percent: int, speed: float, eta: int
    ):
        """下载进度（含速度/剩余时间）只回填弹窗，不写入运行日志。"""
        if self._download_dialog is not None:
            self._download_dialog.update_progress(key, message, percent, speed, eta)

    def _on_tool_download_done(self, results: dict):
        """下载完成：弹窗标注结果，成功项写回配置并重新探测版本。"""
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
            names = "、".join(installed)
            message = translate_ui("已安装工具: %1").replace("%1", names)
            signalBus.log_emitted.emit(message, "success")
            self.settingInterface.refresh_tool_paths()
            # 重新走两阶段检测：首页卡片先回检测中，逐卡更新版本号
            self._on_tool_paths_changed()

    # 窗口骨架装配 / addSubInterface / removeInterface 已提取到
    # window_rewrite.FluentWindowRewrite，本类只做业务页面与信号装配。

    def init_navigation(self):
        self.addSubInterface(self.homeInterface, FluentIcon.HOME, "主界面")
        self.addSubInterface(self.taskInterface, FluentIcon.MUSIC, "任务管理")
        self.addSubInterface(self.decryptedInterface, FluentIcon.COMPLETED, "已解密")
        self.addSubInterface(self.logInterface, FluentIcon.DOCUMENT, "运行日志")
        self.addSubInterface(
            self.settingInterface, FluentIcon.SETTING, "配置界面",
            position=NavigationItemPosition.BOTTOM,
        )

    def init_window(self):
        self.resize(1080, 780)
        self.setWindowTitle("音乐解锁工具")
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
        """设置页路径变更 → 首页工具卡与设置页指向同一份 cfg，立即重检测。"""
        self.homeInterface.reset_tool_cards()
        self.detector.detect_async()

    def init_theme_listener(self):
        """监听系统深浅色变化，实现「跟随系统」模式的实时换肤。

        官方 SystemThemeListener 在系统主题变化时只更新 qconfig.theme 并发
        themeChanged / systemThemeChanged，不会刷新全局控件样式表（QSS）。
        因此把 systemThemeChanged 接到 setTheme，由它调用 updateStyleSheet
        完成全体控件换肤；listener 内部已保证仅 themeMode==AUTO 时才触发。
        """
        self.themeListener = SystemThemeListener(self)
        self.themeListener.systemThemeChanged.connect(self._on_system_theme_changed)
        self._theme_listener_stopped = False
        self.themeListener.start()

    def _on_system_theme_changed(self):
        """系统主题变化 → 刷新全局样式表（listener 保证此时 themeMode==AUTO）。"""
        setTheme(Theme.AUTO)

    def _stop_theme_listener(self):
        """停止系统主题监听线程（幂等：closeEvent 与 on_exit 都会调用）。

        Windows 上 darkdetect.listener 是无限阻塞循环，无法用中断标志退出，
        只能 terminate()；随后 deleteLater() 交回事件循环清理 QThread 对象。
        """
        if self._theme_listener_stopped:
            return
        self._theme_listener_stopped = True
        listener = getattr(self, "themeListener", None)
        if listener is not None:
            listener.terminate()
            listener.deleteLater()

    def closeEvent(self, event):
        """关闭窗口时停止监听线程，避免 QThread 仍在运行时被销毁。"""
        self._stop_theme_listener()
        super().closeEvent(event)

    def _dispatch_start(self):
        files = self.taskInterface.get_file_paths()
        if not files:
            input_dir = cfg.input_dir.value
            if input_dir and os.path.isdir(input_dir):
                signalBus.log_emitted.emit(
                    f"列表为空，正在扫描输入目录: {input_dir}", "info"
                )
                # 任务页渐进建卡（不阻塞 UI）；本轮待处理路径取页面实际
                # 纳入的扫描结果（已应用用户移出 / 手工添加规则），
                # 不再依赖卡片是否已同步建完
                files = self.taskInterface.scan_directory(
                    input_dir, progressive=True
                )

        # 输入/输出目录对比：扫描输出目录建「已解密基名集合」，遍历文件分类汇总
        decrypted, pending, skipped = classify_files(files, cfg.output_dir.value)
        total_enc = len(decrypted) + len(pending)
        if skipped:
            signalBus.log_emitted.emit(
                f"已跳过 {len(skipped)} 个非加密文件。", "info"
            )
        signalBus.log_emitted.emit(
            f"检测到加密文件 {total_enc} 个：已解密 {len(decrypted)}，待解密 {len(pending)}。",
            "info",
        )

        # 覆盖已转换：开启 → 解密全部加密文件；关闭 → 仅解密未解密文件
        if cfg.reconvert_done.value:
            to_convert = decrypted + pending
        else:
            to_convert = pending
            if decrypted:
                signalBus.log_emitted.emit(
                    f"已跳过 {len(decrypted)} 个已解密文件（开启“覆盖已转换”可重新解密）。",
                    "info",
                )

        if not to_convert:
            signalBus.toast_requested.emit("没有待解密的文件。", "warning")
            return

        # 真正启动解密
        self.converter.start(to_convert)

    def on_exit(self):
        """应用退出前的清理钩子。"""
        self._stop_theme_listener()
        try:
            self.converter.stop()
        except Exception as exc:  # noqa: BLE001
            logger.debug(f"退出清理异常: {exc}")
        try:
            # 下载线程晚于信号总线析构会抛 RuntimeError，先取消并等它收尾
            self.downloader.shutdown()
        except Exception as exc:  # noqa: BLE001
            logger.debug(f"下载服务退出清理异常: {exc}")
