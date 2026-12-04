"\u4e3b\u754c\u9762 \u2014\u2014 \u5de5\u5177\u68c0\u6d4b\u5361\u7247 + \u8def\u5f84\u5feb\u6377\u5361\u7247 + \u5f00\u59cb/\u505c\u6b62\u6309\u94ae\u3002"

import os

from PySide6.QtCore import QFile, QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QGridLayout, QHBoxLayout
from qfluentwidgets import (
    CaptionLabel,
    CardWidget,
    FluentIcon,
    HorizontalFlipView,
    InfoBar,
    InfoBarPosition,
    PrimaryPushButton,
    ProgressBar,
    StrongBodyLabel,
    ToolTipFilter,
    ToolTipPosition,
)

from ..common.config import cfg
from ..common.resource import image
from ..common.signal_bus import signalBus
from ..components.interface import Interface
from ..components.path_card import PathCard
from ..components.version_card import VersionCard

# 四张工具检测卡片右下角分享按钮对应的官方网站 / 官方仓库。
# 来源：um CLI 官方仓库（用户 2026-11-09 指定）、Jellyfin ffmpeg 仓库发布页
# （项目内置 tools/ffmpeg.exe 来自 jellyfin/jellyfin-ffmpeg，用户 2026-11-30 指定）、
# docs/qmpc-mmkv-使用教程.md（官方仓库）、um-conv 设置页给出的
# lib_um_crypto_rust 发布页。换网址只改这一处。
TOOL_HOMEPAGES = {
    "um": "https://git.um-react.app/um/cli",
    "ffmpeg": "https://github.com/jellyfin/jellyfin-ffmpeg/releases",
    "qmpc": "https://git.um-react.app/um/qmpc-mmkv",
    "um_cli_rs": "https://git.um-react.app/um/lib_um_crypto_rust/releases/",
}


