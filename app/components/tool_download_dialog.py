"\u5de5\u5177\u7f3a\u5931\u63d0\u793a\u5f39\u7a97 \u2014\u2014 QFluentWidgets MessageBoxBase \u4e24\u4e2a\u6309\u94ae\u3002\n\n\u6309\u7528\u6237 2026-11-27 \u6307\u5b9a\uff1a\u68c0\u6d4b\u5230 exe \u4e0d\u5b58\u5728\u65f6\u5f39\u51fa\uff0c\u5e95\u90e8\u4e24\u4e2a\u6309\u94ae\n\u300c\u81ea\u52a8\u4e0b\u8f7d\u300d\u4e0e\u300c\u624b\u52a8\u9009\u62e9\u300d\u3002\u524d\u8005\u89e6\u53d1 service \u4e0b\u8f7d\u6d41\u7a0b\uff0c\u540e\u8005\u8df3\u8f6c\u8bbe\u7f6e\u9875\u3002\n\n2026-11-27 \u8ffd\u52a0\u8981\u6c42\uff1a\n- \u70b9\u51fb\u300c\u81ea\u52a8\u4e0b\u8f7d\u300d\u540e\u5f39\u7a97\u4e0d\u5173\u95ed\uff0c\u539f\u63d0\u793a\u6587\u5b57\u66ff\u6362\u4e3a\u6bcf\u4e2a\u5de5\u5177\u7684\u8fdb\u5ea6\u6761 + \u8be6\u60c5\uff1b\n- \u4e0b\u8f7d\u8fdb\u5ea6\u53ea\u5728\u8fd9\u91cc\u663e\u793a\uff0c\u4e0d\u518d\u9010\u6761\u5199\u5165\u8fd0\u884c\u65e5\u5fd7\uff1b\n- \u4e0b\u8f7d\u7ed3\u675f\u540e\u6309\u94ae\u53d8\u6210\u300c\u5b8c\u6210 / \u5173\u95ed\u300d\u4f9b\u7528\u6237\u4e3b\u52a8\u5173\u95ed\u3002\n\n\u7ec4\u4ef6\u5c42\u53ea\u4f9d\u8d56 common\uff08\u6587\u6848\u7ffb\u8bd1 / \u5c55\u793a\u540d\uff09\uff0c\u4e0b\u8f7d\u7531\u4fe1\u53f7\u4ea4\u7ed9 service/view\u3002\n"

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFontMetrics
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CardWidget,
    MessageBoxBase,
    ProgressBar,
    StrongBodyLabel,
    TitleLabel,
    ToolTipFilter,
    ToolTipPosition,
)

from ..common.i18n import translate_ui


def _fluent_tip(widget, text: str, position=ToolTipPosition.TOP):
    "\u7528 Fluent \u98ce\u683c\u6d6e\u5c42\u66ff\u4ee3\u7cfb\u7edf\u539f\u751f\u7070\u6846\uff1b\u8fd4\u56de\u7684\u8fc7\u6ee4\u5668\u987b\u7531\u8c03\u7528\u65b9\u6301\u6709\u3002"
    widget.setToolTip(text)
    widget.setToolTipDuration(-1)
    tip = ToolTipFilter(widget, showDelay=300, position=position)
    widget.installEventFilter(tip)
    return tip


def _format_speed(bytes_per_second: float) -> str:
    "\u628a B/s \u8f6c\u6210\u4eba\u7c7b\u53ef\u8bfb\u901f\u5ea6\uff08\u5355\u4f4d\u7b26\u53f7\u901a\u7528\uff0c\u65e0\u9700\u7ffb\u8bd1\uff09\u3002"
    if bytes_per_second >= 1024 * 1024:
        return f"{bytes_per_second / 1024 / 1024:.1f} MB/s"
    if bytes_per_second >= 1024:
        return f"{bytes_per_second / 1024:.1f} KB/s"
    return f"{max(0, int(bytes_per_second))} B/s"


