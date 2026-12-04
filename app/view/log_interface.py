"\u8fd0\u884c\u65e5\u5fd7\u9875\u9762 \u2014\u2014 \u5b9e\u65f6\u8ffd\u52a0 service \u5e7f\u64ad\u7684\u65e5\u5fd7\u4e8b\u4ef6\uff08\u6309\u7ea7\u522b\u7740\u8272\uff09\u3002"

import html

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout
from qfluentwidgets import (
    CardWidget,
    FluentIcon,
    PlainTextEdit,
    StrongBodyLabel,
    ToolTipFilter,
    ToolTipPosition,
    TransparentToolButton,
    isDarkTheme,
)

from ..common.i18n import translate_ui
from ..common.signal_bus import signalBus
from ..components.interface import Interface

# 日志追加批次窗口（毫秒）：工具检测/批量转换会短时间刷出几十行，逐条
# appendHtml 每条都触发 QTextDocument 解析 + 布局 + 重绘（实测 300 条约
# 70ms）。合并成一次追加，滚动也只在批末做一次；60ms 低于人眼可感知延迟。
_LOG_FLUSH_MS = 60

# 级别 → 标签文本
_TAG = {
    "info": "INFO",
    "error": "ERROR",
    "warning": "WARN",
    "success": "OK",
    "debug": "DEBUG",
}

# 级别 → 文字颜色（明 / 暗主题双板，取 Fluent 语义色）
_COLORS_LIGHT = {
    "info": "#0078d4",
    "error": "#c42b1c",
    "warning": "#d83b01",
    "success": "#107c10",
    "debug": "#8a8886",
}
_COLORS_DARK = {
    "info": "#4cc2ff",
    "error": "#ff99a4",
    "warning": "#ffd264",
    "success": "#6ccb5f",
    "debug": "#b3afab",
}


class LogInterface(Interface):
    "\u8fd0\u884c\u65e5\u5fd7\u9875\u9762\uff08\u7ea7\u522b\u7740\u8272 + \u4e00\u952e\u6e05\u7a7a\uff0c\u6837\u5f0f\u7531 Fluent \u4e3b\u9898\u63a5\u7ba1\uff09\u3002"

    def __init__(self, parent=None):
        super().__init__("LogInterface", parent)

        self.logCard = CardWidget(self)
        self.cardLayout = QVBoxLayout(self.logCard)
        self.cardLayout.setContentsMargins(15, 12, 15, 15)
        self.cardLayout.setSpacing(10)

        # 标题行：标题居左、清空按钮居右
        self.headerLayout = QHBoxLayout()
        self.headerLayout.setSpacing(10)
        self.titleLabel = StrongBodyLabel(self.tr("Run log"), self.logCard)
        self.btnClear = TransparentToolButton(FluentIcon.DELETE, self.logCard)
        self.btnClear.setToolTip(
            self.tr("<b>Clear log</b><br/>Only clears this page; the log file is not affected")
        )
        self.btnClear.setToolTipDuration(-1)  # 鼠标移开才隐藏
        self.btnClearTip = ToolTipFilter(self.btnClear, showDelay=300, position=ToolTipPosition.TOP)
        self.btnClear.installEventFilter(self.btnClearTip)
        self.headerLayout.addWidget(self.titleLabel)
        self.headerLayout.addStretch(1)
        self.headerLayout.addWidget(self.btnClear)

        self.logText = PlainTextEdit(self.logCard)
        self.logText.setReadOnly(True)
        self.logText.setMaximumBlockCount(2000)

        self._pending_logs: list[str] = []
        self._logTimer = QTimer(self)
        self._logTimer.setSingleShot(True)
        self._logTimer.setInterval(_LOG_FLUSH_MS)
        self._logTimer.timeout.connect(self._flush_logs)

        self.cardLayout.addLayout(self.headerLayout)
        self.cardLayout.addWidget(self.logText, 1)
        self.vLayout.addWidget(self.logCard, 1)

        self.btnClear.clicked.connect(self._clear_logs)
        signalBus.log_emitted.connect(self._on_log)

    def _clear_logs(self):
        "\u6e05\u7a7a\u663e\u793a\u4e0e\u5f85\u8ffd\u52a0\u7f13\u51b2\uff1a\u907f\u514d\u6e05\u7a7a\u540e\u65e7\u6279\u6b21\u53c8\u88ab\u5b9a\u65f6\u5668\u8865\u5199\u56de\u6765\u3002"
        self._logTimer.stop()
        self._pending_logs.clear()
        self.logText.clear()

    def _on_log(self, message: str, level: str):
        tag = _TAG.get(level, "DEBUG")
        palette = _COLORS_DARK if isDarkTheme() else _COLORS_LIGHT
        color = palette.get(level, palette["debug"])
        # 数字模板类消息（如「已处理 3/5 个文件…」）按当前语言查表翻译；
        # 未命中模板（含路径/版本号的消息）原样保留
        message = translate_ui(message)
        # 消息体做 HTML 转义，防止日志内容中的尖括号被当作标记解析
        safe = html.escape(message)
        # <div> 包裹保证一次 appendHtml 仍生成独立文本块，setMaximumBlockCount
        # 的 2000 行上限继续有效（已用 QPlainTextEdit 实测）
        self._pending_logs.append(
            f'<div><span style="color:{color};font-weight:600;">[{tag}]</span> {safe}</div>'
        )
        if not self._logTimer.isActive():
            self._logTimer.start()

    def _flush_logs(self):
        "\u6279\u672b\u4e00\u6b21\u6027\u8ffd\u52a0\uff0c\u5e76\u628a\u5149\u6807\u6eda\u52a8\u5408\u5e76\u4e3a\u4e00\u6b21\u3002"
        if not self._pending_logs:
            return
        batch = "".join(self._pending_logs)
        self._pending_logs.clear()
        self.logText.appendHtml(batch)
        self.logText.ensureCursorVisible()
