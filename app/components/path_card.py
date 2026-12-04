"\u4e3b\u9875\u76ee\u5f55\u5feb\u6377\u5361\u7247 \u2014\u2014 \u70b9\u51fb\u6253\u5f00\u7cfb\u7edf\u6587\u4ef6\u7ba1\u7406\u5668\u3002"

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QSizePolicy, QVBoxLayout
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CardWidget,
    FluentIcon,
    IconWidget,
    ToolTipFilter,
    ToolTipPosition,
)


class PathCard(CardWidget):
    "\u4e3b\u9875\u76ee\u5f55\u5feb\u6377\u5361\u7247\uff08\u70b9\u51fb\u4fe1\u53f7\u590d\u7528 CardWidget.clicked\uff09\u3002"

    def __init__(self, title: str, description: str, icon, parent=None):
        super().__init__(parent)
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumWidth(0)
        self.setFixedHeight(64)

        self.hLayout = QHBoxLayout(self)
        self.hLayout.setContentsMargins(18, 14, 18, 14)
        self.hLayout.setSpacing(14)

        self.iconWidget = IconWidget(icon, self)
        self.iconWidget.setFixedSize(22, 22)

        self.textLayout = QVBoxLayout()
        self.textLayout.setSpacing(4)
        self.textLayout.setContentsMargins(0, 0, 0, 0)
        self.titleLabel = BodyLabel(title, self)
        self.pathLabel = CaptionLabel(description, self)
        # 单行省略号显示，避免长路径换行撑高卡片
        self.pathLabel.setWordWrap(False)
        self.pathLabel.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Minimum)
        self.pathLabel.setMinimumWidth(0)
        self.openIcon = IconWidget(FluentIcon.RIGHT_ARROW, self)
        self.openIcon.setFixedSize(16, 16)

        self.textLayout.addWidget(self.titleLabel)
        self.textLayout.addWidget(self.pathLabel)

        self.hLayout.addWidget(self.iconWidget, 0, Qt.AlignVCenter)
        self.hLayout.addLayout(self.textLayout, 1)
        self.hLayout.addWidget(self.openIcon, 0, Qt.AlignVCenter)

        hint = self.tr("Click to open in File Explorer")
        self.setToolTip(f"<b>{title}</b><br/>{hint}")
        self.setToolTipDuration(-1)  # 鼠标移开才隐藏
        self.tipFilter = ToolTipFilter(self, showDelay=300, position=ToolTipPosition.TOP)
        self.installEventFilter(self.tipFilter)

    def set_path(self, path: str, fallback: str):
        self.pathLabel.setText(path or fallback)
