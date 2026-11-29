# coding: utf-8
"""工具缺失提示弹窗 —— QFluentWidgets MessageBoxBase 两个按钮。

按用户 2026-11-27 指定：检测到 exe 不存在时弹出，底部两个按钮
「自动下载」与「手动选择」。前者触发 service 下载流程，后者跳转设置页。

2026-11-27 追加要求：
- 点击「自动下载」后弹窗不关闭，原提示文字替换为每个工具的进度条 + 详情；
- 下载进度只在这里显示，不再逐条写入运行日志；
- 下载结束后按钮变成「完成 / 关闭」供用户主动关闭。

组件层只依赖 common（文案翻译 / 展示名），下载由信号交给 service/view。
"""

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
    """用 Fluent 风格浮层替代系统原生灰框；返回的过滤器须由调用方持有。"""
    widget.setToolTip(text)
    widget.setToolTipDuration(-1)
    tip = ToolTipFilter(widget, showDelay=300, position=position)
    widget.installEventFilter(tip)
    return tip


def _format_speed(bytes_per_second: float) -> str:
    """把 B/s 转成人类可读速度（单位符号通用，无需翻译）。"""
    if bytes_per_second >= 1024 * 1024:
        return f"{bytes_per_second / 1024 / 1024:.1f} MB/s"
    if bytes_per_second >= 1024:
        return f"{bytes_per_second / 1024:.1f} KB/s"
    return f"{max(0, int(bytes_per_second))} B/s"


class ToolDownloadDialog(MessageBoxBase):
    """缺失工具提示 / 下载进度弹窗。"""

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

        self.setWindowTitle(translate_ui("工具文件缺失"))

        self.titleLabel = TitleLabel(translate_ui("工具文件缺失"), self.widget)
        self.titleLabel.setAlignment(Qt.AlignCenter)
        self.viewLayout.addWidget(self.titleLabel)

        names = "、".join(self._labels.get(key, key) for key in self._missing_keys)
        detail = f"{translate_ui('以下工具未找到:')} {names}"
        self.detailLabel = BodyLabel(detail, self.widget)
        self.detailLabel.setWordWrap(True)
        self.viewLayout.addWidget(self.detailLabel)

        self.hintLabel = BodyLabel(
            translate_ui("自动下载将从官方发布页获取文件并放入 tools 目录；手动选择将跳转到配置界面。"),
            self.widget,
        )
        self.hintLabel.setWordWrap(True)
        self.viewLayout.addWidget(self.hintLabel)

        # yesButton（主按钮）= 自动下载；cancelButton（次按钮）= 手动选择
        self.yesButton.setText(translate_ui("自动下载"))
        self.cancelButton.setText(translate_ui("手动选择"))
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
        """自动下载 → 切到进度界面；下载中再点则取消；结束后点则关闭。"""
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
        self.yesButton.setText(translate_ui("取消下载"))
        self.cancelButton.setEnabled(False)
        self.detailLabel.setText(translate_ui("正在下载缺失工具，请稍候…"))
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
            info = CaptionLabel(translate_ui("等待中…"), header)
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
        """详情单行省略；完整文案交给已安装的 Fluent ToolTip，避免长 URL 撑宽弹窗。"""
        label.setToolTip(text)
        width = label.width() if label.width() > 60 else 320
        label.setText(QFontMetrics(label.font()).elidedText(text, Qt.ElideRight, width))

    def update_progress(
        self, key: str, message: str, percent: int, speed: float = 0.0, eta: int = 0
    ):
        """更新单个工具的进度条与左对齐详情（速度 / 剩余时间紧跟其后）。"""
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
                text += " · " + translate_ui("剩余 %1 秒").replace(
                    "%1", str(max(1, int(eta)))
                )
        self._set_info_text(info, text)

    def _mark_cancelled(self):
        """点击取消后立即收尾：未完成的进度行标为已取消，按钮可直接关闭。"""
        if self._finished:
            return
        cancelled_text = translate_ui("已取消下载")
        for key, (bar, info, percentLabel) in self._progress_rows.items():
            if key in self._row_done:
                continue
            bar.setVal(0)
            percentLabel.setText("")
            self._set_info_text(info, cancelled_text)
        self._finish_dialog(translate_ui("已取消下载，可关闭窗口。"))

    def show_results(self, results: dict):
        """下载批次结束：逐项标注结果，按钮变为可关闭。"""
        if not self._downloading or self._finished:
            return
        cancelled = translate_ui("已取消")
        for key, (bar, info, percentLabel) in self._progress_rows.items():
            result = results.get(key)
            if not result:
                continue
            success, _path, message = result
            name = self._labels.get(key, key)
            if success:
                bar.setVal(100)
                percentLabel.setText("100%")
                self._set_info_text(
                    info, translate_ui("工具下载完成: %1").replace("%1", name)
                )
            elif message == cancelled:
                self._set_info_text(info, translate_ui("已取消下载"))
            else:
                self._set_info_text(
                    info,
                    f"{translate_ui('工具下载失败: %1').replace('%1', name)}（{message}）",
                )

        self._finish_dialog(translate_ui("下载结束，可关闭窗口。"))

    def _finish_dialog(self, detail_text: str):
        """统一收尾：关闭手动选择入口，主按钮变为「完成」。"""
        self._downloading = False
        self._finished = True
        self.detailLabel.setText(detail_text)
        self.yesButton.setEnabled(True)
        self.yesButton.setText(translate_ui("完成"))
        # 「关闭」只应关闭弹窗：摘掉 MainWindow 接的「跳转设置页」连接，
        # 重新接回 MessageBoxBase 默认的 reject()。
        try:
            self.cancelButton.clicked.disconnect()
        except RuntimeError:
            pass
        self.cancelButton.clicked.connect(self.reject)
        self.cancelButton.setEnabled(True)
        self.cancelButton.setText(translate_ui("关闭"))