class AutoResizeFlipView(HorizontalFlipView):
    "item \u5c3a\u5bf8\u8ddf\u968f\u81ea\u8eab\u5bbd\u5ea6\u7684 Banner \u8f6e\u64ad\u3002\n\n    \u9ad8\u5ea6\u56fa\u5b9a\u4e3a\u7a97\u53e3\u9ad8\u5ea6\u7684\u4e09\u5206\u4e4b\u4e00\uff08\u968f\u7a97\u53e3\u7f29\u653e\u5b9e\u65f6\u6362\u7b97\uff09\uff0c\u5bbd\u5ea6\u62c9\u6ee1\u6574\u884c\uff0c\n    \u56fe\u7247\u6309\u201c\u586b\u6ee1\u88c1\u5207\u201d\u7ed8\u5236\uff1b\u7a97\u53e3\u9ad8\u5bbd\u53d8\u5316\u65f6\u7531\u9875\u9762\u4e0e\u81ea\u8eab resize \u7edf\u4e00\u540c\u6b65\u3002\n"

    def sync_geometry(self):
        "\u6309\u5f53\u524d\u7a97\u53e3\u9ad8\u5ea6\u91cd\u7b97\u6a2a\u5e45\u9ad8\u5ea6\u5e76\u540c\u6b65 item \u5c3a\u5bf8\uff08\u5e42\u7b49\uff0c\u53ef\u591a\u6b21\u8c03\u7528\uff09\u3002"
        host = self.window() or self
        height = max(host.height() // 3, 1)
        if height != self.height():
            # 改高会再触发一次 resize：下一轮高度已相等，随即稳定
            self.setFixedHeight(height)
        self.setItemSize(QSize(self.width(), height))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.sync_geometry()


class HomeInterface(Interface):
    "\u4e3b\u754c\u9762\uff08\u9996\u9875\uff09\u3002"

    def __init__(self, parent=None):
        super().__init__("HomeInterface", parent)

        # Banner 轮播（宽 拉满整行，高 = 窗口高度三分之一，随窗口缩放实时同步）
        banner_path = image("interface.png")
        self.flipView = AutoResizeFlipView(self)
        self.flipView.setBorderRadius(16)
        self.flipView.setAspectRatioMode(Qt.KeepAspectRatioByExpanding)
        if QFile.exists(banner_path):
            self.flipView.addImage(banner_path)
            self.flipView.setCurrentIndex(0)
        self.vLayout.addWidget(self.flipView)

        # 工具检测卡片（四卡两行均分，与下方路径卡片同构对齐）
        self.umCard = VersionCard(
            "um",
            image("um.png"),
            self.tr("Core music decryption engine"),
            homepage=TOOL_HOMEPAGES["um"],
        )
        self.ffmpegCard = VersionCard(
            "FFmpeg",
            image("ffmpeg.png"),
            self.tr("Audio transcoding / metadata writing"),
            homepage=TOOL_HOMEPAGES["ffmpeg"],
        )
        self.qmpcCard = VersionCard(
            "QMPC MMKV",
            image("qmpc.png"),
            self.tr("Automatic QQ Music key extraction"),
            homepage=TOOL_HOMEPAGES["qmpc"],
        )
        # 官方 um-conv 的离线解密核心，可通过设置页切换为解密引擎
        self.umCliRsCard = VersionCard(
            "um-cli-rs",
            image("icon.svg"),
            self.tr("Rust offline decryption engine"),
            homepage=TOOL_HOMEPAGES["um_cli_rs"],
        )
        for card in (self.umCard, self.ffmpegCard, self.qmpcCard, self.umCliRsCard):
            card.set_detecting()

        self.toolsTitle = StrongBodyLabel(self.tr("Tool detection"), self)
        self.vLayout.addWidget(self.toolsTitle)

        # 网格布局：一行两个，强制同列等宽对齐
        self.toolsGrid = QGridLayout()
        self.toolsGrid.setContentsMargins(0, 0, 0, 0)
        self.toolsGrid.setHorizontalSpacing(20)
        self.toolsGrid.setVerticalSpacing(12)
        self.toolsGrid.addWidget(self.umCard, 0, 0)
        self.toolsGrid.addWidget(self.ffmpegCard, 0, 1)
        self.toolsGrid.addWidget(self.qmpcCard, 1, 0)
        self.toolsGrid.addWidget(self.umCliRsCard, 1, 1)
        self.toolsGrid.setColumnStretch(0, 1)
        self.toolsGrid.setColumnStretch(1, 1)
        self.vLayout.addLayout(self.toolsGrid)

        # 目录快捷卡片（与工具行同构，均分对齐）
        self.pathsTitle = StrongBodyLabel(self.tr("Folders"), self)
        self.vLayout.addWidget(self.pathsTitle)

        self.pathCardsLayout = QHBoxLayout()
        self.pathCardsLayout.setContentsMargins(0, 0, 0, 0)
        self.pathCardsLayout.setSpacing(20)
        self.inputDirCard = PathCard(
            self.tr("Input folder"), self.tr("Input folder not set"), FluentIcon.FOLDER, self
        )
        self.outputDirCard = PathCard(
            self.tr("Output folder"),
            self.tr("Output folder not set"),
            FluentIcon.MUSIC_FOLDER,
            self,
        )
        self.pathCardsLayout.addWidget(self.inputDirCard, 1)
        self.pathCardsLayout.addWidget(self.outputDirCard, 1)
        self.vLayout.addLayout(self.pathCardsLayout)

        # 转换控制卡片（左侧进度条 + 右侧开始/停止合并按钮）
        self.controlCard = CardWidget(self)
        self.controlLayout = QHBoxLayout(self.controlCard)
        self.controlLayout.setContentsMargins(18, 14, 18, 14)
        self.controlLayout.setSpacing(16)

        self.progressText = CaptionLabel(self.tr("Ready"), self)
        self.progressBar = ProgressBar(self)
        self.btnAction = PrimaryPushButton(FluentIcon.PLAY, self.tr("Start decryption"), self)
        self.btnAction.setFixedSize(160, 36)
        self.btnAction.setToolTip(
            self.tr(
                "<b>Start decryption</b><br/>Scan the input folder and batch-decrypt encrypted music"
            )
        )
        self.btnAction.setToolTipDuration(-1)  # 鼠标移开才隐藏
        self.btnActionTip = ToolTipFilter(
            self.btnAction, showDelay=300, position=ToolTipPosition.TOP
        )
        self.btnAction.installEventFilter(self.btnActionTip)

        self.controlLayout.addWidget(self.progressText, 0, Qt.AlignVCenter)
        self.controlLayout.addWidget(self.progressBar, 1)
        self.controlLayout.addWidget(self.btnAction, 0, Qt.AlignRight)
        self.vLayout.addWidget(self.controlCard)

        self.vLayout.addStretch(1)

        # 进度跟踪状态
        self._total_files = 0
        self._done_files = 0

        self._connect_signals()
        self._set_button_state("idle")
        self.refresh_paths()

    def resizeEvent(self, e):
        "\u7a97\u53e3\u5c3a\u5bf8\u53d8\u5316\uff1a\u6a2a\u5e45\u9ad8\u5ea6\u6309\u7a97\u53e3\u9ad8\u5ea6\u7684\u4e09\u5206\u4e4b\u4e00\u540c\u6b65\uff08\u5bbd\u9ad8\u4efb\u4e00\u53d8\u5316\uff09\u3002"
        super().resizeEvent(e)
        flip = getattr(self, "flipView", None)
        if flip is not None:
            flip.sync_geometry()

    def _connect_signals(self):
        self.btnAction.clicked.connect(self._on_action_clicked)
        self.inputDirCard.clicked.connect(self._open_input_dir)
        self.outputDirCard.clicked.connect(self._open_output_dir)
        for card in (self.umCard, self.ffmpegCard, self.qmpcCard, self.umCliRsCard):
            card.homepage_requested.connect(self._open_homepage)
        signalBus.tools_detected.connect(self._on_tools_detected)
        signalBus.tool_status.connect(self._on_tool_status)
        signalBus.toast_requested.connect(self._show_toast)
        signalBus.conversion_started.connect(self._on_conversion_started)
        signalBus.file_finished.connect(self._advance_progress)
        signalBus.file_cancelled.connect(self._advance_progress)
        signalBus.conversion_finished.connect(lambda *_: self._set_button_state("idle"))
        signalBus.paths_changed.connect(self.refresh_paths)

    # ----------------------------------------------------------- 事件处理
    def _on_action_clicked(self):
        "\u5408\u5e76\u6309\u94ae\uff1aidle \u2192 \u5f00\u59cb\uff1brunning \u2192 \u505c\u6b62\u3002"
        if self._button_state == "idle":
            signalBus.request_start.emit()
        elif self._button_state == "running":
            signalBus.request_stop.emit()
            self._set_button_state("stopping")

    def _on_tool_status(self, key: str, version: str, ready: bool, _source: str):
        "\u5355\u4e2a\u5de5\u5177\u7ed3\u679c\u5230\u8fbe\uff1a\u53ea\u66f4\u65b0\u5bf9\u5e94\u5361\u7247\uff0c\u7248\u672c\u53f7\u9010\u5f20\u663e\u793a\uff0c\u4e0d\u7b49\u6574\u6279\u5b8c\u6210\u3002\n\n        \u7f3a\u5931\u9879\u5728\u300c\u6587\u4ef6\u5b58\u5728\u6027\u68c0\u67e5\u300d\u9636\u6bb5\u5c31\u4f1a\u53d1\u5230\u8fd9\u91cc\uff0c\u76f4\u63a5\u843d MISS \u5fbd\u7ae0\uff1b\n        \u5b58\u5728\u7684\u5de5\u5177\u5219\u5728\u7248\u672c\u63a2\u6d4b\u5b8c\u6210\u540e\u9010\u9879\u56de\u586b\u3002\n"
        cards = {
            "um": self.umCard,
            "ffmpeg": self.ffmpegCard,
            "qmpc": self.qmpcCard,
            "um_cli_rs": self.umCliRsCard,
        }
        card = cards.get(key)
        if card is not None:
            card.update_info(version, ready)

    def _on_tools_detected(self, report):
        "\u5de5\u5177\u68c0\u6d4b\u5b8c\u6210\uff1a\u6309\u62a5\u544a\u66f4\u65b0\u56db\u5f20\u68c0\u6d4b\u5361\u7247\uff08\u8f7d\u8377\u4e3a ToolsReport dataclass\uff09\u3002"
        self.umCard.update_info(report.um.version, report.um.ready)
        self.ffmpegCard.update_info(report.ffmpeg.version, report.ffmpeg.ready)
        self.qmpcCard.update_info(report.qmpc.version, report.qmpc.ready)
        self.umCliRsCard.update_info(report.um_cli_rs.version, report.um_cli_rs.ready)

    def reset_tool_cards(self):
        "\u5de5\u5177\u8def\u5f84\u53d8\u66f4\uff1a\u56db\u5f20\u5361\u7acb\u5373\u56de\u5230\u300c\u68c0\u6d4b\u4e2d\u300d\uff0c\u907f\u514d\u65e7 READY/MISS \u4e0e\u65b0\u8def\u5f84\u4e0d\u7b26\u3002"
        for card in (self.umCard, self.ffmpegCard, self.qmpcCard, self.umCliRsCard):
            card.set_detecting()

    def _open_input_dir(self):
        self._open_directory(cfg.input_dir.value, self.tr("Input folder"))

    def _open_output_dir(self):
        self._open_directory(cfg.output_dir.value, self.tr("Output folder"))

    def _open_directory(self, path, label):
        if not path or not os.path.isdir(path):
            self._show_toast(
                self.tr("%1 is not set or does not exist").replace("%1", label), "warning"
            )
            return
        QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def _open_homepage(self, url: str):
        "\u5de5\u5177\u5361\u7247\u53f3\u4e0b\u89d2\u5206\u4eab\u6309\u94ae\uff1a\u7528\u9ed8\u8ba4\u6d4f\u89c8\u5668\u6253\u5f00\u5bf9\u5e94\u7684\u5b98\u65b9\u7f51\u7ad9\u3002"
        if not url or not QDesktopServices.openUrl(QUrl(url)):
            self._show_toast(
                self.tr("Cannot open the official website: %1").replace(
                    "%1", url or self.tr("not configured")
                ),
                "warning",
            )

    def _show_toast(self, message: str, level: str):
        "\u5728\u4e3b\u7a97\u53e3\u53f3\u4e0a\u89d2\u5f39 InfoBar \u6d6e\u5c42\u63d0\u793a\u3002"
        bar_cls = {
            "error": InfoBar.error,
            "success": InfoBar.success,
        }.get(level, InfoBar.warning)
        bar_cls(
            title=self.tr("Notice"),
            content=message,
            orient=Qt.Horizontal,
            isClosable=True,
            duration=3000,
            position=InfoBarPosition.TOP_RIGHT,
            parent=self.window(),
        )

    # ----------------------------------------------------------- 状态更新
    def refresh_paths(self):
        self.inputDirCard.set_path(cfg.input_dir.value, self.tr("Input folder not set"))
        self.outputDirCard.set_path(cfg.output_dir.value, self.tr("Output folder not set"))

    def _on_conversion_started(self, total: int):
        "\u65b0\u4e00\u8f6e\u4efb\u52a1\u5f00\u59cb\uff1a\u91cd\u7f6e\u8fdb\u5ea6\u5e76\u5207\u5230 running \u6001\u3002"
        self._total_files = max(total, 1)
        self._done_files = 0
        self.progressBar.setMinimum(0)
        self.progressBar.setMaximum(self._total_files)
        self.progressBar.setValue(0)
        self._update_progress_text()
        self._set_button_state("running")

    def _advance_progress(self, *_args):
        "\u5355\u4e2a\u6587\u4ef6\u5904\u7406\u5b8c\u6210\u6216\u88ab\u53d6\u6d88\uff1a\u63a8\u8fdb\u8fdb\u5ea6\u6761\uff08\u517c\u5bb9\u4e24\u79cd\u4fe1\u53f7\u7684\u4efb\u610f\u53c2\u6570\uff09\u3002"
        self._done_files = min(self._done_files + 1, self._total_files)
        self.progressBar.setValue(self._done_files)
        self._update_progress_text()

    def _update_progress_text(self):
        self.progressText.setText(f"{self._done_files} / {self._total_files}")

    def _set_button_state(self, state: str):
        "\u5408\u5e76\u6309\u94ae\u4e09\u6001\uff1aidle=\u5f00\u59cb\u8f6c\u6362\uff0crunning=\u505c\u6b62\u8f6c\u6362\uff0cstopping=\u6536\u5c3e\u4e2d\u3002"
        self._button_state = state

        if state == "running":
            self.btnAction.setEnabled(True)
            self.btnAction.setText(self.tr("Stop decryption"))
            self.btnAction.setIcon(FluentIcon.CANCEL)
            self.btnAction.setToolTip(
                self.tr("<b>Stop decryption</b><br/>End the current task; decrypted files are kept")
            )
            return

        if state == "stopping":
            self.btnAction.setEnabled(False)
            self.btnAction.setText(self.tr("Finishing..."))
            self.btnAction.setIcon(FluentIcon.SYNC)
            self.btnAction.setToolTip(self.tr("Finishing, please wait"))
            return

        self.btnAction.setEnabled(True)
        self.btnAction.setToolTip(
            self.tr(
                "<b>Start decryption</b><br/>Scan the input folder and batch-decrypt encrypted music"
            )
        )
        self.btnAction.setText(self.tr("Start decryption"))
        self.btnAction.setIcon(FluentIcon.PLAY)