class ToolDownloadDialog(MessageBoxBase):
    "\u7f3a\u5931\u5de5\u5177\u63d0\u793a / \u4e0b\u8f7d\u8fdb\u5ea6\u5f39\u7a97\u3002"

    # 请求后台下载（view 层连接到 ToolDownloader.download_async）
    autoDownloadRequested = Signal(list)
    # 请求取消下载（view 层连接到 ToolDownloader.cancel_async）
    cancelRequested = Signal()

    def __init__(self, missing_keys, parent=None):
        super().__init__(parent)

        # 导入放在函数内：避免 components → common.config 的加载顺序耦合，
        # 同时保持展示名单一来源（service 与 view 共用 TOOL_LABELS）。
        from ..common.config import TOOL_LABELS

        self._labels = TOOL_LABELS
        self._missing_keys = list(missing_keys)
        self._progress_rows = {}
        self._row_done = set()
        self._tip_filters = []  # Fluent ToolTipFilter 必须持有，否则浮层失效
        self._downloading = False
        self._finished = False

        self.setWindowTitle(self.tr("Missing tool files"))

        self.titleLabel = TitleLabel(self.tr("Missing tool files"), self.widget)
        self.titleLabel.setAlignment(Qt.AlignCenter)
        self.viewLayout.addWidget(self.titleLabel)

        names = self.tr(", ").join(self._labels.get(key, key) for key in self._missing_keys)
        prefix = self.tr("The following tools were not found:")
        detail = f"{prefix} {names}"
        self.detailLabel = BodyLabel(detail, self.widget)
        self.detailLabel.setWordWrap(True)
        self.viewLayout.addWidget(self.detailLabel)

        self.hintLabel = BodyLabel(
            self.tr(
                "Auto download fetches files from the official release pages into the tools folder; manual selection opens Settings"
            ),
            self.widget,
        )
        self.hintLabel.setWordWrap(True)
        self.viewLayout.addWidget(self.hintLabel)

        # yesButton（主按钮）= 自动下载；cancelButton（次按钮）= 手动选择
        self.yesButton.setText(self.tr("Auto download"))
        self.cancelButton.setText(self.tr("Choose manually"))
        # MessageBoxBase 默认点击 yesButton 会 accept() 关闭窗口；本弹窗点击后要
        # 留在原地显示进度，因此摘掉默认连接，改由自己的槽控制关闭时机。
        try:
            self.yesButton.clicked.disconnect()
        except RuntimeError:
            pass
        self.yesButton.clicked.connect(self._on_yes_clicked)
        self.widget.setMinimumWidth(440)

    # ------------------------------------------------------------ 按钮动作
    def _on_yes_clicked(self):
        "\u81ea\u52a8\u4e0b\u8f7d \u2192 \u5207\u5230\u8fdb\u5ea6\u754c\u9762\uff1b\u4e0b\u8f7d\u4e2d\u518d\u70b9\u5219\u53d6\u6d88\uff1b\u7ed3\u675f\u540e\u70b9\u5219\u5173\u95ed\u3002"
        if self._finished:
            self.accept()
            return
        if self._downloading:
            # 先发取消请求，再立刻把弹窗切到已取消状态：后台可能还阻塞在
            # socket 读上，不能让用户对着「正在取消…」干等。
            self.cancelRequested.emit()
            self._mark_cancelled()
            return

        self._downloading = True
        # 主按钮在下载期间变成「取消下载」，保持可点击
        self.yesButton.setText(self.tr("Cancel download"))
        self.cancelButton.setEnabled(False)
        self.detailLabel.setText(self.tr("Downloading missing tools, please wait..."))
        self.hintLabel.hide()
        # 上下留白放宽，卡片之间保持清晰分隔；每个工具独占一张卡片
        self.viewLayout.setSpacing(8)

        for key in self._missing_keys:
            card = CardWidget(self.widget)
            cardLayout = QVBoxLayout(card)
            cardLayout.setContentsMargins(12, 10, 12, 10)
            cardLayout.setSpacing(6)

            # 工具名加粗、详情左对齐，右侧单独显示百分比；速度/剩余时间拼在详情后
            header = QWidget(card)
            headerLayout = QHBoxLayout(header)
            headerLayout.setContentsMargins(0, 0, 0, 0)
            headerLayout.setSpacing(8)
            name = StrongBodyLabel(self._labels.get(key, key), header)
            info = CaptionLabel(self.tr("Waiting..."), header)
            info.setWordWrap(False)
            info.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            percent = CaptionLabel("", header)
            percent.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            percent.setFixedWidth(40)
            headerLayout.addWidget(name)
            headerLayout.addWidget(info, 1)
            headerLayout.addWidget(percent)
            # 详情过长时单行省略，完整文案走 Fluent 浮层（不用系统原生灰框）
            self._tip_filters.append(_fluent_tip(info, info.text(), ToolTipPosition.TOP))

            # 高度保持库默认，不再自定义
            bar = ProgressBar(card, useAni=False)

            cardLayout.addWidget(header)
            cardLayout.addWidget(bar)
            self.viewLayout.addWidget(card)
            self._progress_rows[key] = (bar, info, percent)

        self.autoDownloadRequested.emit(list(self._missing_keys))

    # ------------------------------------------------------------ 进度回填
    @staticmethod
    def _set_info_text(label, text: str):
        "\u8be6\u60c5\u5355\u884c\u7701\u7565\uff1b\u5b8c\u6574\u6587\u6848\u4ea4\u7ed9\u5df2\u5b89\u88c5\u7684 Fluent ToolTip\uff0c\u907f\u514d\u957f URL \u6491\u5bbd\u5f39\u7a97\u3002"
        label.setToolTip(text)
        width = label.width() if label.width() > 60 else 320
        label.setText(QFontMetrics(label.font()).elidedText(text, Qt.ElideRight, width))

    def update_progress(
        self, key: str, message: str, percent: int, speed: float = 0.0, eta: int = 0
    ):
        "\u66f4\u65b0\u5355\u4e2a\u5de5\u5177\u7684\u8fdb\u5ea6\u6761\u4e0e\u5de6\u5bf9\u9f50\u8be6\u60c5\uff08\u901f\u5ea6 / \u5269\u4f59\u65f6\u95f4\u7d27\u8ddf\u5176\u540e\uff09\u3002"
        if self._finished:
            return
        row = self._progress_rows.get(key)
        if row is None:
            return
        bar, info, percentLabel = row
        percent = max(0, min(100, int(percent)))
        bar.setVal(percent)
        percentLabel.setText(f"{percent}%")
        if percent >= 100:
            self._row_done.add(key)

        text = message
        if speed > 0:
            text += " · " + _format_speed(speed)
            if eta >= 0:
                text += " · " + self.tr("%1 s remaining").replace("%1", str(max(1, int(eta))))
        self._set_info_text(info, text)

    def _mark_cancelled(self):
        "\u70b9\u51fb\u53d6\u6d88\u540e\u7acb\u5373\u6536\u5c3e\uff1a\u672a\u5b8c\u6210\u7684\u8fdb\u5ea6\u884c\u6807\u4e3a\u5df2\u53d6\u6d88\uff0c\u6309\u94ae\u53ef\u76f4\u63a5\u5173\u95ed\u3002"
        if self._finished:
            return
        cancelled_text = self.tr("Download cancelled")
        for key, (bar, info, percentLabel) in self._progress_rows.items():
            if key in self._row_done:
                continue
            bar.setVal(0)
            percentLabel.setText("")
            self._set_info_text(info, cancelled_text)
        self._finish_dialog(self.tr("Download cancelled. You can close this window."))

    def show_results(self, results: dict):
        "\u4e0b\u8f7d\u6279\u6b21\u7ed3\u675f\uff1a\u9010\u9879\u6807\u6ce8\u7ed3\u679c\uff0c\u6309\u94ae\u53d8\u4e3a\u53ef\u5173\u95ed\u3002"
        if not self._downloading or self._finished:
            return
        # 与 service 层 translate_ui("已取消") 的文案比较，保持同一上下文
        cancelled = translate_ui("Cancelled")
        for key, (bar, info, percentLabel) in self._progress_rows.items():
            result = results.get(key)
            if not result:
                continue
            success, _path, message = result
            name = self._labels.get(key, key)
            if success:
                bar.setVal(100)
                percentLabel.setText("100%")
                self._set_info_text(info, self.tr("Tool downloaded: %1").replace("%1", name))
            elif message == cancelled:
                self._set_info_text(info, self.tr("Download cancelled"))
            else:
                failed = self.tr("Tool download failed: %1").replace("%1", name)
                suffix = self.tr(" (%1)").replace("%1", message)
                self._set_info_text(info, f"{failed}{suffix}")

        self._finish_dialog(self.tr("Download finished. You can close this window."))

    def _finish_dialog(self, detail_text: str):
        "\u7edf\u4e00\u6536\u5c3e\uff1a\u5173\u95ed\u624b\u52a8\u9009\u62e9\u5165\u53e3\uff0c\u4e3b\u6309\u94ae\u53d8\u4e3a\u300c\u5b8c\u6210\u300d\u3002"
        self._downloading = False
        self._finished = True
        self.detailLabel.setText(detail_text)
        self.yesButton.setEnabled(True)
        self.yesButton.setText(self.tr("Done"))
        # 「关闭」只应关闭弹窗：摘掉 MainWindow 接的「跳转设置页」连接，
        # 重新接回 MessageBoxBase 默认的 reject()。
        try:
            self.cancelButton.clicked.disconnect()
        except RuntimeError:
            pass
        self.cancelButton.clicked.connect(self.reject)
        self.cancelButton.setEnabled(True)
        self.cancelButton.setText(self.tr("Close"))
